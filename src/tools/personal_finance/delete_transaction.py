from smolagents import Tool
from .utils import load_transactions, save_transactions


class DeleteTransactionTool(Tool):
    name = "delete_transaction"
    description = """
    Deletes a transaction from the CSV file by ID.
    """
    inputs = {
        "transaction_id": {
            "type": "integer",
            "description": "ID of the transaction to delete"
        }
    }
    output_type = "string"

    def forward(self, transaction_id: int) -> str:
        """
        Deletes a transaction by ID.
        
        Args:
            transaction_id: Transaction ID to delete
            
        Returns:
            Confirmation message
            
        Raises:
            ValueError: If transaction not found
        """
        df = load_transactions()
        
        if df.empty:
            raise ValueError("No transactions found")
        
        mask = df["id"] == transaction_id
        if not mask.any():
            raise ValueError(f"Transaction #{transaction_id} not found")
        
        transaction_info = df.loc[mask].iloc[0]
        df = df[~mask]
        save_transactions(df)
        
        return f"Transaction #{transaction_id} deleted: R$ {transaction_info['amount']:.2f} in {transaction_info['category']}"
