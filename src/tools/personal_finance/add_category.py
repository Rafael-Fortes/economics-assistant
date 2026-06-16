from smolagents import Tool
from .utils import load_categories, save_categories


class AddCategoryTool(Tool):
    name = "add_category"
    description = """
    Adds a new category to categories.json.
    Checks if category already exists (case-insensitive) before adding.
    """
    inputs = {
        "category_name": {
            "type": "string",
            "description": "Name of the new category"
        },
        "keywords": {
            "type": "array",
            "items": {"type": "string"},
            "description": "List of keywords for classification"
        },
        "description": {
            "type": "string",
            "nullable": True,
            "description": "Optional description of the category"
        }
    }
    output_type = "string"

    def forward(self, category_name: str, keywords: list, description: str = None) -> str:
        """
        Adds a new category to categories.json.
        
        Args:
            category_name: Name of the category
            keywords: List of keywords for classification
            description: Optional category description
            
        Returns:
            Confirmation message
            
        Raises:
            ValueError: If category already exists
        """
        categories = load_categories()
        
        existing_names = [name.lower() for name in categories.keys()]
        if category_name.lower() in existing_names:
            raise ValueError(f"Category '{category_name}' already exists")
        
        categories[category_name] = {
            "keywords": keywords,
            "description": description or "",
            "icon": "",
            "budget_limit": None
        }
        
        save_categories(categories)
        
        return f"Category '{category_name}' added with {len(keywords)} keywords"
