from smolagents import Tool
from .utils import load_transactions, save_transactions


class UpdateTransactionTool(Tool):
    name = "update_transaction"
    description = """
    Updates a specific field of an existing transaction.
    Locates transaction by ID and updates the specified field.
    """
    inputs = {
        "transaction_id": {
            "type": "integer",
            "description": "ID of the transaction to update"
        },
        "field": {
            "type": "string",
            "description": "Field name to update (e.g., 'category', 'amount', 'description')"
        },
        "new_value": {
            "type": "string",
            "description": "New value for the field (will be cast to appropriate type)"
        }
    }
    output_type = "string"

    def forward(self, transaction_id: int, field: str, new_value: str) -> str:
        """
        Updates a transaction field.
        
        Args:
            transaction_id: Transaction ID
            field: Field name to update
            new_value: New value (as string, will be cast if needed)
            
        Returns:
            Confirmation message
            
        Raises:
            ValueError: If transaction not found or field invalid
        """
        df = load_transactions()
        
        if df.empty:
            raise ValueError("No transactions found")
        
        if field not in df.columns:
            raise ValueError(f"Invalid field '{field}'. Valid fields: {list(df.columns)}")
        
        mask = df["id"] == transaction_id
        if not mask.any():
            raise ValueError(f"Transaction #{transaction_id} not found")
        
        if field == "amount":
            new_value = float(new_value)
            if new_value <= 0:
                raise ValueError("Amount must be positive")
        
        df.loc[mask, field] = new_value
        save_transactions(df)
        
        return f"Transaction #{transaction_id} updated: {field} = {new_value}"
