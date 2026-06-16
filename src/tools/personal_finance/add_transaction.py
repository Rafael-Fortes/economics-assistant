from datetime import datetime
import pandas as pd
from smolagents import Tool
from .utils import load_transactions, save_transactions, ensure_data_dir


class AddTransactionTool(Tool):
    name = "add_transaction"
    description = """
    Registers a new transaction in the CSV file.
    Validates amount > 0, generates incremental ID, adds timestamp automatically.
    """
    inputs = {
        "amount": {
            "type": "number",
            "description": "Transaction amount (must be positive)"
        },
        "description": {
            "type": "string",
            "description": "Transaction description"
        },
        "category": {
            "type": "string",
            "description": "Transaction category"
        },
        "location": {
            "type": "string",
            "nullable": True,
            "description": "Optional location/place of transaction"
        },
        "payment_method": {
            "type": "string",
            "nullable": True,
            "description": "Optional payment method (credit_card, debit_card, cash, etc.)"
        },
        "notes": {
            "type": "string",
            "nullable": True,
            "description": "Optional additional notes"
        }
    }
    output_type = "string"

    def forward(
        self,
        amount: float,
        description: str,
        category: str,
        location: str = None,
        payment_method: str = None,
        notes: str = None
    ) -> str:
        """
        Adds a new transaction to the CSV file.
        
        Args:
            amount: Transaction amount (must be > 0)
            description: Transaction description
            category: Category name
            location: Optional location
            payment_method: Optional payment method
            notes: Optional notes
            
        Returns:
            Confirmation message with transaction ID
            
        Raises:
            ValueError: If amount <= 0
        """
        if amount <= 0:
            raise ValueError(f"Amount must be positive, got {amount}")
        
        ensure_data_dir()
        df = load_transactions()
        
        if df.empty or "id" not in df.columns:
            new_id = 1
        else:
            new_id = int(df["id"].max()) + 1 if not df["id"].isna().all() else 1
        
        timestamp = datetime.now().isoformat()
        
        new_transaction = {
            "id": new_id,
            "timestamp": timestamp,
            "amount": amount,
            "category": category,
            "description": description,
            "location": location or "",
            "transaction_type": "expense",
            "payment_method": payment_method or "",
            "notes": notes or ""
        }
        
        df = pd.concat([df, pd.DataFrame([new_transaction])], ignore_index=True)
        save_transactions(df)
        
        return f"Transaction #{new_id} added: R$ {amount:.2f} in {category} - {description}"
