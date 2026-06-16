import json
from smolagents import Tool
from .utils import load_categories


class ClassifyCategoryTool(Tool):
    name = "classify_category"
    description = """
    Classifies a transaction into a category based on description and optional location.
    Uses keyword matching (rule-based) with fallback to "Outros" if no match found.
    
    Returns a JSON string with: category, confidence (0.0-1.0), method ("rule" or "llm")
    """
    inputs = {
        "description": {
            "type": "string",
            "description": "Transaction description to classify"
        },
        "location": {
            "type": "string",
            "nullable": True,
            "description": "Optional location/context of the transaction"
        }
    }
    output_type = "string"

    def forward(self, description: str, location: str = None) -> str:
        """
        Classifies transaction into category using hybrid approach (keywords + fallback).
        
        Args:
            description: Transaction description
            location: Optional location context
            
        Returns:
            JSON string with classification result
        """
        categories = load_categories()
        
        if not categories:
            return json.dumps({
                "category": "Outros",
                "confidence": 0.3,
                "method": "fallback"
            })
        
        search_text = f"{description} {location or ''}".lower()
        
        for category_name, category_data in categories.items():
            keywords = category_data.get("keywords", [])
            for keyword in keywords:
                if keyword.lower() in search_text:
                    return json.dumps({
                        "category": category_name,
                        "confidence": 1.0,
                        "method": "rule"
                    })
        
        return json.dumps({
            "category": "Outros",
            "confidence": 0.3,
            "method": "fallback"
        })
