
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load environment variables from the project .env file.
load_dotenv()

MODEL_ID = "gemini-3.5-flash-lite"


def create_gemini_client():
    """Create an authenticated Gemini API client."""

    # First, check the local environment or .env file.
    api_key = os.getenv("GEMINI_API_KEY")

    # If not found, check Streamlit Cloud secrets.
    if not api_key:
        try:
            import streamlit as st
            api_key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            api_key = None

    # Stop if no API key is available.
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY was not found. "
            "Check your project's .env file or Streamlit secrets."
        )

    # Create and return the Gemini client.
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=60000)
    )


def generate_response(prompt):
    """Generate a tutoring response using Gemini."""

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Prompt must be a non-empty string.")

    client = create_gemini_client()

    interaction = client.interactions.create(
        model=MODEL_ID,
        input=prompt
    )

    response = interaction.output_text

    if not isinstance(response, str) or not response.strip():
        raise RuntimeError(
            "Gemini returned an empty or invalid response."
        )

    return response.strip()
