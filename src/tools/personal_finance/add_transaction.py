from smolagents import Tool
from .utils import manager_request

class AddTransactionTool(Tool):
    name = "add_transaction"
    description = "Add a new transaction to the database"
    inputs = {
        "amount": {
            "type": "number",
            "description": "O valor da transação"
        },
        "description": {
            "type": "string",
            "description": "A descrição da transação"
        },
    }
    output_type = "string"

    def forward(self, amount: float, description: str):
        """
        Add a new transaction to the database

        Args:
            amount: The amount of the transaction
            description: The description of the transaction

        Returns:
            The transaction created
        """
        body = {
            "amount": amount,
            "description": description,
        }
        response = manager_request("manager/transaction", "POST", body)
        return f"Transaction added successfully: {response['data']['transaction']}"

if __name__ == "__main__":
    tool = AddTransactionTool()
    print(tool.forward(amount=100, description="Test transaction"))