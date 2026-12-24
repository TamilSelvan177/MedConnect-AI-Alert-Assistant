
import os
import json

from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY")
MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")

class AIServiceError(Exception):
    """Custom exception for AI service failures."""
    pass

def get_ai_client():

    if not API_KEY:
        raise AIServiceError(
            "OpenRouter API key is missing. Check your .env file."
        )

    return OpenAI(
        api_key=API_KEY,
        base_url="https://openrouter.ai/api/v1",
        timeout=30.0,
        max_retries=1
    )

def generate_ai_response(system_prompt, user_prompt):

    try:
        client = get_ai_client()

        response = client.chat.completions.create(
            model=MODEL,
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
            raise AIServiceError("The AI returned an empty response.")

        # Convert JSON response into a Python dictionary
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