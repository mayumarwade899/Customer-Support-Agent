import os
import asyncio
from google import genai
from config import settings

class GeminiLLM:

    def __init__(self, api_key: str = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        if not self.api_key:
            raise ValueError("Gemini API key not found in settings or env")
        self.client = genai.Client(api_key=self.api_key)

    def generate(self, prompt: str) -> str:
        """
        Generate response from Gemini LLM.
        :param prompt: Text prompt to send to LLM
        :param max_output_tokens: Max tokens in output
        :return: LLM-generated text
        """

        response = self.client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[prompt]
        )

        return response.candidates[0].content