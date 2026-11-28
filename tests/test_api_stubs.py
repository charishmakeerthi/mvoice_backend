"""API endpoints integration and foundation stub tests."""

from fastapi.testclient import TestClient
from app.core.config import settings


def test_start_session_multilingual(client: TestClient):
    """Test creating sessions in Gujarati, Hindi, and English."""
    for lang in ["gu", "hi", "en"]:
        response = client.post(
            f"{settings.API_V1_STR}/chat/session",
            json={"channel": "WEB_VOICE", "preferred_language": lang},
        )
        assert response.status_code == 201
        res = response.json()
        assert res["success"] is True
        assert res["data"]["preferred_language"] == lang
        assert "greeting_message" in res["data"]
        assert "session_id" in res["data"]


def test_send_message_and_retrieve_history(client: TestClient):
    """Test full message sending and conversation log retrieval."""
    # 1. Start session
    session_res = client.post(
        f"{settings.API_V1_STR}/chat/session",
        json={"channel": "WEB_VOICE", "preferred_language": "gu"},
    )
    session_id = session_res.json()["data"]["session_id"]

    # 2. Send applicant message
    msg_res = client.post(
        f"{settings.API_V1_STR}/chat/message",
        json={
            "session_id": session_id,
            "query_text": "જાહેરાત 212 માટે લાયકાત શું છે?",
            "language": "gu",
        },
    )
    assert msg_res.status_code == 200
    msg_data = msg_res.json()["data"]
    assert msg_data["query_text"] == "જાહેરાત 212 માટે લાયકાત શું છે?"
    assert msg_data["detected_language"] == "gu"
    assert msg_data["response_time_ms"] > 0

    # 3. Retrieve session history
    hist_res = client.get(f"{settings.API_V1_STR}/chat/session/{session_id}")
    assert hist_res.status_code == 200
    hist_data = hist_res.json()["data"]
    assert len(hist_data["messages"]) >= 2  # Greeting + User msg + Assistant msg


def test_voice_stubs(client: TestClient):
    """Test voice STT and TTS endpoint stubs."""
    # Test transcribe (dummy audio payload >= 50 bytes)
    dummy_wav = b"RIFF" + b"\x00" * 120 + b"WAVEfmt "
    files = {"file": ("test_audio.wav", dummy_wav, "audio/wav")}
    stt_res = client.post(
        f"{settings.API_V1_STR}/voice/transcribe",
        files=files,
        data={"language": "gu"},
    )
    assert stt_res.status_code == 200
    assert stt_res.json()["success"] is True

    # Test synthesize
    tts_res = client.post(
        f"{settings.API_V1_STR}/voice/synthesize",
        json={"text": "નમસ્તે", "language": "gu"},
    )
    assert tts_res.status_code == 200
    assert tts_res.json()["success"] is True


def test_escalations_api_flow(client: TestClient, auth_headers: dict):
    """Test escalation creation and admin review."""
    # Start session
    session_res = client.post(
        f"{settings.API_V1_STR}/chat/session",
        json={"channel": "WEB_VOICE", "preferred_language": "en"},
    )
    data = session_res.json()["data"]
    session_id = data["session_id"]
    conv_id = data["conversation_id"]

    # Create escalation
    esc_res = client.post(
        f"{settings.API_V1_STR}/escalations",
        json={
            "conversation_id": conv_id,
            "call_id": session_id,
            "reason": "USER_REQUEST",
            "priority": "HIGH",
            "user_query_summary": "Applicant requests manual verification.",
        },
    )
    assert esc_res.status_code == 201
    esc_id = esc_res.json()["data"]["id"]

    # List escalations (Admin)
    list_res = client.get(f"{settings.API_V1_STR}/escalations", headers=auth_headers)
    assert list_res.status_code == 200
    assert list_res.json()["data"]["total"] >= 1

    # Update escalation (Admin)
    update_res = client.patch(
        f"{settings.API_V1_STR}/escalations/{esc_id}",
        headers=auth_headers,
        json={"status": "RESOLVED", "agent_notes": "Explained criteria over phone."},
    )
    assert update_res.status_code == 200
    assert update_res.json()["data"]["status"] == "RESOLVED"


def test_analytics_endpoints(client: TestClient, auth_headers: dict):
    """Test admin analytics overview, languages, and summary."""
    overview_res = client.get(f"{settings.API_V1_STR}/analytics/overview", headers=auth_headers)
    assert overview_res.status_code == 200
    assert overview_res.json()["success"] is True

    lang_res = client.get(f"{settings.API_V1_STR}/analytics/languages", headers=auth_headers)
    assert lang_res.status_code == 200
    assert lang_res.json()["success"] is True

    summary_res = client.get(f"{settings.API_V1_STR}/analytics/summary", headers=auth_headers)
    assert summary_res.status_code == 200
    assert summary_res.json()["success"] is True
