
import json
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import patch

import pytest

from ai.confidence import calculate_confidence
from ai.schemas import AlertAIResponse
from ai.workflow import analyze_alert
from ai.llm_client import AIServiceError
from ai.chat import answer_follow_up


# ==========================================
# 1. CONFIDENCE TESTS
# ==========================================

def create_evidence(days_ago):
    return SimpleNamespace(
        evidence_date=date.today() - timedelta(days=days_ago)
    )


def test_high_confidence():
    evidence = [create_evidence(2), create_evidence(5)]
    result = calculate_confidence(evidence)
    assert result["confidence"] == "High"


def test_medium_confidence():
    evidence = [create_evidence(5)]
    result = calculate_confidence(evidence)
    assert result["confidence"] == "Medium"


def test_low_confidence_without_evidence():
    result = calculate_confidence([])
    assert result["confidence"] == "Low"


def test_low_confidence_with_old_evidence():
    evidence = [create_evidence(120), create_evidence(150)]
    result = calculate_confidence(evidence)
    assert result["confidence"] == "Low"


# ==========================================
# 2. PYDANTIC SCHEMA TESTS
# ==========================================

def test_valid_ai_response():
    data = {
        "why_alert_appeared": "Prescription activity decreased.",
        "summary": "A decline was recorded.",
        "supporting_evidence": ["Prescription trend"],
        "suggested_actions": [
            "Schedule a follow-up.",
            "Review product availability."
        ],
        "confidence": "High",
        "confidence_reason": "Two recent records are available."
    }

    result = AlertAIResponse.model_validate(data)

    assert result.confidence == "High"
    assert len(result.suggested_actions) == 2


def test_malformed_ai_response_normalization():
    data = {
        "why_alert_appeared": "Prescription activity decreased.",
        "summary": "A decline was recorded.",
        "supporting_evidence": "Prescription trend",
        "suggested_actions": [
            "Schedule a follow-up.",
            "Review product availability."
        ],
        "confidence": "high",
        "confidence_reason": "Supporting records are available."
    }

    result = AlertAIResponse.model_validate(data)

    assert result.supporting_evidence == ["Prescription trend"]
    assert result.confidence == "High"


def test_invalid_ai_response():
    data = {
        "why_alert_appeared": "Alert appeared.",
        "summary": "Test summary.",
        "supporting_evidence": [],
        "suggested_actions": ["Only one action"],
        "confidence": "High",
        "confidence_reason": "Test reason."
    }

    with pytest.raises(Exception):
        AlertAIResponse.model_validate(data)


# ==========================================
# 3. LANGGRAPH WORKFLOW TESTS
# ==========================================

MOCK_AI_RESPONSE = {
    "why_alert_appeared": "Prescription activity has decreased.",
    "summary": "The CRM recorded a decline.",
    "supporting_evidence": ["Prescription trend shows a decline."],
    "suggested_actions": [
        "Schedule a follow-up visit.",
        "Discuss product availability."
    ]
}


@patch("ai.workflow.generate_ai_response")
def test_valid_alert_workflow(mock_generate):
    mock_generate.return_value = MOCK_AI_RESPONSE

    result = analyze_alert(1)

    assert result["why_alert_appeared"]
    assert result["summary"]
    assert len(result["suggested_actions"]) in [2, 3]
    assert result["confidence"] in ["High", "Medium", "Low"]


@patch("ai.workflow.generate_ai_response")
def test_multiple_alerts(mock_generate):
    mock_generate.return_value = MOCK_AI_RESPONSE

    first_result = analyze_alert(1)
    second_result = analyze_alert(2)

    assert first_result["summary"]
    assert second_result["summary"]


# ==========================================
# 4. AI SERVICE ERROR TESTS
# ==========================================

@patch("ai.llm_client.get_ai_client")
def test_api_timeout(mock_client):
    mock_client.return_value.chat.completions.create.side_effect = (
        TimeoutError("API request timed out")
    )

    with pytest.raises(AIServiceError):
        from ai.llm_client import generate_ai_response
        generate_ai_response("System prompt", "User prompt")


@patch("ai.llm_client.get_ai_client")
def test_malformed_json_response(mock_client):
    mock_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(content="{invalid json")
            )
        ]
    )

    mock_client.return_value.chat.completions.create.return_value = (
        mock_response
    )

    with pytest.raises(AIServiceError):
        from ai.llm_client import generate_ai_response
        generate_ai_response("System prompt", "User prompt")


# ==========================================
# 5. FOLLOW-UP CHAT TEST
# ==========================================

@patch("ai.chat.generate_ai_response")
def test_follow_up_chat(mock_generate):
    mock_generate.return_value = {
        "answer": "The CRM contains a recent prescription trend record."
    }

    result = answer_follow_up(
        alert_context={"alert_code": "ALT-1001"},
        previous_analysis={"summary": "Prescription activity decreased."},
        conversation_history=[],
        question="What evidence supports this alert?"
    )

    assert isinstance(result, str)
    assert len(result) > 0


# ==========================================
# 6. MARK AS DONE DATABASE TEST
# ==========================================

def test_mark_alert_as_done():
    from database.connection import SessionLocal
    from database.models import Alert

    db = SessionLocal()

    try:
        alert = db.query(Alert).filter(
            Alert.id == 1
        ).first()

        assert alert is not None

        original_status = alert.status

        try:
            alert.status = "Done"
            db.commit()

            updated_alert = db.query(Alert).filter(
                Alert.id == 1
            ).first()

            assert updated_alert.status == "Done"

        finally:
            alert.status = original_status
            db.commit()

    finally:
        db.close()


def test_low_confidence_with_conflicting_evidence():
    evidence = [
        {
            "description": "Prescription activity increased by 15%.",
            "evidence_date": date.today()
        },
        {
            "description": "Prescription activity decreased by 20%.",
            "evidence_date": date.today()
        }
    ]

    result = calculate_confidence(evidence)

    assert result["confidence"] == "Low"
    assert "conflicting" in result["confidence_reason"]


def test_structured_suggested_actions():

    from ai.schemas import AlertAIResponse

    response = AlertAIResponse.model_validate({
        "why_alert_appeared": "A decline was detected.",
        "summary": "Recent CRM evidence indicates a decline.",
        "supporting_evidence": ["Engagement declined by 25%."],
        "suggested_actions": [
            {
                "title": "Schedule Doctor Follow-up",
                "description": "Contact the doctor to understand the engagement trend."
            },
            {
                "title": "Review Account Engagement",
                "description": "Review available CRM interactions."
            }
        ],
        "confidence": "High",
        "confidence_reason": "Two recent supporting records are available."
    })

    assert len(response.suggested_actions) == 2
    assert response.suggested_actions[0].title == "Schedule Doctor Follow-up"
    assert response.suggested_actions[0].description == (
        "Contact the doctor to understand the engagement trend."
    )


def test_legacy_suggested_actions_normalization():

    from ai.schemas import AlertAIResponse

    response = AlertAIResponse.model_validate({
        "why_alert_appeared": "An alert was generated.",
        "summary": "CRM activity requires review.",
        "supporting_evidence": [],
        "suggested_actions": [
            "Contact the doctor.",
            "Review account activity."
        ],
        "confidence": "Medium",
        "confidence_reason": "One supporting record is available."
    })

    assert response.suggested_actions[0].title == "Recommended Action 1"
    assert response.suggested_actions[0].description == "Contact the doctor."
    assert response.suggested_actions[1].description == "Review account activity."

def test_historical_evidence_reason_mentions_date_and_recency():

    from datetime import date, timedelta
    from ai.confidence import calculate_confidence

    historical_date = date.today() - timedelta(days=120)

    result = calculate_confidence([
        {
            "evidence_date": historical_date,
            "description": "Historical prescription activity decreased by 12%."
        }
    ])

    assert result["confidence"] == "Low"

    assert historical_date.strftime("%d %B %Y") in result["confidence_reason"]

    assert "Evidence Recency" in result["confidence_reason"]