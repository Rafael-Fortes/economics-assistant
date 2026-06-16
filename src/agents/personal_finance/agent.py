from smolagents import ToolCallingAgent, LiteLLMModel
from .prompts import PERSONAL_FINANCE_SYSTEM_PROMPT
from ...tools.personal_finance import (
    AddTransactionTool,
    ClassifyCategoryTool,
    GetReportTool,
    AddCategoryTool,
    ReadTransactionsTool,
    GetInsightsTool,
    UpdateTransactionTool,
    DeleteTransactionTool,
)


def create_agent(model_id: str = "groq/llama-3.3-70b-versatile") -> ToolCallingAgent:
    """
    Factory to create Personal Finance Agent.
    
    Args:
        model_id: LiteLLM model ID (default: Groq Llama 3.3)
    
    Returns:
        ToolCallingAgent configured with personal finance tools
    """
    model = LiteLLMModel(model_id=model_id)
    
    tools = [
        AddTransactionTool(),
        ClassifyCategoryTool(),
        GetReportTool(),
        AddCategoryTool(),
        ReadTransactionsTool(),
        GetInsightsTool(),
        UpdateTransactionTool(),
        DeleteTransactionTool(),
    ]
    
    agent = ToolCallingAgent(
        tools=tools,
        model=model,
        system_prompt=PERSONAL_FINANCE_SYSTEM_PROMPT,
        max_steps=10,
    )
    
    return agent
