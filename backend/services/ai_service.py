import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load .env from the backend folder
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")


def generate_ai_response(prompt: str) -> str:
    """
    Send a prompt to Google Gemini and return its response.
    """

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY is missing. Check your backend .env file."
        )

    try:
        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        return response.text.strip()

    except RuntimeError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Gemini API request failed ({type(error).__name__}). "
            "Check your API key, internet connection and API access."
        ) from None