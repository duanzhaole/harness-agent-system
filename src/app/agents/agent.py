# pip install -qU deepagents
from deepagents import create_deep_agent as create_agent
from app.core.llms import deepseek_model
agent = create_agent(
    model=deepseek_model,
    tools=[],
    system_prompt="You are a helpful assistant",
)
