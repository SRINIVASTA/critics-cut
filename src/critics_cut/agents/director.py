from pathlib import Path
import yaml
from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool
from config.settings import settings
from critics_cut.agents.subagents import build_subagents
from critics_cut.security.callbacks import after_model_guardrail, before_model_guardrail

_DIRECTOR_PROMPT = yaml.safe_load(
    (Path(__file__).resolve().parent.parent / "prompts" / "director.yaml").read_text(encoding="utf-8")
)

def create_director_agent() -> LlmAgent:
    specialist_tools = [AgentTool(agent=agent) for agent in build_subagents()]
    return LlmAgent(
        name=_DIRECTOR_PROMPT["name"],
        model=settings.director_model,
        description=_DIRECTOR_PROMPT["description"],
        instruction=_DIRECTOR_PROMPT["instruction"],
        tools=specialist_tools,
        before_model_callback=before_model_guardrail,
        after_model_callback=after_model_guardrail,
    )

root_agent = create_director_agent()
