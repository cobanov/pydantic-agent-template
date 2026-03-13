from pydantic_ai import Agent
from dotenv import load_dotenv

import os
from app.agent.context import AgentDeps
from app.agent.prompts import SYSTEM_PROMPT

load_dotenv()

model_name = os.getenv('MODEL_NAME')
    

agent = Agent(
    model=model_name,
    deps_type=AgentDeps,
    system_prompt=SYSTEM_PROMPT,
)
