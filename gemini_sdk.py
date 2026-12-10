import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key is missing!")

client = genai.Client(api_key=api_key)

try:
    question = input("Enter your question: ")

    response = client.interactions.create(
        model="gemini-3.8-flash",
        input=question
    )

    print("\nAI Study Assistant:")
    print(response.output_text)

except Exception as error:
    print("\nSomething went wrong:", error)