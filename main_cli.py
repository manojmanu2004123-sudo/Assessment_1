# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Personal Expense & Budget Tracker - CLI Interface.
Menu-driven command line interface adhering to intermediate Python standards.
All financial logic is delegated directly to the shared service layer.
"""

import sys
from datetime import datetime
from typing import Optional

# Ensure UTF-8 output encoding on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

import config
from core import expense_service as service
from core.validators import format_currency


def print_header(title: str) -> None:
    """Print a clean section header."""
    print("\n" + "=" * 50)
    print(title.center(50))
    print("=" * 50)


def get_current_date() -> str:
    """Return today's date formatted as YYYY-MM-DD."""
    return datetime.today().strftime("%Y-%m-%d")


def get_current_month() -> str:
    """Return the current month formatted as YYYY-MM."""
    return datetime.today().strftime("%Y-%m")


def prompt_date(prompt_text: str = "Enter date (YYYY-MM-DD, press Enter for today): ") -> str:
    """Prompt user for a date, defaulting to today."""
    raw = input(prompt_text).strip()
    return raw if raw else get_current_date()


def prompt_month(prompt_text: str = "Enter month (YYYY-MM, press Enter for current month): ") -> str:
    """Prompt user for a month, defaulting to current month."""
    raw = input(prompt_text).strip()
    return raw if raw else get_current_month()


def display_transactions_table(transactions: list) -> None:
    """Display a formatted table of transactions."""
    if not transactions:
        print("\nNo transactions found.")
        return

    print("\n" + "-" * 75)
    print(f"{'ID':<6} {'Date':<12} {'Type':<9} {'Category':<15} {'Amount':<12} {'Description'}")
    print("-" * 75)
    for tx in transactions:
        print(
            f"{tx['transaction_id']:<6} "
            f"{tx['transaction_date']:<12} "
            f"{tx['transaction_type'].capitalize():<9} "
            f"{tx['category']:<15} "
            f"{tx['formatted_amount']:<12} "
            f"{tx['description']}"
        )
    print("-" * 75)
    print(f"Total transactions listed: {len(transactions)}")


def handle_add_income() -> None:
    """Handle adding an income transaction."""
    print_header("ADD INCOME")
    date_val = prompt_date()

    print("\nAvailable Income Categories:")
    for idx, cat in enumerate(config.INCOME_CATEGORIES, 1):
        print(f"  {idx}. {cat}")
    cat_choice = input("Enter category name or number: ").strip()

    category = cat_choice
    if cat_choice.isdigit():
        num = int(cat_choice)
        if 1 <= num <= len(config.INCOME_CATEGORIES):
            category = config.INCOME_CATEGORIES[num - 1]

    description = input("Enter description: ").strip()
    amount_str = input(f"Enter amount in {config.CURRENCY_SYMBOL}: ").strip()

    try:
        tx_id = service.record_income(date_val, category, description, amount_str)
        tx = service.get_transaction(tx_id)
        print(f"\n[SUCCESS] Income recorded successfully! (ID: #{tx_id}, Amount: {tx['formatted_amount']})")
    except ValueError as err:
        print(f"\n[ERROR] Failed to record income: {err}")


def handle_add_expense() -> None:
    """Handle adding an expense transaction."""
    print_header("ADD EXPENSE")
    date_val = prompt_date()

    print("\nAvailable Expense Categories:")
    for idx, cat in enumerate(config.EXPENSE_CATEGORIES, 1):
        print(f"  {idx}. {cat}")
    cat_choice = input("Enter category name or number: ").strip()

    category = cat_choice
    if cat_choice.isdigit():
        num = int(cat_choice)
        if 1 <= num <= len(config.EXPENSE_CATEGORIES):
            category = config.EXPENSE_CATEGORIES[num - 1]

    description = input("Enter description: ").strip()
    amount_str = input(f"Enter amount in {config.CURRENCY_SYMBOL}: ").strip()

    try:
        tx_id = service.record_expense(date_val, category, description, amount_str)
        tx = service.get_transaction(tx_id)
        print(f"\n[SUCCESS] Expense recorded successfully! (ID: #{tx_id}, Amount: {tx['formatted_amount']})")
    except ValueError as err:
        print(f"\n[ERROR] Failed to record expense: {err}")


def handle_view_all_transactions() -> None:
    """Handle viewing all transactions."""
    print_header("ALL TRANSACTIONS")
    try:
        transactions = service.list_transactions()
        display_transactions_table(transactions)
    except Exception as err:
        print(f"\n[ERROR] Could not load transactions: {err}")


def handle_search_filter() -> None:
    """Handle searching/filtering transactions by month, type, and/or category."""
    print_header("SEARCH / FILTER TRANSACTIONS")
    print("Leave any field blank to ignore that filter.\n")

    month_input = input("Filter by Month (YYYY-MM) [Enter to skip]: ").strip()
    type_input = input("Filter by Type (income/expense) [Enter to skip]: ").strip()
    cat_input = input("Filter by Category [Enter to skip]: ").strip()

    month = month_input if month_input else None
    tx_type = type_input if type_input else None
    cat = cat_input if cat_input else None

    try:
        transactions = service.list_transactions(month=month, transaction_type=tx_type, category=cat)
        display_transactions_table(transactions)
    except ValueError as err:
        print(f"\n[ERROR] Filter error: {err}")


def handle_update_transaction() -> None:
    """Handle updating an existing transaction."""
    print_header("UPDATE TRANSACTION")
    id_str = input("Enter Transaction ID to update: ").strip()
    if not id_str.isdigit():
        print("\n[ERROR] Transaction ID must be a numeric integer.")
        return

    tx_id = int(id_str)
    tx = service.get_transaction(tx_id)
    if not tx:
        print(f"\n[ERROR] Transaction #{tx_id} not found.")
        return

    print("\nCurrent Transaction Details:")
    print(f"  Date:        {tx['transaction_date']}")
    print(f"  Type:        {tx['transaction_type']}")
    print(f"  Category:    {tx['category']}")
    print(f"  Description: {tx['description']}")
    print(f"  Amount:      {tx['formatted_amount']}")
    print("\nPress Enter to keep current value for any field.")

    new_date = input(f"New Date [{tx['transaction_date']}]: ").strip() or tx["transaction_date"]
    new_type = input(f"New Type [{tx['transaction_type']}]: ").strip() or tx["transaction_type"]
    new_cat = input(f"New Category [{tx['category']}]: ").strip() or tx["category"]
    new_desc = input(f"New Description [{tx['description']}]: ").strip() or tx["description"]
    current_rupees = tx["amount_paise"] / 100.0
    new_amt = input(f"New Amount in {config.CURRENCY_SYMBOL} [{current_rupees:.2f}]: ").strip() or str(current_rupees)

    try:
        service.edit_transaction(
            tx_id,
            date=new_date,
            transaction_type=new_type,
            category=new_cat,
            description=new_desc,
            amount=new_amt,
        )
        updated = service.get_transaction(tx_id)
        print(f"\n[SUCCESS] Transaction #{tx_id} updated successfully!")
        print(f"Updated record: {updated['transaction_date']} | {updated['transaction_type']} | {updated['category']} | {updated['formatted_amount']}")
    except ValueError as err:
        print(f"\n[ERROR] Update failed: {err}")


def handle_delete_transaction() -> None:
    """Handle deleting a transaction with confirmation."""
    print_header("DELETE TRANSACTION")
    id_str = input("Enter Transaction ID to delete: ").strip()
    if not id_str.isdigit():
        print("\n[ERROR] Transaction ID must be a numeric integer.")
        return

    tx_id = int(id_str)
    tx = service.get_transaction(tx_id)
    if not tx:
        print(f"\n[ERROR] Transaction #{tx_id} not found.")
        return

    print(f"\nTransaction #{tx_id}: {tx['transaction_date']} | {tx['transaction_type']} | {tx['category']} | {tx['formatted_amount']} | {tx['description']}")
    confirm = input("Are you sure you want to delete this transaction? (y/n): ").strip().lower()

    if confirm == "y":
        try:
            service.remove_transaction(tx_id)
            print(f"\n[SUCCESS] Transaction #{tx_id} was deleted.")
        except Exception as err:
            print(f"\n[ERROR] Failed to delete: {err}")
    else:
        print("\nDeletion cancelled.")


def handle_monthly_summary() -> None:
    """Handle viewing monthly financial summary."""
    print_header("MONTHLY SUMMARY")
    month = prompt_month()

    try:
        summary = service.get_monthly_summary(month)
        b_info = summary["budget_status"]

        print(f"\nFinancial Report for Month: {summary['month']}")
        print("-" * 45)
        print(f"  Total Income:         {summary['formatted_income']:>15}")
        print(f"  Total Expenses:       {summary['formatted_expenses']:>15}")
        print(f"  Net Available Balance:{summary['formatted_balance']:>15}")
        print(f"  Total Transactions:   {summary['transaction_count']:>15}")
        print("-" * 45)
        print(f"  Monthly Budget:       {b_info['formatted_budget']:>15}")
        print(f"  Remaining Budget:     {b_info['formatted_remaining']:>15}")
        print(f"  Budget Status:        {b_info['status']:>15}")
        print("-" * 45)
    except ValueError as err:
        print(f"\n[ERROR] {err}")


def handle_category_expenses() -> None:
    """Handle viewing category-wise expenses for a month."""
    print_header("CATEGORY-WISE EXPENSES")
    month = prompt_month()

    try:
        categories = service.get_category_summary(month)
        if not categories:
            print(f"\nNo expenses recorded for month '{month}'.")
            return

        total_expenses = sum(item["total_paise"] for item in categories)
        print(f"\nExpense Breakdown for Month: {month}")
        print("-" * 55)
        print(f"{'Category':<22} {'Total Amount':<16} {'% of Expenses'}")
        print("-" * 55)
        for item in categories:
            pct = (item["total_paise"] / total_expenses * 100) if total_expenses > 0 else 0
            print(f"{item['category']:<22} {item['formatted_total']:<16} {pct:>6.1f}%")
        print("-" * 55)
        print(f"{'TOTAL EXPENSES:':<22} {format_currency(total_expenses):<16} 100.0%")
    except ValueError as err:
        print(f"\n[ERROR] {err}")


def handle_set_budget() -> None:
    """Handle setting or updating monthly budget."""
    print_header("SET MONTHLY BUDGET")
    month = prompt_month()
    amount_str = input(f"Enter budget limit in {config.CURRENCY_SYMBOL}: ").strip()

    try:
        service.save_budget(month, amount_str)
        status_info = service.get_budget_status(month)
        print(f"\n[SUCCESS] Budget for {month} set to {status_info['formatted_budget']}.")
    except ValueError as err:
        print(f"\n[ERROR] Could not set budget: {err}")


def handle_view_budget_status() -> None:
    """Handle viewing budget status and overspending."""
    print_header("BUDGET STATUS")
    month = prompt_month()

    try:
        info = service.get_budget_status(month)
        print(f"\nBudget Status for Month: {info['month']}")
        print("-" * 45)
        print(f"  Budget Limit:     {info['formatted_budget']:>15}")
        print(f"  Total Spent:      {info['formatted_expenses']:>15}")
        print(f"  Remaining Budget: {info['formatted_remaining']:>15}")
        print(f"  Status:           {info['status']:>15}")
        print("-" * 45)

        if info["status"] == "Over budget":
            overspent = info["total_expenses_paise"] - info["budget_paise"]
            print(f"  [ALERT] You have exceeded your budget by {format_currency(overspent)}!")
        elif info["status"] == "Within budget":
            remaining = info["remaining_budget_paise"]
            print(f"  [OK] You have {format_currency(remaining)} remaining in your budget.")
    except ValueError as err:
        print(f"\n[ERROR] {err}")


def main_menu() -> None:
    """Main CLI interaction loop."""
    menu_actions = {
        "1": handle_add_income,
        "2": handle_add_expense,
        "3": handle_view_all_transactions,
        "4": handle_search_filter,
        "5": handle_update_transaction,
        "6": handle_delete_transaction,
        "7": handle_monthly_summary,
        "8": handle_category_expenses,
        "9": handle_set_budget,
        "10": handle_view_budget_status,
    }

    while True:
        print("\n" + "=" * 46)
        print("    PERSONAL EXPENSE & BUDGET TRACKER")
        print("=" * 46)
        print(" 1. Add income")
        print(" 2. Add expense")
        print(" 3. View all transactions")
        print(" 4. Search / filter transactions")
        print(" 5. Update transaction")
        print(" 6. Delete transaction")
        print(" 7. View monthly summary")
        print(" 8. View category-wise expenses")
        print(" 9. Set monthly budget")
        print(" 10. View budget status")
        print(" 11. Exit")
        print("=" * 46)

        choice = input("Enter choice (1-11): ").strip()

        if choice == "11":
            print("\nThank you for using Personal Expense & Budget Tracker. Goodbye!\n")
            sys.exit(0)

        action = menu_actions.get(choice)
        if action:
            action()
        else:
            print("\n[ERROR] Invalid choice. Please enter a number between 1 and 11.")


if __name__ == "__main__":
    main_menu()
