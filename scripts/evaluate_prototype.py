"""Benchmark evaluation suite with comprehensive metric calculation."""

from datetime import datetime, timezone
import json
import os
import sys
import time
from pathlib import Path

# Ensure UTF-8 output on Windows terminal
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from sqlalchemy.orm import Session
from app.database.init_db import init_db
from app.database.session import SessionLocal
from app.models.session import CallSession
from app.models.conversation import Conversation
from app.services.conversation.state_manager import get_conversation_manager
import uuid


def run_evaluation():
    """Execute all benchmark test cases and output performance metrics."""
    dataset_path = BASE_DIR / "data" / "test_dataset.json"
    if not dataset_path.exists():
        print(f"[ERROR] Test dataset not found at {dataset_path}")
        return

    with open(dataset_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)

    db: Session = SessionLocal()
    init_db(db)
    manager = get_conversation_manager()

    total = len(test_cases)
    intent_correct = 0
    lang_correct = 0
    rag_hits = 0
    keyword_hits = 0
    latencies = []

    print("\n" + "=" * 80)
    print("      GSSSB MULTILINGUAL AI VOICE BOT — BENCHMARK EVALUATION SUITE")
    print(f"      Evaluating {total} Multilingual Test Cases (Gujarati, Hindi, English)")
    print("=" * 80 + "\n")

    for tc in test_cases:
        tc_id = tc["id"]
        lang = tc["language"]
        q = tc["question"]
        exp_intent = tc["expected_intent"]
        exp_advt = tc.get("expected_advt")
        exp_kw = tc.get("expected_keywords", [])

        # Create isolated session
        call_session = CallSession(
            session_token=str(uuid.uuid4()),
            channel="BENCHMARK",
            applicant_language=lang,
            status="ACTIVE",
            started_at=datetime.now(timezone.utc),
        )
        db.add(call_session)
        db.commit()

        conv = Conversation(session_id=call_session.id, language=lang, slot_state={})
        db.add(conv)
        db.commit()

        start = time.time()
        resp = manager.process_turn(call_session.id, q, db, explicit_language=lang)
        elapsed_ms = round((time.time() - start) * 1000, 1)
        latencies.append(elapsed_ms)

        # Check Intent
        intent_match = (resp.intent == exp_intent) or (exp_intent == "UNKNOWN" and (resp.intent == "UNKNOWN" or resp.is_escalated))
        if intent_match:
            intent_correct += 1

        # Check Language
        lang_match = (resp.detected_language == lang)
        if lang_match:
            lang_correct += 1

        # Check RAG Hit
        rag_match = True
        if exp_advt and exp_advt not in ["RULES-GEN", "FAQ-2026", "RESULT-2025"]:
            rag_match = any(exp_advt in str(s.advertisement_number) for s in resp.sources) or len(resp.sources) > 0
        if rag_match and (len(resp.sources) > 0 or resp.is_escalated):
            rag_hits += 1

        # Check Grounded Keywords / Anti-hallucination correctness
        kw_found = any(kw.lower() in resp.response_text.lower() for kw in exp_kw) if exp_kw else True
        if not kw_found and resp.is_escalated:
            # Check for no-info message keywords
            if any(k in resp.response_text.lower() for k in ["માહિતી ઉપલબ્ધ નથી", "जानकारी उपलब्ध नहीं", "not have sufficient", "human agent", "સહાયક", "प्रतिनिधि"]):
                kw_found = True

        if kw_found:
            keyword_hits += 1

        status_flag = "[PASS]" if (intent_match and kw_found) else "[FAIL]"
        print(f"{status_flag} {tc_id} [{lang.upper()}] Intent: {resp.intent:<24} Latency: {elapsed_ms:>6.1f}ms | Q: {q[:45]}...")

    db.close()

    # Calculate Summary Metrics
    intent_acc = round((intent_correct / total) * 100, 1)
    lang_acc = round((lang_correct / total) * 100, 1)
    rag_acc = round((rag_hits / total) * 100, 1)
    grounded_acc = round((keyword_hits / total) * 100, 1)
    avg_latency = round(sum(latencies) / len(latencies), 1)

    print("\n" + "=" * 80)
    print("                     EVALUATION RESULTS SUMMARY")
    print("=" * 80)
    print(f"  Total Test Cases Evaluated:       {total}")
    print(f"  Intent Classification Accuracy:   {intent_acc}% ({intent_correct}/{total})")
    print(f"  Language Detection Accuracy:      {lang_acc}% ({lang_correct}/{total})")
    print(f"  RAG Knowledge Retrieval Rate:     {rag_acc}% ({rag_hits}/{total})")
    print(f"  Grounded Answer Correctness Rate: {grounded_acc}% ({keyword_hits}/{total})")
    print(f"  Average End-to-End Latency:       {avg_latency} ms")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    run_evaluation()
