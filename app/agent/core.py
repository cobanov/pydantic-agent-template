from pydantic_ai import Agent

from app.agent.context import AgentDeps
from app.agent.prompts import SYSTEM_PROMPT
from app.config import settings

agent = Agent(
    settings.agent_model,
    deps_type=AgentDeps,
    system_prompt=SYSTEM_PROMPT,
)
