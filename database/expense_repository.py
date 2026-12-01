# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Repository layer for executing parameterized SQLite operations.
Follows intermediate Python simplicity standards with clear SQL queries.
"""

import sqlite3
from typing import Any, Dict, List, Optional


def row_to_dict(row: Optional[sqlite3.Row]) -> Optional[Dict[str, Any]]:
    """Convert an sqlite3.Row instance to a standard Python dictionary."""
    if row is None:
        return None
    return dict(row)


def rows_to_list(rows: List[sqlite3.Row]) -> List[Dict[str, Any]]:
    """Convert a list of sqlite3.Row instances to a list of dictionaries."""
    return [dict(row) for row in rows]


def add_transaction(
    conn: sqlite3.Connection,
    transaction_date: str,
    transaction_type: str,
    category: str,
    description: str,
    amount_paise: int,
) -> int:
    """Insert a new transaction and return its generated ID."""
    sql = """
    INSERT INTO transactions (
        transaction_date, transaction_type, category, description, amount_paise
    ) VALUES (?, ?, ?, ?, ?);
    """
    with conn:
        cursor = conn.execute(
            sql,
            (transaction_date, transaction_type, category, description, amount_paise),
        )
        return cursor.lastrowid


def get_all_transactions(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
    """Retrieve all transactions ordered newest first."""
    sql = """
    SELECT transaction_id, transaction_date, transaction_type, category,
           description, amount_paise, created_at
    FROM transactions
    ORDER BY transaction_date DESC, transaction_id DESC;
    """
    cursor = conn.execute(sql)
    return rows_to_list(cursor.fetchall())


def get_transaction(
    conn: sqlite3.Connection, transaction_id: int
) -> Optional[Dict[str, Any]]:
    """Retrieve a single transaction by ID."""
    sql = """
    SELECT transaction_id, transaction_date, transaction_type, category,
           description, amount_paise, created_at
    FROM transactions
    WHERE transaction_id = ?;
    """
    cursor = conn.execute(sql, (transaction_id,))
    return row_to_dict(cursor.fetchone())


def filter_transactions(
    conn: sqlite3.Connection,
    month: Optional[str] = None,
    transaction_type: Optional[str] = None,
    category: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Filter transactions by optional month (YYYY-MM), type ('income'/'expense'), and category."""
    query_parts = [
        "SELECT transaction_id, transaction_date, transaction_type, category, description, amount_paise, created_at",
        "FROM transactions",
        "WHERE 1=1",
    ]
    params: List[Any] = []

    if month:
        # Match YYYY-MM using prefix matching on YYYY-MM-DD
        query_parts.append("AND transaction_date LIKE ?")
        params.append(f"{month}%")

    if transaction_type:
        query_parts.append("AND transaction_type = ?")
        params.append(transaction_type)

    if category:
        query_parts.append("AND category = ?")
        params.append(category)

    query_parts.append("ORDER BY transaction_date DESC, transaction_id DESC;")
    sql = " ".join(query_parts)

    cursor = conn.execute(sql, tuple(params))
    return rows_to_list(cursor.fetchall())


def update_transaction(
    conn: sqlite3.Connection,
    transaction_id: int,
    transaction_date: str,
    transaction_type: str,
    category: str,
    description: str,
    amount_paise: int,
) -> bool:
    """Update an existing transaction. Returns True if row was updated."""
    sql = """
    UPDATE transactions
    SET transaction_date = ?,
        transaction_type = ?,
        category = ?,
        description = ?,
        amount_paise = ?
    WHERE transaction_id = ?;
    """
    with conn:
        cursor = conn.execute(
            sql,
            (
                transaction_date,
                transaction_type,
                category,
                description,
                amount_paise,
                transaction_id,
            ),
        )
        return cursor.rowcount > 0


def delete_transaction(conn: sqlite3.Connection, transaction_id: int) -> bool:
    """Delete a transaction by its ID. Returns True if row was deleted."""
    sql = "DELETE FROM transactions WHERE transaction_id = ?;"
    with conn:
        cursor = conn.execute(sql, (transaction_id,))
        return cursor.rowcount > 0


def set_monthly_budget(
    conn: sqlite3.Connection, budget_month: str, limit_paise: int
) -> int:
    """Upsert monthly budget limit for a specific month (YYYY-MM)."""
    sql = """
    INSERT INTO monthly_budgets (budget_month, limit_paise)
    VALUES (?, ?)
    ON CONFLICT(budget_month) DO UPDATE SET limit_paise = excluded.limit_paise;
    """
    with conn:
        cursor = conn.execute(sql, (budget_month, limit_paise))
        return cursor.lastrowid


def get_monthly_budget(
    conn: sqlite3.Connection, budget_month: str
) -> Optional[Dict[str, Any]]:
    """Retrieve monthly budget record for a given month (YYYY-MM)."""
    sql = """
    SELECT budget_id, budget_month, limit_paise
    FROM monthly_budgets
    WHERE budget_month = ?;
    """
    cursor = conn.execute(sql, (budget_month,))
    return row_to_dict(cursor.fetchone())


def get_month_transactions(
    conn: sqlite3.Connection, month: str
) -> List[Dict[str, Any]]:
    """Retrieve all transactions occurring in a specific month (YYYY-MM)."""
    return filter_transactions(conn, month=month)


def get_category_expense_totals(
    conn: sqlite3.Connection, month: str
) -> List[Dict[str, Any]]:
    """Retrieve total expense amount per category for a specific month (YYYY-MM)."""
    sql = """
    SELECT category, SUM(amount_paise) AS total_paise
    FROM transactions
    WHERE transaction_type = 'expense'
      AND transaction_date LIKE ?
    GROUP BY category
    ORDER BY total_paise DESC;
    """
    cursor = conn.execute(sql, (f"{month}%",))
    return rows_to_list(cursor.fetchall())
