from pathlib import Path
import yaml
from google.adk.agents import LlmAgent
from config.settings import settings
from critics_cut.security.callbacks import (
    after_model_guardrail,
    before_model_guardrail,
    before_tool_guardrail,
)
from critics_cut.tools.mcp_registry import get_catalog_toolsets
from critics_cut.tools.watchlist import add_to_watchlist, get_watchlist, remove_from_watchlist

_PROMPTS_PATH = Path(__file__).resolve().parent.parent / "prompts" / "subagents.yaml"
_PROMPTS = yaml.safe_load(_PROMPTS_PATH.read_text(encoding="utf-8"))


def build_subagents() -> list[LlmAgent]:
    critic = LlmAgent(
        name="critic_specialist",
        model=settings.worker_model,
        description=_PROMPTS["critic_specialist"]["description"],
        instruction=_PROMPTS["critic_specialist"]["instruction"],
        before_model_callback=before_model_guardrail,
        after_model_callback=after_model_guardrail,
    )

    catalog = LlmAgent(
        name="catalog_specialist",
        model=settings.worker_model,
        description=_PROMPTS["catalog_specialist"]["description"],
        instruction=_PROMPTS["catalog_specialist"]["instruction"],
        tools=get_catalog_toolsets(),
        before_model_callback=before_model_guardrail,
        before_tool_callback=before_tool_guardrail,
        after_model_callback=after_model_guardrail,
    )

    watchlist = LlmAgent(
        name="watchlist_specialist",
        model=settings.worker_model,
        description=_PROMPTS["watchlist_specialist"]["description"],
        instruction=_PROMPTS["watchlist_specialist"]["instruction"],
        tools=[add_to_watchlist, get_watchlist, remove_from_watchlist],
        before_model_callback=before_model_guardrail,
        before_tool_callback=before_tool_guardrail,
        after_model_callback=after_model_guardrail,
    )

    return [critic, catalog, watchlist]
