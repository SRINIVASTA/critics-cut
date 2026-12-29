import os
import sys
from pathlib import Path

# 1. MUST come first so Streamlit Cloud finds config/ and src/
ROOT_DIR = Path(__file__).resolve().parent.parent
for path in (str(ROOT_DIR), str(ROOT_DIR / "src")):
    if path not in sys.path:
        sys.path.insert(0, path)

import asyncio
import uuid
import streamlit as st
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.genai.errors import APIError

from config.settings import settings
from critics_cut.agents.director import root_agent

st.set_page_config(page_title="Critic's Cut | Enterprise Film AI", page_icon="🎬", layout="wide")
st.title("🎬 Critic's Cut — Enterprise Film Intelligence")


@st.cache_resource
def get_adk_runtime() -> tuple[Runner, InMemorySessionService]:
    """Initialize ADK Runner and SessionService once across Streamlit reruns."""
    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=settings.app_name,
        session_service=session_service,
    )
    return runner, session_service


runner, session_service = get_adk_runtime()

if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "user_id" not in st.session_state:
    st.session_state.user_id = "enterprise_user_01"
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.subheader("🔑 API Authentication")
    api_key_input = st.text_input(
        "Google Gemini API Key",
        value=os.environ.get("GOOGLE_API_KEY", settings.google_api_key),
        type="password",
        placeholder="AIzaSy...",
        help="Enter your Google AI Studio API key.",
    )
    if api_key_input:
        os.environ["GOOGLE_API_KEY"] = api_key_input.strip()

    st.divider()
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


async def stream_agent_response(user_id: str, session_id: str, prompt: str, placeholder) -> str:
    session = await session_service.get_session(
        app_name=settings.app_name, user_id=user_id, session_id=session_id
    )
    if session is None:
        await session_service.create_session(
            app_name=settings.app_name,
            user_id=user_id,
            session_id=session_id,
            state={"user_id": user_id, "watchlist": []},
        )

    user_content = types.Content(role="user", parts=[types.Part(text=prompt)])
    full_reply = ""

    async for event in runner.run_async(
        user_id=user_id,
        session_id=session_id,
        new_message=user_content,
    ):
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    full_reply = part.text
                    placeholder.markdown(full_reply)

    return full_reply


if prompt := st.chat_input("Ask for film analysis, streaming info, or manage your watchlist..."):
    if not os.environ.get("GOOGLE_API_KEY"):
        st.warning("Please enter your Google Gemini API Key in the sidebar first.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        placeholder = st.empty()
        try:
            reply = asyncio.run(
                stream_agent_response(
                    st.session_state.user_id,
                    st.session_state.session_id,
                    prompt,
                    placeholder,
                )
            )
            st.session_state.messages.append({"role": "assistant", "content": reply})
        except APIError as exc:
            st.error(f"Gemini API Error ({exc.code}): {exc.message}")
            st.info("Tip: If you see a 503 'high demand' error, wait 3 seconds and resend your message.")
