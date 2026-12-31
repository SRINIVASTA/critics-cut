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
from critics_cut.agents.director import create_director_agent

st.set_page_config(page_title="Critic's Cut | Enterprise Film AI", page_icon="🎬", layout="wide")
st.title("🎬 Critic's Cut — Enterprise Film Intelligence")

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

    st.subheader("🤖 Model Selection")
    selected_model = st.selectbox(
        "Active Gemini Model",
        options=[
            "gemini-3.8-flash",
            "gemini-4-hydrogen",
            "gemini-3.5-flash-lite",
            "gemini-3.6-flash",
            "gemini-3.1-flash-lite",
        ],
        index=0,
        help="Switch models instantly if one experiences temporary 503 high demand.",
    )

    st.divider()
    st.subheader("Session Context")
    st.text_input("User ID", key="user_id")
    st.caption(f"Session: `{st.session_state.session_id[:8]}...`")
    if st.button("New Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()


@st.cache_resource
def get_shared_session_service() -> InMemorySessionService:
    """Keep user session state alive even if you switch models mid-conversation."""
    return InMemorySessionService()


@st.cache_resource
def get_adk_runner(model_name: str) -> Runner:
    """Build and cache a Runner for the selected Gemini model."""
    settings.director_model = model_name
    settings.worker_model = model_name
    agent = create_director_agent()
    return Runner(
        agent=agent,
        app_name=settings.app_name,
        session_service=get_shared_session_service(),
    )


session_service = get_shared_session_service()
runner = get_adk_runner(selected_model)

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
    actions_taken: list[str] = []

    with st.status("Director coordinating subagents...", expanded=False) as status:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_content,
        ):
            if not event.content or not event.content.parts:
                continue
            for part in event.content.parts:
                # Skip internal thinking tokens
                if getattr(part, "thought", False):
                    continue
                if getattr(part, "function_call", None):
                    fn_name = part.function_call.name
                    actions_taken.append(f"`{event.author}` → `{fn_name}()`")
                    status.write(f"Executing: `{event.author}` → `{fn_name}()`")
                elif part.text:
                    if event.author in (settings.app_name, "critics_cut_director"):
                        full_reply = (
                            f"{full_reply}\n\n{part.text}".strip()
                            if full_reply and part.text not in full_reply
                            else part.text
                        )
                        placeholder.markdown(full_reply)

        status.update(label="Completed", state="complete", expanded=False)

    if not full_reply.strip():
        full_reply = (
            f"Completed actions: {', '.join(actions_taken)}."
            if actions_taken
            else "Request processed."
        )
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
            st.info("Tip: Switch to another model in the sidebar dropdown and resend your message.")
