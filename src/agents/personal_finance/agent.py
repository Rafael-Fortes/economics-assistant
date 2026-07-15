from smolagents import ToolCallingAgent, LiteLLMModel
from .prompts import PERSONAL_FINANCE_SYSTEM_PROMPT
from ...tools.personal_finance import (
    AddTransactionTool,
)

from ...config.constants import GROQ_API_URL, GROQ_API_KEY


def create_agent(model_id: str = "groq/llama-3.3-70b-versatile") -> ToolCallingAgent:
    """
    Factory to create Personal Finance Agent.
    
    Args:
        model_id: LiteLLM model ID (default: Groq Llama 3.3)
    
    Returns:
        ToolCallingAgent configured with personal finance tools
    """
    model = LiteLLMModel(
        model_id=model_id,
        api_base=GROQ_API_URL,
        api_key=GROQ_API_KEY,
    )

    tools = [
        AddTransactionTool(),
    ]
    
    agent = ToolCallingAgent(
        tools=tools,
        model=model,
    )
    
    return agent
