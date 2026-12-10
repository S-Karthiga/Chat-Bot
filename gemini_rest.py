import os
import requests
from dotenv import load_dotenv

# Step 1: Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key is missing!")

# Step 2: API endpoint
url = "https://generativelanguage.googleapis.com/v1beta/interactions"

# Step 3: Request headers
headers = {
    "x-goog-api-key": api_key,
    "Content-Type": "application/json"
}

# Step 4: Collect user question
question = input("Enter your question: ")

# Step 5: Request body
data = {
    "model": "gemini-3.8-flash",
    "input": question
}

try:
    # Step 6: Send POST request
    response = requests.post(
        url,
        headers=headers,
        json=data,
        timeout=60
    )

    # Step 7: Check HTTP status
    response.raise_for_status()

    # Step 8: Convert JSON into Python dictionary
    result = response.json()

    # Step 9: Extract generated answer
    answer = result["steps"][-1]["content"][0]["text"]

    print("\nAI Study Assistant:")
    print(answer)

except requests.exceptions.RequestException as error:
    print("\nAPI request failed:", error)

except (KeyError, IndexError, TypeError):
    print("\nUnexpected API response structure.")
