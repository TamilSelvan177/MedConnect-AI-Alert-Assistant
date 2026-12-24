
from ai.llm_client import generate_ai_response


CHAT_SYSTEM_PROMPT = """
You are MedConnect AI, a pharmaceutical CRM follow-up assistant.

Your task is to answer medical representatives' questions
about a specific CRM alert.

STRICT RULES:
1. Use only the supplied CRM information and AI analysis.
2. Never invent doctor, account, brand, prescription, or sales data.
3. If the information is unavailable, clearly say so.
4. Do not provide medical diagnosis or treatment recommendations.
5. Do not claim unsupported facts.
6. Give clear, concise, professional answers.
7. Consider the previous conversation when answering follow-up questions.

Return a valid JSON object with exactly one field:
{
    "answer": "Your response here"
}

Do not include Markdown code fences or additional text.
"""


def answer_follow_up(
    alert_context,
    previous_analysis,
    conversation_history,
    question
):
    user_prompt = f"""
CRM ALERT INFORMATION:
{alert_context}

PREVIOUS AI ANALYSIS:
{previous_analysis}

PREVIOUS CONVERSATION:
{conversation_history}

MEDICAL REPRESENTATIVE'S QUESTION:
{question}

Answer the question using only the information above.
If the requested information is unavailable, say so clearly.
"""

    response = generate_ai_response(
        CHAT_SYSTEM_PROMPT,
        user_prompt
    )

    answer = response.get("answer")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("The AI returned an empty follow-up answer.")

    return answer.strip()
