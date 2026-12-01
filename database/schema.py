# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Database schema definition and initialization."""

import sqlite3
from database.connection import get_connection

CREATE_TRANSACTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date TEXT NOT NULL,
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('income', 'expense')),
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

CREATE_MONTHLY_BUDGETS_TABLE = """
CREATE TABLE IF NOT EXISTS monthly_budgets (
    budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
    budget_month TEXT NOT NULL UNIQUE,
    limit_paise INTEGER NOT NULL CHECK (limit_paise > 0)
);
"""


def create_tables(conn: sqlite3.Connection) -> None:
    """Create all required tables if they do not exist."""
    with conn:
        conn.execute(CREATE_TRANSACTIONS_TABLE)
        conn.execute(CREATE_MONTHLY_BUDGETS_TABLE)


def init_db(db_path: str = None) -> None:
    """Initialize database tables using the configured connection."""
    conn = get_connection(db_path)
    try:
        create_tables(conn)
    finally:
        conn.close()
