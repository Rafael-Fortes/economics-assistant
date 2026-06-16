import json
import pandas as pd
from smolagents import Tool
from .utils import load_transactions


class ReadTransactionsTool(Tool):
    name = "read_transactions"
    description = """
    Reads transactions with optional filters: date range, category, limit.
    Returns transactions sorted by timestamp (most recent first).
    """
    inputs = {
        "start_date": {
            "type": "string",
            "nullable": True,
            "description": "Optional start date in ISO format (e.g., '2026-06-01')"
        },
        "end_date": {
            "type": "string",
            "nullable": True,
            "description": "Optional end date in ISO format"
        },
        "category": {
            "type": "string",
            "nullable": True,
            "description": "Optional category filter"
        },
        "limit": {
            "type": "integer",
            "nullable": True,
            "description": "Maximum number of transactions to return (default: 50)"
        }
    }
    output_type = "string"

    def forward(
        self,
        start_date: str = None,
        end_date: str = None,
        category: str = None,
        limit: int = None
    ) -> str:
        """
        Reads and filters transactions.
        
        Args:
            start_date: Optional start date filter (ISO format)
            end_date: Optional end date filter (ISO format)
            category: Optional category filter
            limit: Max number of results (default: 50)
            
        Returns:
            JSON string with list of transactions
        """
        df = load_transactions()
        
        if df.empty:
            return json.dumps({"transactions": [], "count": 0})
        
        df["timestamp"] = pd.to_datetime(df["timestamp"])
        
        if start_date:
            df = df[df["timestamp"] >= pd.to_datetime(start_date)]
        
        if end_date:
            df = df[df["timestamp"] <= pd.to_datetime(end_date)]
        
        if category:
            df = df[df["category"] == category]
        
        df = df.sort_values("timestamp", ascending=False)
        
        limit = limit or 50
        df = df.head(limit)
        
        transactions = df.to_dict("records")
        for t in transactions:
            t["timestamp"] = t["timestamp"].isoformat()
        
        return json.dumps({
            "transactions": transactions,
            "count": len(transactions)
        }, ensure_ascii=False, indent=2)
