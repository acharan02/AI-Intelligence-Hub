
import os

from pathlib import Path
from dotenv import load_dotenv
from google import genai


load_dotenv(Path(__file__).resolve().parent / ".env")

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.1-flash-lite"
)


def get_llm_client():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    return genai.Client(api_key=api_key)


def generate_answer(client, prompt):

    response = client.interactions.create(
        model=MODEL_NAME,
        input=prompt,
        store=False
    )

    if not response.output_text:
        raise RuntimeError("No text response received.")

    return response.output_text


if __name__ == "__main__":

    client = get_llm_client()

    print("Gemini client initialized.")

    answer = generate_answer(
        client,
        "Explain Retrieval-Augmented Generation in three sentences."
    )

    print("\nGemini response:")
    print(answer)
