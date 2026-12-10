import os
from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Gemini API key is missing!")
    exit()

# Initialize Gemini
client = genai.Client(api_key=api_key)

# Create chat session
chat = client.chats.create(
    model="gemini-3.5-flash-lite"
)

# Chatbot heading
print("\n" + "=" * 60)
print("              PYTHON AI CHATBOT")
print("=" * 60)

# Get user name
name = input("\nEnter your name: ")

print(f"\nWelcome {name}!")
print("Ask me anything. Type 'exit' to quit.")

# Continuous conversation
while True:

    question = input(f"\n{name}: ")

    if question.lower().strip() == "exit":
        print("\nThank you for using the chatbot!")
        break

    if not question.strip():
        print("Please enter a question.")
        continue

    try:
        response = chat.send_message(question)

        print("\nAI:")
        print(response.text)

    except Exception as e:
        print("\nError:", e)
