import json
import pandas as pd
from pathlib import Path
from typing import Dict


DATA_DIR = Path.home() / ".economics-assistant" / "data"
TRANSACTIONS_FILE = DATA_DIR / "transactions.csv"
CATEGORIES_FILE = DATA_DIR / "categories.json"

CSV_COLUMNS = [
    "id",
    "timestamp",
    "amount",
    "category",
    "description",
    "location",
    "transaction_type",
    "payment_method",
    "notes",
]


def ensure_data_dir() -> None:
    """
    Creates ~/.economics-assistant/data/ if it doesn't exist.
    Initializes empty transactions.csv with header and empty categories.json.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not TRANSACTIONS_FILE.exists():
        df = pd.DataFrame(columns=CSV_COLUMNS)
        df.to_csv(TRANSACTIONS_FILE, index=False)

    if not CATEGORIES_FILE.exists():
        with open(CATEGORIES_FILE, "w") as f:
            json.dump({}, f, indent=2)


def load_transactions() -> pd.DataFrame:
    """
    Reads transactions.csv and returns DataFrame.
    Returns empty DataFrame if file doesn't exist.
    """
    ensure_data_dir()

    try:
        df = pd.read_csv(TRANSACTIONS_FILE)
        if df.empty:
            df = pd.DataFrame(columns=CSV_COLUMNS)
        return df
    except (FileNotFoundError, pd.errors.EmptyDataError):
        return pd.DataFrame(columns=CSV_COLUMNS)


def save_transactions(df: pd.DataFrame) -> None:
    """
    Overwrites transactions.csv with DataFrame.
    """
    ensure_data_dir()
    df.to_csv(TRANSACTIONS_FILE, index=False)


def load_categories() -> Dict:
    """
    Reads categories.json and returns dict.
    Returns empty dict if file doesn't exist.
    """
    ensure_data_dir()

    try:
        with open(CATEGORIES_FILE, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_categories(categories: Dict) -> None:
    """
    Overwrites categories.json with dict.
    """
    ensure_data_dir()
    with open(CATEGORIES_FILE, "w") as f:
        json.dump(categories, f, indent=2, ensure_ascii=False)
