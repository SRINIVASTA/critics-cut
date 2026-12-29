import logging
from typing import Any
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.adk.tools import BaseTool, ToolContext
from google.genai import types
from critics_cut.security.policies import detect_prompt_injection, redact_pii

logger = logging.getLogger("critics_cut.security")

def before_model_guardrail(
    callback_context: CallbackContext, llm_request: LlmRequest
) -> LlmResponse | None:
    """Layer 1: Scan ONLY the latest user turn for prompt injections and redact PII."""
    if not llm_request.contents:
        return None

    # Only inspect the latest message if it came from the user
    latest_content = llm_request.contents[-1]
    if latest_content.role == "user":
        for part in latest_content.parts or []:
            if part.text:
                if detect_prompt_injection(part.text):
                    logger.warning("Blocked prompt injection in agent=%s", callback_context.agent_name)
                    return LlmResponse(
                        content=types.Content(
                            role="model",
                            parts=[types.Part(text="Request blocked by Critic's Cut security policy.")],
                        )
                    )
                part.text = redact_pii(part.text)
    return None

def before_tool_guardrail(
    tool: BaseTool, args: dict[str, Any], tool_context: ToolContext
) -> dict[str, Any] | None:
    """Layer 2: Enforce rate limits and validate arguments before tool execution."""
    if tool.name == "add_to_watchlist":
        current_items = tool_context.state.get("watchlist", [])
        if len(current_items) >= 100:
            logger.warning("Watchlist cap exceeded for user=%s", tool_context.state.get("user_id"))
            return {"ok": False, "error": "Enterprise watchlist limit (100 titles) reached."}
    return None

def after_model_guardrail(
    callback_context: CallbackContext, llm_response: LlmResponse
) -> LlmResponse | None:
    """Layer 3: Scrub any accidental PII leakage in model outputs."""
    if llm_response.content and llm_response.content.parts:
        for part in llm_response.content.parts:
            if part.text:
                part.text = redact_pii(part.text)
    return None
