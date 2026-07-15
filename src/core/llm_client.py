import json
from typing import Optional, Dict, Any
from litellm import completion
from ..config.constants import GROQ_API_KEY, GROQ_API_URL, MODEL_NAME


def call_llm(
    system_prompt: str,
    user_prompt: str,
    response_format: Optional[Dict[str, str]] = None,
    model: Optional[str] = None,
    max_retries: int = 1
) -> Dict[str, Any]:
    """
    Makes structured LLM call using litellm with Groq backend.
    
    Args:
        system_prompt: System instructions for the LLM
        user_prompt: User message/query
        response_format: Optional JSON schema for structured output (e.g., {"type": "json_object"})
        model: Optional model override (defaults to MODEL_NAME from config)
        max_retries: Number of retry attempts on failure (default: 1)
        
    Returns:
        Parsed JSON response from LLM
        
    Raises:
        ValueError: If LLM returns invalid JSON after all retries
        Exception: If LLM call fails after all retries
    """
    model_id = model or MODEL_NAME
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]
    
    for attempt in range(max_retries + 1):
        try:
            kwargs = {
                "model": model_id,
                "messages": messages,
                "api_base": GROQ_API_URL,
                "api_key": GROQ_API_KEY,
                "temperature": 0.3,
            }
            
            if response_format:
                kwargs["response_format"] = response_format
            
            response = completion(**kwargs)
            
            content = response.choices[0].message.content
            
            # Parse JSON response
            try:
                return json.loads(content)
            except json.JSONDecodeError as e:
                if attempt < max_retries:
                    # Retry if JSON parsing fails
                    continue
                raise ValueError(f"LLM returned invalid JSON: {content}") from e
                
        except Exception as e:
            if attempt < max_retries:
                continue
            raise Exception(f"LLM call failed after {max_retries + 1} attempts: {str(e)}") from e
    
    raise Exception("Unexpected error in call_llm")
