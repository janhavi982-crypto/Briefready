import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from google import genai

# Logger
logger = logging.getLogger("uvicorn.error")

# Load .env from backend folder
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def generate_ai_response(prompt: str) -> str:

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        logger.error("GOOGLE_API_KEY is missing.")
        raise RuntimeError("GOOGLE_API_KEY is missing.")

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response.text:
            logger.error("Gemini returned an empty response.")
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except RuntimeError:
        raise

    except Exception as error:

        error_message = str(error).replace(
            api_key,
            "[REDACTED]"
        )

        logger.error(
            "Gemini API Error (%s): %s",
            type(error).__name__,
            error_message
        )

        raise RuntimeError(
            f"Gemini API request failed ({type(error).__name__})."
        ) from None