# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""SQLite connection manager."""

import sqlite3
import config


def get_connection(db_path: str = None) -> sqlite3.Connection:
    """Create and return a database connection with Row factory enabled."""
    target_path = db_path if db_path is not None else config.DB_NAME
    conn = sqlite3.connect(target_path)
    conn.row_factory = sqlite3.Row
    # Enable foreign keys support
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
