# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Application configuration constants for Personal Expense & Budget Tracker.
Intermediate Python standard library implementation.
"""

from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).resolve().parent

# Database configuration
DB_NAME = str(BASE_DIR / "expense_tracker.db")

# Currency configuration
CURRENCY_SYMBOL = "₹"

# Allowed transaction types
TRANSACTION_TYPES = ("income", "expense")

# Predefined categories as per specification
EXPENSE_CATEGORIES = (
    "Food",
    "Transport",
    "Education",
    "Shopping",
    "Bills",
    "Health",
    "Entertainment",
    "Other",
)

INCOME_CATEGORIES = (
    "Salary",
    "Allowance",
    "Freelance",
    "Gift",
    "Other",
)
