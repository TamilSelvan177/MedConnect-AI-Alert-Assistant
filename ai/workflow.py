
from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

from database.connection import SessionLocal
from database.models import Alert

from ai.prompts import SYSTEM_PROMPT, build_alert_prompt
from ai.llm_client import generate_ai_response
from ai.schemas import AlertAIResponse
from ai.confidence import calculate_confidence


# 1. Define workflow state
class AlertWorkflowState(TypedDict, total=False):
    alert_id: int
    alert_context: dict
    evidence_records: list
    system_prompt: str
    user_prompt: str
    ai_response: dict
    validated_response: dict

# 2. Retrieve alert information from SQLite
def retrieve_alert_context(state: AlertWorkflowState):

    db = SessionLocal()

    try:
        alert = db.query(Alert).filter(
            Alert.id == state["alert_id"]
        ).first()

        if not alert:
            raise ValueError(
                f"Alert with ID {state['alert_id']} was not found."
            )

        evidence_records = []

        for evidence in alert.evidence:
            evidence_records.append({
                "evidence_type": evidence.evidence_type,
                "description": evidence.description,
                "evidence_date": evidence.evidence_date
            })

        context = {
            "alert_code": alert.alert_code,
            "alert_type": alert.alert_type,
            "description": alert.description,
            "alert_date": str(alert.alert_date),
            "doctor_name": alert.doctor.doctor_name,
            "specialization": alert.doctor.specialization,
            "account_name": alert.doctor.account.account_name,
            "location": alert.doctor.account.location,
            "brand_name": alert.brand.brand_name,
            "evidence": [
                (
                    f"{item['evidence_type']}: "
                    f"{item['description']} "
                    f"(Date: {item['evidence_date']})"
                )
                for item in evidence_records
            ]
        }

        return {
            "alert_context": context,
            "evidence_records": evidence_records
        }

    finally:
        db.close()


# 3. Build prompts
def build_prompt(state: AlertWorkflowState):

    user_prompt = build_alert_prompt(
        state["alert_context"]
    )

    return {
        "system_prompt": SYSTEM_PROMPT,
        "user_prompt": user_prompt
    }


# 4. Generate AI response
def generate_ai_response_node(state: AlertWorkflowState):

    response = generate_ai_response(
        state["system_prompt"],
        state["user_prompt"]
    )

    return {
        "ai_response": response
    }


# 5. Validate response using Pydantic
def validate_response(state: AlertWorkflowState):

    response_data = state["ai_response"]

    # Calculate confidence using actual database evidence
    confidence_result = calculate_confidence(
        state["evidence_records"]
    )

    # Do not allow the LLM to assign confidence
    response_data["confidence"] = confidence_result["confidence"]
    response_data["confidence_reason"] = (
        confidence_result["confidence_reason"]
    )

    # Validate and normalize AI output
    validated = AlertAIResponse.model_validate(
        response_data
    )

    return {
        "validated_response": validated.model_dump()
    }


# 6. Build LangGraph workflow
workflow = StateGraph(AlertWorkflowState)

workflow.add_node(
    "retrieve_alert_context",
    retrieve_alert_context
)

workflow.add_node(
    "build_prompt",
    build_prompt
)

workflow.add_node(
    "generate_ai_response",
    generate_ai_response_node
)

workflow.add_node(
    "validate_response",
    validate_response
)


# Define execution order
workflow.set_entry_point("retrieve_alert_context")

workflow.add_edge(
    "retrieve_alert_context",
    "build_prompt"
)

workflow.add_edge(
    "build_prompt",
    "generate_ai_response"
)

workflow.add_edge(
    "generate_ai_response",
    "validate_response"
)

workflow.add_edge(
    "validate_response",
    END
)


# Compile workflow
alert_workflow = workflow.compile()


# Function called by the frontend
def analyze_alert(alert_id: int):

    result = alert_workflow.invoke({
        "alert_id": alert_id
    })

    return result["validated_response"]
