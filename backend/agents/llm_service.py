
import os

from dotenv import load_dotenv
from google import genai


# Load environment variables from the root .env file
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY is missing from the .env file.")


class LLMService:
    def __init__(self):
        self.client = genai.Client(api_key=API_KEY)

        # Keep the model name configurable
        self.model_name = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

    def generate_response(self, prompt: str) -> str:
        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )

        return response.text or ""
