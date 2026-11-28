"""Conversation state manager coordinating turns, memory, RAG retrieval, and response synthesis."""

import time
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.core.logging import get_logger
from app.models.conversation import Conversation, Message
from app.models.session import CallSession
from app.schemas.chat import ChatResponse
from app.services.conversation.intent_detector import get_intent_detector
from app.services.conversation.slot_tracker import get_slot_tracker
from app.services.language.detector import get_language_detector
from app.services.llm.grounded_llm import get_llm_service
from app.services.rag.retriever import get_rag_retriever

logger = get_logger("gsssb.conversation_manager")


class ConversationStateManager:
    """Manages cross-turn conversation context, state machine, and response orchestration."""

    def __init__(self):
        self.lang_detector = get_language_detector()
        self.intent_detector = get_intent_detector()
        self.slot_tracker = get_slot_tracker()
        self.retriever = get_rag_retriever()
        self.llm_service = get_llm_service()

    def process_turn(
        self,
        session_id: str,
        user_query: str,
        db: Session,
        explicit_language: Optional[str] = None,
    ) -> ChatResponse:
        """Process one conversational turn end-to-end."""
        start_time = time.time()

        # 1. Fetch Session and Conversation
        call_session = db.query(CallSession).filter(CallSession.id == session_id).first()
        if not call_session or not call_session.conversation:
            raise NotFoundException(f"Call session '{session_id}' not found.")

        conversation: Conversation = call_session.conversation

        # 2. Language Detection & Switching
        detected_lang, is_switch = self.lang_detector.detect(
            user_query,
            current_language=explicit_language or conversation.language,
        )
        if is_switch or explicit_language:
            logger.info(f"Language switched to: {detected_lang}")
            conversation.language = detected_lang
            call_session.applicant_language = detected_lang

        # 3. Intent Detection
        intent_res = self.intent_detector.detect_intent(user_query)
        current_intent = intent_res.intent
        conversation.current_intent = current_intent

        # 4. Slot Extraction & Context Memory
        updated_slots = self.slot_tracker.extract_slots(user_query, conversation.slot_state)
        conversation.slot_state = updated_slots
        if updated_slots.get("advertisement_number"):
            conversation.current_advertisement = updated_slots["advertisement_number"]

        # Log User Turn
        user_msg = Message(
            conversation_id=conversation.id,
            sender_type="USER",
            text_content=user_query,
            detected_language=detected_lang,
            intent=current_intent,
            confidence_score=intent_res.confidence,
        )
        db.add(user_msg)
        db.commit()

        # 5. Check for Human Escalation intent
        if current_intent == "HUMAN_ESCALATION":
            escalation_msg = (
                "તમારી વિનંતી મુજબ તમારી કોલ હેલ્પડેસ્ક માનવ પ્રતિનિધિ (Human Agent) સાથે જોડવામાં આવી રહી છે. કૃપા કરીને થોડીવાર રાહ જુઓ."
                if detected_lang == "gu"
                else "आपके अनुरोध के अनुसार आपका संपर्क ग्राहक सेवा प्रतिनिधि (Human Agent) से कराया जा रहा है। कृपया प्रतीक्षा करें।"
                if detected_lang == "hi"
                else "Connecting your call to a human helpdesk support agent as requested. Please hold on."
            )
            conversation.is_escalated = True
            conversation.resolution_status = "ESCALATED"
            call_session.status = "ESCALATED"

            bot_msg = Message(
                conversation_id=conversation.id,
                sender_type="ASSISTANT",
                text_content=escalation_msg,
                detected_language=detected_lang,
                intent="HUMAN_ESCALATION",
                confidence_score=1.0,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
            )
            db.add(bot_msg)
            db.commit()

            return ChatResponse(
                conversation_id=conversation.id,
                session_id=call_session.id,
                query_text=user_query,
                detected_language=detected_lang,
                intent=current_intent,
                response_text=escalation_msg,
                audio_url=None,
                confidence_score=1.0,
                sources=[],
                slots=updated_slots,
                is_escalated=True,
                escalation_reason="USER_REQUEST",
                follow_up_required=False,
                follow_up_question=None,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
            )

        # 6. Check for Missing Required Slots (Follow-up Question)
        needs_follow_up, follow_up_q = self.slot_tracker.check_required_slots(current_intent, updated_slots, detected_lang)
        if needs_follow_up and follow_up_q:
            bot_msg = Message(
                conversation_id=conversation.id,
                sender_type="ASSISTANT",
                text_content=follow_up_q,
                detected_language=detected_lang,
                intent="FOLLOW_UP_QUESTION",
                confidence_score=0.90,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
            )
            db.add(bot_msg)
            db.commit()

            return ChatResponse(
                conversation_id=conversation.id,
                session_id=call_session.id,
                query_text=user_query,
                detected_language=detected_lang,
                intent=current_intent,
                response_text=follow_up_q,
                audio_url=None,
                confidence_score=0.90,
                sources=[],
                slots=updated_slots,
                is_escalated=False,
                escalation_reason=None,
                follow_up_required=True,
                follow_up_question=follow_up_q,
                response_time_ms=round((time.time() - start_time) * 1000, 2),
            )

        # 7. RAG Knowledge Retrieval with Context Enrichment
        active_advt = updated_slots.get("advertisement_number") or conversation.current_advertisement
        active_post = updated_slots.get("post_name")

        # Formulate contextual search query
        rag_query = user_query
        context_additions = []
        if active_advt and active_advt not in user_query:
            context_additions.append(f"Advt {active_advt}")
        if active_post and active_post.lower() not in user_query.lower():
            context_additions.append(active_post)
        if context_additions:
            rag_query = f"{user_query} ({' '.join(context_additions)})"

        if current_intent == "UNKNOWN":
            sources = []
        else:
            sources = self.retriever.retrieve(
                query=rag_query,
                top_k=4,
                min_score=0.20,
                advertisement_number=active_advt,
            )


        # 8. Grounded LLM Response Synthesis
        llm_resp = self.llm_service.generate_grounded_response(
            query=user_query,
            sources=sources,
            language=detected_lang,
            slots=updated_slots,
        )

        # Update escalation state if LLM indicates evidence missing
        if llm_resp.requires_escalation:
            conversation.is_escalated = True
            conversation.resolution_status = "ESCALATED"
            call_session.status = "ESCALATED"
        else:
            conversation.resolution_status = "RESOLVED"

        process_time_ms = round((time.time() - start_time) * 1000, 2)

        # 9. Log Assistant Response Turn
        source_dicts = [s.model_dump() for s in sources]
        bot_msg = Message(
            conversation_id=conversation.id,
            sender_type="ASSISTANT",
            text_content=llm_resp.response_text,
            detected_language=detected_lang,
            intent=current_intent,
            confidence_score=llm_resp.confidence_score,
            retrieved_sources=source_dicts,
            response_time_ms=process_time_ms,
        )
        db.add(bot_msg)
        db.commit()

        return ChatResponse(
            conversation_id=conversation.id,
            session_id=call_session.id,
            query_text=user_query,
            detected_language=detected_lang,
            intent=current_intent,
            response_text=llm_resp.response_text,
            audio_url=None,
            confidence_score=llm_resp.confidence_score,
            sources=sources,
            slots=updated_slots,
            is_escalated=llm_resp.requires_escalation,
            escalation_reason=llm_resp.escalation_reason,
            follow_up_required=False,
            follow_up_question=None,
            response_time_ms=process_time_ms,
        )


_state_manager_singleton = ConversationStateManager()


def get_conversation_manager() -> ConversationStateManager:
    return _state_manager_singleton
