# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me

# Personal Expense & Budget Tracker

A personal finance desktop application built with Python standard libraries: **Tkinter (ttk)**, **SQLite (`sqlite3`)**, and **unittest**.

The application provides dual interfaces:
1. **Menu-Driven CLI** (`main_cli.py`)
2. **Tkinter Desktop GUI** (`main_gui.py`)

Both interfaces share the **exact same core service layer and database queries**, ensuring 100% calculation consistency and feature parity.

---

## 1. Project Architecture

The application adopts a clean, three-tier architecture designed for intermediate Python developers:

```
                  +--------------------------------+
                  |             USERS              |
                  +--------------------------------+
                                  |
                +-----------------+-----------------+
                |                                   |
                v                                   v
        CLI Interface                       GUI Interface
        (main_cli.py)                       (main_gui.py)
                |                                   |
                +-----------------+-----------------+
                                  |
                                  v
                        Service & Business Layer
                        (core/expense_service.py)
                        (core/validators.py)
                                  |
                                  v
                         Database Repository
                    (database/expense_repository.py)
                    (database/connection.py)
                    (database/schema.py)
                                  |
                                  v
                         SQLite Database
                       (expense_tracker.db)
```

### Module Responsibilities

- **`config.py`**: Configuration constants including default database path, currency symbol (`₹`), and valid category lists.
- **`core/validators.py`**: Input boundary validation (date formats, allowed categories, positive amounts) and currency conversion between rupees and paise.
- **`core/expense_service.py`**: Reusable business logic for financial calculations (net balance, monthly summaries, budget status, overspending alerts).
- **`database/connection.py`**: SQLite connection factory enabling row mapping (`sqlite3.Row`) and foreign keys.
- **`database/schema.py`**: DDL schema definitions and automatic table initialization.
- **`database/expense_repository.py`**: Parameterized SQL queries for transactions and monthly budgets.
- **`gui/main_window.py`**: Tkinter application window with Dashboard, Transactions Table, Reports, and Budget Management tabs.
- **`main_cli.py`**: 11-option menu-driven CLI interface.
- **`main_gui.py`**: Entry point for the Tkinter desktop GUI.
- **`tests/`**: Automated unit and integration test suite.

---

## 2. Financial & Money Rules

1. **Integer Minor Units (Paise)**: All monetary values are converted to and stored as integer **paise** (1 Rupee = 100 Paise). This eliminates floating-point rounding errors (e.g., `0.1 + 0.2 != 0.3`).
2. **Separation of Income and Expenses**: Income transactions are never mixed with expense totals.
3. **Budget Status Logic**:
   - `total_expenses <= monthly_budget`: **Within budget** (Positive remaining budget).
   - `total_expenses > monthly_budget`: **Over budget** (Calculates exact overspending).
   - No budget record: **Budget not set**.
4. **Negative Balance Handling**: Handled and clearly labeled with negative currency notation (e.g. `-₹1,500.00`).

---

## 3. Database Schema

The SQLite database (`expense_tracker.db`) initializes automatically when either interface starts:

```sql
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    transaction_date TEXT NOT NULL,
    transaction_type TEXT NOT NULL CHECK (transaction_type IN ('income', 'expense')),
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    amount_paise INTEGER NOT NULL CHECK (amount_paise > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS monthly_budgets (
    budget_id INTEGER PRIMARY KEY AUTOINCREMENT,
    budget_month TEXT NOT NULL UNIQUE,
    limit_paise INTEGER NOT NULL CHECK (limit_paise > 0)
);
```

---

## 4. Setup & Requirements

### Prerequisites
- Python **3.8+** (Standard distribution)
- No third-party pip dependencies required.

### Tkinter Availability Check

Verify that Tkinter is installed with Python:
```bash
python -m tkinter
```

- **Windows / macOS**: Tkinter is bundled with standard python.org installers.
- **Ubuntu / Debian Linux**: If missing, install via:
  ```bash
  sudo apt-get install python3-tk
  ```

---

## 5. Execution Instructions

### Running the CLI Interface
```bash
python main_cli.py
```

#### CLI Menu Options:
```text
 1. Add income
 2. Add expense
 3. View all transactions
 4. Search / filter transactions
 5. Update transaction
 6. Delete transaction
 7. View monthly summary
 8. View category-wise expenses
 9. Set monthly budget
 10. View budget status
 11. Exit
```

### Running the GUI Interface
```bash
python main_gui.py
```

#### GUI Screens:
- **Dashboard**: High-level overview cards displaying monthly Total Income, Total Expenses, Available Balance, Budget Status badge, and recent transaction log.
- **Transactions**: Full transaction table with Search/Filter controls (Month, Type, Category), Add, Edit, and Delete with confirmation.
- **Monthly Reports**: Financial summary cards and category-wise expense breakdown with percentages.
- **Budget Management**: Set budget limit for any month and inspect spent vs remaining status with visual alerts.

---

## 6. Running Tests

Run the complete automated test suite using Python's standard `unittest` framework:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

All 23 unit and integration tests execute against an isolated temporary database, verifying:
- Income and expense creation
- Validation rules (dates, amounts, categories, types)
- Transaction listing, newest-first ordering, filtering
- Updating and deleting records with recalculated summaries
- Exact financial calculations (e.g. ₹10,000 income, ₹2,500 + ₹1,500 expenses -> ₹4,000 total expenses, ₹6,000 balance)
- Budget states (Within budget, Over budget, Budget not set)
- GUI and CLI parity and database persistence

---

## 7. Known Limitations & Future Enhancements

- **Single Currency**: Currently optimized for Indian Rupee (`₹`). Multi-currency support can be added via currency conversion tables.
- **Single User**: Designed for single-user local workstation storage without authentication.
- **Charts / Visualizations**: Focuses on core financial accuracy and standard Tkinter widgets; future versions can incorporate matplotlib or canvas charts.