import json
import uuid
import httpx
import streamlit as st
from config.settings import settings

st.set_page_config(page_title="Critic's Cut | Enterprise Film AI", page_icon="🎬", layout="wide")
st.title("🎬 Critic's Cut — Enterprise Film Intelligence")

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "user_id" not in st.session_state:
    st.session_state.user_id = "enterprise_user_01"
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("Session Context")
    st.text_input("User ID", key="user_id")
    st.caption(f"Session: `{st.session_state.session_id[:8]}...`")
    if st.button("New Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask for film analysis, streaming info, or manage your watchlist..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""
        headers = {"Authorization": f"Bearer {settings.api_bearer_token}"}
        payload = {
            "session_id": st.session_state.session_id,
            "user_id": st.session_state.user_id,
            "message": prompt,
        }

        with httpx.Client(timeout=60.0) as client:
            with client.stream(
                "POST", f"{settings.backend_api_url}/v1/chat/stream", json=payload, headers=headers
            ) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if line.startswith("data: "):
                        data = line.removeprefix("data: ")
                        if data == "[DONE]":
                            break
                        parsed = json.loads(data)
                        full_reply = parsed["text"]
                        placeholder.markdown(full_reply)

        st.session_state.messages.append({"role": "assistant", "content": full_reply})
