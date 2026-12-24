
import os
import json
import streamlit as st

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class AIServiceError(Exception):
    """Custom exception for AI service failures."""
    pass


def get_secret(key, default=None):
    # First check local .env or environment variables
    value = os.getenv(key)

    if value:
        return value

    # Then check Streamlit Cloud Secrets
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


def get_ai_client():

    api_key = get_secret("OPENROUTER_API_KEY")

    if not api_key:
        raise AIServiceError(
            "OpenRouter API key is missing. Check Streamlit Secrets."
        )

    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=30.0,
        max_retries=1
    )


def generate_ai_response(system_prompt, user_prompt):

    try:
        client = get_ai_client()

        model = get_secret(
            "OPENROUTER_MODEL",
            "openai/gpt-4o-mini"
        )

        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            response_format={
                "type": "json_object"
            },
            temperature=0.2,
            max_tokens=1000
        )

        content = response.choices[0].message.content

        if not content:
            raise AIServiceError(
                "The AI returned an empty response."
            )

        return json.loads(content)

    except AIServiceError:
        raise

    except json.JSONDecodeError as error:
        raise AIServiceError(
            "The AI returned an invalid JSON response."
        ) from error

    except Exception as error:
        raise AIServiceError(
            f"AI service request failed: {error}"
        ) from error
