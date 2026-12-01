# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Input validation and currency conversion routines."""

from datetime import datetime
from typing import Union
import config


def validate_date(date_str: str) -> str:
    """Validate that date_str is a valid real calendar date in YYYY-MM-DD format."""
    if not isinstance(date_str, str):
        raise ValueError("Date must be a string in YYYY-MM-DD format.")
    clean_date = date_str.strip()
    if len(clean_date) != 10:
        raise ValueError("Date must be in YYYY-MM-DD format.")
    try:
        parsed = datetime.strptime(clean_date, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d")
    except ValueError as exc:
        raise ValueError("Date must be a valid date in YYYY-MM-DD format.") from exc


def validate_month(month_str: str) -> str:
    """Validate that month_str is in YYYY-MM format."""
    if not isinstance(month_str, str):
        raise ValueError("Month must be a string in YYYY-MM format.")
    clean_month = month_str.strip()
    if len(clean_month) != 7:
        raise ValueError("Month must be in YYYY-MM format.")
    try:
        parsed = datetime.strptime(clean_month, "%Y-%m")
        return parsed.strftime("%Y-%m")
    except ValueError as exc:
        raise ValueError("Month must be a valid month in YYYY-MM format.") from exc


def validate_amount(amount_input: Union[str, int, float]) -> int:
    """Validate numeric amount in Rupees and convert to integer paise.
    Must be greater than 0.
    """
    if amount_input is None:
        raise ValueError("Amount cannot be empty.")
    if isinstance(amount_input, str):
        cleaned = amount_input.strip().replace(",", "")
        if not cleaned:
            raise ValueError("Amount cannot be empty.")
        try:
            float_val = float(cleaned)
        except ValueError as exc:
            raise ValueError("Amount must be a valid numeric value.") from exc
    elif isinstance(amount_input, (int, float)):
        float_val = float(amount_input)
    else:
        raise ValueError("Amount must be a numeric value.")

    if float_val <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Convert to minor units (paise) with round to avoid IEEE 754 precision issues
    paise = int(round(float_val * 100))
    if paise <= 0:
        raise ValueError("Amount must be at least ₹0.01 (1 paisa).")

    return paise


def validate_type(type_str: str) -> str:
    """Validate transaction type: 'income' or 'expense'."""
    if not isinstance(type_str, str):
        raise ValueError("Transaction type must be 'income' or 'expense'.")
    normalized = type_str.strip().lower()
    if normalized not in config.TRANSACTION_TYPES:
        raise ValueError(
            f"Invalid transaction type '{type_str}'. Must be 'income' or 'expense'."
        )
    return normalized


def validate_category(category_str: str, transaction_type: str) -> str:
    """Validate that category belongs to the allowed list for the transaction type."""
    if not isinstance(category_str, str) or not category_str.strip():
        raise ValueError("Category is required.")
    clean_cat = category_str.strip()

    valid_type = validate_type(transaction_type)
    allowed_categories = (
        config.INCOME_CATEGORIES
        if valid_type == "income"
        else config.EXPENSE_CATEGORIES
    )

    # Case-insensitive match against allowed categories
    for allowed in allowed_categories:
        if clean_cat.lower() == allowed.lower():
            return allowed

    allowed_list_str = ", ".join(allowed_categories)
    raise ValueError(
        f"Invalid category '{clean_cat}' for {valid_type}. Allowed categories: {allowed_list_str}"
    )


def validate_description(description_str: str) -> str:
    """Validate transaction description."""
    if not isinstance(description_str, str):
        raise ValueError("Description must be text.")
    clean_desc = description_str.strip()
    if not clean_desc:
        raise ValueError("Description cannot be empty.")
    if len(clean_desc) > 250:
        raise ValueError("Description is too long (maximum 250 characters).")
    return clean_desc


def format_currency(paise: int) -> str:
    """Format integer paise into human-readable currency string with currency symbol.
    Example: 10050 -> ₹100.50, -5000 -> -₹50.00
    """
    if paise < 0:
        return f"-{config.CURRENCY_SYMBOL}{abs(paise) / 100:.2f}"
    return f"{config.CURRENCY_SYMBOL}{paise / 100:.2f}"


def paise_to_rupees(paise: int) -> float:
    """Convert integer paise to float rupees."""
    return paise / 100.0
