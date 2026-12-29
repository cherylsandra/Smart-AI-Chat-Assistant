import streamlit as st
import os
from google import genai
from google.genai import types

# Page configuration
st.set_page_config(
    page_title="Smart AI Chat Assistant",
    page_icon="🤖"
)

st.title("🤖 Smart AI Chat Assistant")
st.caption("Powered by Google Gemini")

# API authentication
api_key = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not configured.")
    st.stop()

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.5-flash-lite"

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Custom instructions
st.sidebar.header("⚙️ Custom Instructions")

instructions = st.sidebar.text_area(
    "How should AI behave?",
    value="You are a helpful AI assistant. Explain concepts clearly."
)

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# User input
user_input = st.chat_input("Ask me anything...")

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.write(user_input)

    try:
        history = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])]
            )
            for m in st.session_state.messages[:-1]
        ]

        chat = client.chats.create(
            model=MODEL,
            history=history,
            config=types.GenerateContentConfig(
                system_instruction=instructions
            )
        )

        response = chat.send_message(user_input)

        with st.chat_message("assistant"):
            st.write(response.text)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response.text
        })

    except Exception as e:
        st.error(f"Something went wrong: {e}")
    
