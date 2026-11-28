"""Entity slot extraction and follow-up question tracker."""

from dataclasses import dataclass
import re
from typing import Any, Dict, Optional, Tuple
from app.core.logging import get_logger

logger = get_logger("gsssb.slots")


@dataclass
class SlotUpdateResult:
    """Updated slot state and follow-up requirement."""

    slots: Dict[str, Any]
    follow_up_required: bool
    follow_up_question: Optional[str] = None


class SlotTracker:
    """Extracts entities from user text and maintains conversational slots."""

    ADVT_PATTERNS = [
        re.compile(r"(?:advt|advertisement|જાહેરાત|ક્રમાંક|विज्ञापन)\s*[:#\.\-]?\s*(\d{1,4}(?:/\d{2,6}(?:-\d{2,4})?)?)", re.IGNORECASE),
        re.compile(r"\b(212|213|214)\b"),
    ]

    POST_PATTERNS = {
        "Junior Clerk": re.compile(r"(?:junior clerk|જુનિયર ક્લાર્ક|क्लर्क|clerk|office assistant)", re.IGNORECASE),
        "Sub-Accountant": re.compile(r"(?:sub accountant|sub auditor|સબ એકાઉન્ટન્ટ|સબ ઓડિટર|लेखाकार)", re.IGNORECASE),
        "Head Clerk": re.compile(r"(?:head clerk|હેડ ક્લાર્ક|વરિષ્ઠ ક્લાર્ક)", re.IGNORECASE),
    }

    CATEGORY_PATTERNS = {
        "SEBC": re.compile(r"(?:sebc|obc|બક્ષીપંચ|ઓબીસી|સામાજિક શૈક્ષણિક)", re.IGNORECASE),
        "SC": re.compile(r"(?:sc\b|scheduled caste|અનુસૂચિત જાતિ)", re.IGNORECASE),
        "ST": re.compile(r"(?:st\b|scheduled tribe|અનુસૂચિત જનજાતિ)", re.IGNORECASE),
        "EWS": re.compile(r"(?:ews|ઈડબલ્યુએસ|આર્થિક નબળા)", re.IGNORECASE),
        "GENERAL": re.compile(r"(?:general|unreserved|બિન અનામત|સામાન્ય વર્ગ|open)", re.IGNORECASE),
    }

    AGE_PATTERN = re.compile(r"(?:ઉંમર|age|વય|आयु)\s*[:=]?\s*(\d{2})", re.IGNORECASE)
    GENDER_PATTERNS = {
        "Female": re.compile(r"(?:female|woman|women|મહિલા|સ્ત્રી|બેન|महिला)", re.IGNORECASE),
        "Male": re.compile(r"(?:male|man|પુરુષ|ભાઈ|पुरुष)", re.IGNORECASE),
    }

    def extract_slots(self, text: str, current_slots: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Parse entity mentions and update slot dictionary."""
        slots = dict(current_slots or {})

        # 1. Advertisement number
        for pattern in self.ADVT_PATTERNS:
            match = pattern.search(text)
            if match:
                advt_val = match.group(1)
                # Normalize 212 -> 212/2025-26
                if advt_val == "212":
                    advt_val = "212/2025-26"
                elif advt_val == "213":
                    advt_val = "213/2025-26"
                slots["advertisement_number"] = advt_val
                logger.info(f"Slot extracted - advertisement_number: {advt_val}")
                break

        # 2. Post name
        for post, pattern in self.POST_PATTERNS.items():
            if pattern.search(text):
                slots["post_name"] = post
                logger.info(f"Slot extracted - post_name: {post}")
                break

        # 3. Category
        for cat, pattern in self.CATEGORY_PATTERNS.items():
            if pattern.search(text):
                slots["category"] = cat
                logger.info(f"Slot extracted - category: {cat}")
                break

        # 4. Gender
        for gen, pattern in self.GENDER_PATTERNS.items():
            if pattern.search(text):
                slots["gender"] = gen
                logger.info(f"Slot extracted - gender: {gen}")
                break

        # 5. Age
        age_match = self.AGE_PATTERN.search(text)
        if age_match:
            try:
                slots["age"] = int(age_match.group(1))
            except ValueError:
                pass

        return slots

    def check_required_slots(
        self,
        intent: str,
        slots: Dict[str, Any],
        language: str = "gu",
    ) -> Tuple[bool, Optional[str]]:
        """
        Check if an intent requires missing slot information and return follow-up question.
        Returns: (follow_up_required, question_text)
        """
        if intent == "ELIGIBILITY" and not slots.get("advertisement_number") and not slots.get("post_name"):
            if language == "gu":
                return True, "તમે કઈ ભરતી જાહેરાત (જેમ કે જાહેરાત 212 જુનિયર ક્લાર્ક અથવા 213 સબ-એકાઉન્ટન્ટ) માટે લાયકાત જાણવા માંગો છો?"
            elif language == "hi":
                return True, "आप किस विज्ञापन या पद (जैसे विज्ञापन 212 जूनियर क्लर्क या 213 सब-अकाउंटेंट) के लिए पात्रता जानना चाहते हैं?"
            else:
                return True, "Which advertisement or post (e.g. Advt 212 Junior Clerk or Advt 213 Sub-Accountant) are you inquiring about?"

        return False, None


_slot_tracker_singleton = SlotTracker()


def get_slot_tracker() -> SlotTracker:
    return _slot_tracker_singleton
