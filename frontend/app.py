import uuid
import requests
import streamlit as st

BASE_URL = "http://127.0.0.1:8000"

CHAT_URL = f"{BASE_URL}/chat"
CONVERSATIONS_URL = f"{BASE_URL}/conversations"
CONVERSATION_MESSAGES_URL = f"{BASE_URL}/conversations/{{session_id}}/messages"

st.set_page_config(
    page_title="AI Personal Assistant",
    page_icon="🤖",
    layout="wide"
)
# ---------------- API FUNCTIONS ----------------

def fetch_conversations():
    try:
        response = requests.get(
            CONVERSATIONS_URL,
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f"Conversation fetch error: {error}")
        return []
    
def fetch_messages(session_id):
    try:
        response = requests.get(
            f"{CONVERSATIONS_URL}/{session_id}/messages",
            timeout=15
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException as error:
        print(f"Message fetch error: {error}")
        return []

# ---------------- SESSION INITIALIZATION ----------------

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversations" not in st.session_state:
    st.session_state.conversations = []


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.title("🤖 AI Assistant")
    st.caption("Powered by Gemini + MCP")

    st.divider()

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []

        st.rerun()

    st.divider()

    st.subheader("Previous Conversations")

    # Fetch conversations from FastAPI
    st.session_state.conversations = fetch_conversations()

    if st.session_state.conversations:

        for conversation in st.session_state.conversations:

            conversation_id = conversation["id"]

            # Display a short ID as the temporary label
            label = conversation.get("title") or "New Chat"

            if st.button(
                label,
                key=f"conversation_{conversation_id}",
                use_container_width=True
            ):

                messages = fetch_messages(conversation_id)

                st.session_state.session_id = conversation_id
                st.session_state.messages = messages

                st.rerun()

    else:
        st.caption("No previous conversations found.")

    st.divider()

    st.subheader("Connected Services")

    st.markdown("📧 Gmail MCP")
    st.markdown("📅 Google Calendar MCP")

    st.divider()

    st.caption("AI Personal Assistant")
    st.caption("Built with Python, FastAPI and MCP")


# ---------------- MAIN CHAT AREA ----------------

st.title("AI Personal Assistant")
st.caption("Your personal assistant for emails, calendar and everyday tasks.")

if not st.session_state.messages:
    st.info(
        "Hello! 👋 I'm your AI Personal Assistant. "
        "Ask me about your emails, calendar or anything else."
    )


# ---------------- DISPLAY CHAT HISTORY ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------- CHAT INPUT ----------------

if prompt := st.chat_input("Ask me anything..."):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = requests.post(
                    CHAT_URL,
                    json={
                        "message": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=120
                )

                response.raise_for_status()

                data = response.json()
                answer = data["response"]

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.RequestException as error:

                error_message = (
                    "I couldn't connect to the backend. "
                    "Please check whether FastAPI is running."
                )

                st.error(error_message)
                print(f"Frontend API error: {error}")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })