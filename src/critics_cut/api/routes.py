import json
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from config.settings import settings
from critics_cut.agents.director import root_agent
from critics_cut.api.auth import verify_bearer_token
from critics_cut.domain.schemas import ChatRequest

router = APIRouter()
session_service = InMemorySessionService()
runner = Runner(agent=root_agent, app_name=settings.app_name, session_service=session_service)


@router.get("/healthz")
async def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@router.post("/v1/chat/stream", dependencies=[Depends(verify_bearer_token)])
async def chat_stream(payload: ChatRequest) -> StreamingResponse:
    session = await session_service.get_session(
        app_name=settings.app_name, user_id=payload.user_id, session_id=payload.session_id
    )
    if session is None:
        await session_service.create_session(
            app_name=settings.app_name,
            user_id=payload.user_id,
            session_id=payload.session_id,
            state={"user_id": payload.user_id, "watchlist": []},
        )

    user_content = types.Content(role="user", parts=[types.Part(text=payload.message)])

    async def event_generator():
        async for event in runner.run_async(
            user_id=payload.user_id,
            session_id=payload.session_id,
            new_message=user_content,
        ):
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        chunk = json.dumps({"author": event.author, "text": part.text})
                        yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")
