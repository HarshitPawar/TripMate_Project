
from langchain_google_genai import ChatGoogleGenerativeAI

from app.config.settings import (
    GOOGLE_API_KEY,
    GEMINI_MODEL,
    validate_settings,
)


def test_gemini_connection():

    try:
        # Validate configuration
        validate_settings()

        # Initialize Gemini
        llm = ChatGoogleGenerativeAI(
            model=GEMINI_MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=0,
        )

        # Send a test message
        response = llm.invoke(
            "You are TripMate. Introduce yourself "
            "in one sentence."
        )

        print("\nGemini connection successful!")
        print("\nResponse:")
        print(response.content)

    except Exception as error:
        print("\nGemini connection failed!")
        print(f"Error: {error}")


if __name__ == "__main__":
    test_gemini_connection()
