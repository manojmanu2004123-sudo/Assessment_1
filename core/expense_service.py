# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Service layer for Personal Expense & Budget Tracker.
Contains core financial calculations and business workflows.
Shared by both CLI and GUI interfaces.
"""

from typing import Any, Dict, List, Optional, Union
from database.connection import get_connection
from database.schema import create_tables
from database import expense_repository as repo
from core.validators import (
    validate_date,
    validate_month,
    validate_amount,
    validate_type,
    validate_category,
    validate_description,
    format_currency,
)


def _get_active_conn(db_path: Optional[str] = None):
    """Obtain a database connection and ensure tables exist."""
    conn = get_connection(db_path)
    create_tables(conn)
    return conn


# --- Calculation Helpers ---


def calculate_balance(total_income_paise: int, total_expenses_paise: int) -> int:
    """Calculate net balance in paise: income - expenses."""
    return total_income_paise - total_expenses_paise


def calculate_remaining_budget(
    budget_limit_paise: int, total_expenses_paise: int
) -> int:
    """Calculate remaining budget in paise: limit - expenses."""
    return budget_limit_paise - total_expenses_paise


# --- Transaction Services ---


def record_income(
    date: str,
    category: str,
    description: str,
    amount: Union[str, int, float],
    db_path: Optional[str] = None,
) -> int:
    """Validate and record an income transaction. Returns the new transaction_id."""
    clean_date = validate_date(date)
    clean_type = "income"
    clean_category = validate_category(category, clean_type)
    clean_desc = validate_description(description)
    amount_paise = validate_amount(amount)

    conn = _get_active_conn(db_path)
    try:
        return repo.add_transaction(
            conn, clean_date, clean_type, clean_category, clean_desc, amount_paise
        )
    finally:
        conn.close()


def record_expense(
    date: str,
    category: str,
    description: str,
    amount: Union[str, int, float],
    db_path: Optional[str] = None,
) -> int:
    """Validate and record an expense transaction. Returns the new transaction_id."""
    clean_date = validate_date(date)
    clean_type = "expense"
    clean_category = validate_category(category, clean_type)
    clean_desc = validate_description(description)
    amount_paise = validate_amount(amount)

    conn = _get_active_conn(db_path)
    try:
        return repo.add_transaction(
            conn, clean_date, clean_type, clean_category, clean_desc, amount_paise
        )
    finally:
        conn.close()


def list_transactions(
    month: Optional[str] = None,
    transaction_type: Optional[str] = None,
    category: Optional[str] = None,
    db_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Retrieve filtered transactions with formatted currency string added."""
    clean_month = validate_month(month) if month else None
    clean_type = validate_type(transaction_type) if transaction_type else None
    clean_cat = category.strip() if category and category.strip() else None

    conn = _get_active_conn(db_path)
    try:
        records = repo.filter_transactions(
            conn, month=clean_month, transaction_type=clean_type, category=clean_cat
        )
        for r in records:
            r["formatted_amount"] = format_currency(r["amount_paise"])
        return records
    finally:
        conn.close()


def get_transaction(
    transaction_id: int, db_path: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """Retrieve a single transaction by ID with formatted currency."""
    if not isinstance(transaction_id, int) or transaction_id <= 0:
        raise ValueError("Transaction ID must be a positive integer.")

    conn = _get_active_conn(db_path)
    try:
        record = repo.get_transaction(conn, transaction_id)
        if record:
            record["formatted_amount"] = format_currency(record["amount_paise"])
        return record
    finally:
        conn.close()


def edit_transaction(
    transaction_id: int,
    date: str,
    transaction_type: str,
    category: str,
    description: str,
    amount: Union[str, int, float],
    db_path: Optional[str] = None,
) -> bool:
    """Validate inputs and update an existing transaction."""
    if not isinstance(transaction_id, int) or transaction_id <= 0:
        raise ValueError("Transaction ID must be a positive integer.")

    clean_date = validate_date(date)
    clean_type = validate_type(transaction_type)
    clean_category = validate_category(category, clean_type)
    clean_desc = validate_description(description)
    amount_paise = validate_amount(amount)

    conn = _get_active_conn(db_path)
    try:
        # Check transaction existence
        existing = repo.get_transaction(conn, transaction_id)
        if not existing:
            raise ValueError(f"Transaction #{transaction_id} not found.")

        return repo.update_transaction(
            conn,
            transaction_id,
            clean_date,
            clean_type,
            clean_category,
            clean_desc,
            amount_paise,
        )
    finally:
        conn.close()


def remove_transaction(transaction_id: int, db_path: Optional[str] = None) -> bool:
    """Delete a transaction by ID."""
    if not isinstance(transaction_id, int) or transaction_id <= 0:
        raise ValueError("Transaction ID must be a positive integer.")

    conn = _get_active_conn(db_path)
    try:
        existing = repo.get_transaction(conn, transaction_id)
        if not existing:
            raise ValueError(f"Transaction #{transaction_id} not found.")
        return repo.delete_transaction(conn, transaction_id)
    finally:
        conn.close()


# --- Budget & Summary Services ---


def save_budget(
    month: str, limit_amount: Union[str, int, float], db_path: Optional[str] = None
) -> int:
    """Set or update the monthly expense budget for a given month (YYYY-MM)."""
    clean_month = validate_month(month)
    limit_paise = validate_amount(limit_amount)

    conn = _get_active_conn(db_path)
    try:
        return repo.set_monthly_budget(conn, clean_month, limit_paise)
    finally:
        conn.close()


def get_budget_status(
    month: str, db_path: Optional[str] = None
) -> Dict[str, Any]:
    """Retrieve budget and spending status for a specific month (YYYY-MM)."""
    clean_month = validate_month(month)
    conn = _get_active_conn(db_path)
    try:
        budget_record = repo.get_monthly_budget(conn, clean_month)
        month_txs = repo.get_month_transactions(conn, clean_month)

        total_expenses_paise = sum(
            tx["amount_paise"] for tx in month_txs if tx["transaction_type"] == "expense"
        )

        if budget_record is None:
            return {
                "month": clean_month,
                "has_budget": False,
                "budget_paise": None,
                "total_expenses_paise": total_expenses_paise,
                "remaining_budget_paise": None,
                "status": "Budget not set",
                "formatted_budget": "Budget not set",
                "formatted_expenses": format_currency(total_expenses_paise),
                "formatted_remaining": "N/A",
            }

        budget_paise = budget_record["limit_paise"]
        remaining_paise = calculate_remaining_budget(budget_paise, total_expenses_paise)
        status = "Over budget" if total_expenses_paise > budget_paise else "Within budget"

        return {
            "month": clean_month,
            "has_budget": True,
            "budget_paise": budget_paise,
            "total_expenses_paise": total_expenses_paise,
            "remaining_budget_paise": remaining_paise,
            "status": status,
            "formatted_budget": format_currency(budget_paise),
            "formatted_expenses": format_currency(total_expenses_paise),
            "formatted_remaining": format_currency(remaining_paise),
        }
    finally:
        conn.close()


def get_monthly_summary(
    month: str, db_path: Optional[str] = None
) -> Dict[str, Any]:
    """Calculate complete financial summary for a month: income, expenses, balance, and budget."""
    clean_month = validate_month(month)
    conn = _get_active_conn(db_path)
    try:
        month_txs = repo.get_month_transactions(conn, clean_month)
        budget_info = get_budget_status(clean_month, db_path=db_path)

        total_income_paise = sum(
            tx["amount_paise"] for tx in month_txs if tx["transaction_type"] == "income"
        )
        total_expenses_paise = sum(
            tx["amount_paise"] for tx in month_txs if tx["transaction_type"] == "expense"
        )
        balance_paise = calculate_balance(total_income_paise, total_expenses_paise)

        return {
            "month": clean_month,
            "total_income_paise": total_income_paise,
            "total_expenses_paise": total_expenses_paise,
            "balance_paise": balance_paise,
            "transaction_count": len(month_txs),
            "formatted_income": format_currency(total_income_paise),
            "formatted_expenses": format_currency(total_expenses_paise),
            "formatted_balance": format_currency(balance_paise),
            "budget_status": budget_info,
        }
    finally:
        conn.close()


def get_category_summary(
    month: str, db_path: Optional[str] = None
) -> List[Dict[str, Any]]:
    """Retrieve expense totals broken down by category for the given month."""
    clean_month = validate_month(month)
    conn = _get_active_conn(db_path)
    try:
        totals = repo.get_category_expense_totals(conn, clean_month)
        for t in totals:
            t["formatted_total"] = format_currency(t["total_paise"])
        return totals
    finally:
        conn.close()


def get_all_time_summary(db_path: Optional[str] = None) -> Dict[str, Any]:
    """Calculate overall all-time totals for the dashboard."""
    conn = _get_active_conn(db_path)
    try:
        all_txs = repo.get_all_transactions(conn)
        total_income = sum(
            tx["amount_paise"] for tx in all_txs if tx["transaction_type"] == "income"
        )
        total_expenses = sum(
            tx["amount_paise"] for tx in all_txs if tx["transaction_type"] == "expense"
        )
        balance = calculate_balance(total_income, total_expenses)
        return {
            "total_income_paise": total_income,
            "total_expenses_paise": total_expenses,
            "balance_paise": balance,
            "transaction_count": len(all_txs),
            "formatted_income": format_currency(total_income),
            "formatted_expenses": format_currency(total_expenses),
            "formatted_balance": format_currency(balance),
        }
    finally:
        conn.close()
