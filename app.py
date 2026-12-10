
import os
import sqlite3
import requests
import streamlit as st
from dotenv import load_dotenv
from google import genai
from transformers import pipeline

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
DB_NAME = "chat_history.db"

st.set_page_config(
    page_title="AURIX AI",
    page_icon="🤖",
    layout="wide"
)
# ---------------- CUSTOM DESIGN ----------------


# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>

/* Main background */
.stApp {
    background: #F4F7FB;
    color: #172033;
}

/* Main headings */
h1, h2, h3 {
    color: #172554 !important;
}

/* Normal text */
p, label, span {
    color: #263449;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #FFFFFF;
    border: 1px solid #DCE4F0;
    border-radius: 14px;
    padding: 15px;
}

/* Chat input */
[data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    color: #172033 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #E8EEF8;
}

/* Buttons */
.stButton button {
    background-color: #1D4ED8;
    color: white !important;
    border-radius: 10px;
    border: none;
}

.stButton button:hover {
    background-color: #1E40AF;
    color: white !important;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

def get_connection():
    return sqlite3.connect(DB_NAME)

def create_database():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT DEFAULT 'New Chat',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            role TEXT,
            content TEXT,
            provider TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(chat_id) REFERENCES chats(id)
        )
    """)

    conn.commit()
    conn.close()

def create_new_chat():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO chats (title) VALUES (?)",
        ("New Chat",)
    )

    chat_id = cursor.lastrowid
    conn.commit()
    conn.close()

    return chat_id

def get_all_chats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, title, created_at
        FROM chats
        ORDER BY id DESC
    """)

    chats = cursor.fetchall()
    conn.close()

    return chats

def get_messages(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT role, content, provider
        FROM messages
        WHERE chat_id = ?
        ORDER BY id ASC
    """, (chat_id,))

    messages = cursor.fetchall()
    conn.close()

    return [
        {
            "role": row[0],
            "content": row[1],
            "provider": row[2]
        }
        for row in messages
    ]

def save_message(chat_id, role, content, provider):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO messages
        (chat_id, role, content, provider)
        VALUES (?, ?, ?, ?)
    """, (chat_id, role, content, provider))

    # Set chat title from first user question
    if role == "user":
        cursor.execute("""
            UPDATE chats
            SET title = ?
            WHERE id = ? AND title = 'New Chat'
        """, (content[:35], chat_id))

    conn.commit()
    conn.close()

def delete_chat(chat_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM messages WHERE chat_id = ?",
        (chat_id,)
    )

    cursor.execute(
        "DELETE FROM chats WHERE id = ?",
        (chat_id,)
    )

    conn.commit()
    conn.close()

# Create database
create_database()

# ---------------- SESSION STATE ----------------

if "active_chat_id" not in st.session_state:
    chats = get_all_chats()

    if chats:
        st.session_state.active_chat_id = chats[0][0]
    else:
        st.session_state.active_chat_id = create_new_chat()

if "hf_classifier" not in st.session_state:
    st.session_state.hf_classifier = None

# ---------------- SIDEBAR ----------------

st.sidebar.title("🤖 AI Chat")

# New Chat
if st.sidebar.button("➕ New Chat", use_container_width=True):
    st.session_state.active_chat_id = create_new_chat()
    st.rerun()

st.sidebar.divider()

# Model selection
st.sidebar.subheader("Choose AI Model")

option = st.sidebar.selectbox(
    "AI Model",
    [
        "Gemini SDK",
        "Gemini REST API",
        "Hugging Face"
    ]
)

st.sidebar.divider()

# Chat History
st.sidebar.subheader("🕘 Chat History")

chats = get_all_chats()

if not chats:
    st.sidebar.info("No chat history available.")

for chat in chats:
    chat_id, title, created_at = chat

    if st.sidebar.button(
        f"💬 {title}",
        key=f"chat_{chat_id}",
        use_container_width=True
    ):
        st.session_state.active_chat_id = chat_id
        st.rerun()

st.sidebar.divider()

# Delete selected chat
if st.sidebar.button(
    "🗑️ Delete Current Chat",
    use_container_width=True
):
    delete_chat(st.session_state.active_chat_id)

    remaining_chats = get_all_chats()

    if remaining_chats:
        st.session_state.active_chat_id = remaining_chats[0][0]
    else:
        st.session_state.active_chat_id = create_new_chat()

    st.rerun()

# ---------------- MAIN CHAT ----------------

st.title("🤖 AURIX AI")
st.caption("Where Innovation Meets Intelligence")
st.markdown("""
## Welcome to AURIX AI 🚀

Your intelligent AI companion.

Ask questions, explore ideas, and discover
smarter ways to solve problems.
""")
active_chat_id = st.session_state.active_chat_id

# Load previous messages
messages = get_messages(active_chat_id)

for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
question = st.chat_input("Ask me anything...")

if question:

    # Get previous messages before saving current question
    previous_messages = get_messages(active_chat_id)

    # Save user question
    save_message(
        active_chat_id,
        "user",
        question,
        option
    )

    with st.chat_message("user"):
        st.markdown(question)

    answer = None

    with st.chat_message("assistant"):

        # ---------------- GEMINI SDK ----------------

        if option == "Gemini SDK":

            if not api_key:
                st.error("API key missing! Check your .env file.")

            else:
                try:
                    client = genai.Client(api_key=api_key)

                    history = []

                    for m in previous_messages:
                        if m["provider"] in [
                            "Gemini SDK",
                            "Gemini REST API"
                        ]:
                            history.append({
                                "role": (
                                    "model" if m["role"] == "assistant"
                                    else "user"
                                ),
                                "parts": [{"text": m["content"]}]
                            })

                    # Remove leading model messages if present
                    while history and history[0]["role"] == "model":
                        history.pop(0)

                    history.append({
                        "role": "user",
                        "parts": [{"text": question}]
                    })

                    with st.spinner("Gemini is thinking..."):
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=history
                        )

                    answer = response.text

                except Exception as e:
                    st.error(f"Gemini SDK Error: {e}")

        # ---------------- GEMINI REST API ----------------

        elif option == "Gemini REST API":

            if not api_key:
                st.error("API key missing! Check your .env file.")

            else:
                try:
                    url = (
                        "https://generativelanguage.googleapis.com/"
                        "v1beta/models/gemini-3.5-flash-lite:generateContent"
                    )

                    headers = {
                        "Content-Type": "application/json",
                        "x-goog-api-key": api_key
                    }

                    contents = []

                    for m in previous_messages:
                        if m["provider"] in [
                            "Gemini SDK",
                            "Gemini REST API"
                        ]:
                            contents.append({
                                "role": (
                                    "model" if m["role"] == "assistant"
                                    else "user"
                                ),
                                "parts": [{"text": m["content"]}]
                            })

                    while contents and contents[0]["role"] == "model":
                        contents.pop(0)

                    contents.append({
                        "role": "user",
                        "parts": [{"text": question}]
                    })

                    with st.spinner("Gemini is thinking..."):
                        response = requests.post(
                            url,
                            headers=headers,
                            json={"contents": contents},
                            timeout=60
                        )

                    if response.ok:
                        result = response.json()
                        answer = (
                            result["candidates"][0]
                            ["content"]["parts"][0]["text"]
                        )
                    else:
                        st.error(response.text)

                except Exception as e:
                    st.error(f"REST API Error: {e}")

        # ---------------- HUGGING FACE ----------------

        elif option == "Hugging Face":

            try:
                with st.spinner("Analyzing sentiment..."):

                    if st.session_state.hf_classifier is None:
                        st.session_state.hf_classifier = pipeline(
                            "sentiment-analysis",
                            model="distilbert/distilbert-base-uncased-finetuned-sst-2-english"
                        )

                    result = st.session_state.hf_classifier(question)

                answer = (
                    f"**Sentiment:** {result[0]['label']}\n\n"
                    f"**Confidence:** {result[0]['score']:.4f}"
                )

            except Exception as e:
                st.error(f"Hugging Face Error: {e}")

        # ---------------- SAVE ANSWER ----------------

        if answer:
            st.markdown(answer)

            save_message(
                active_chat_id,
                "assistant",
                answer,
                option
            )

            st.rerun()



