# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Comprehensive Unit Test Suite for Personal Expense & Budget Tracker.
Uses Python's standard unittest library.
Tests all functional requirements, financial calculations, and boundary conditions.
"""

import os
import tempfile
import unittest

from core import expense_service as service
from core.validators import (
    validate_amount,
    validate_date,
    validate_month,
    validate_type,
    validate_category,
    format_currency,
    paise_to_rupees,
)


class TestExpenseTracker(unittest.TestCase):
    """Test suite testing all requirements EX-01 through EX-19."""

    def setUp(self):
        """Create a fresh temporary SQLite database for each test."""
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.temp_db_fd)

    def tearDown(self):
        """Clean up temporary database file."""
        if os.path.exists(self.temp_db_path):
            try:
                os.remove(self.temp_db_path)
            except OSError:
                pass

    # 1. Adding Income
    def test_01_add_valid_income(self):
        tx_id = service.record_income(
            date="2026-11-01",
            category="Salary",
            description="November Salary",
            amount="10000.00",
            db_path=self.temp_db_path,
        )
        self.assertGreater(tx_id, 0)
        tx = service.get_transaction(tx_id, db_path=self.temp_db_path)
        self.assertIsNotNone(tx)
        self.assertEqual(tx["transaction_type"], "income")
        self.assertEqual(tx["category"], "Salary")
        self.assertEqual(tx["amount_paise"], 1000000)  # ₹10,000 = 1,000,000 paise
        self.assertEqual(tx["formatted_amount"], "₹10000.00")

    # 2. Adding Expenses
    def test_02_add_valid_expense(self):
        tx_id = service.record_expense(
            date="2026-11-02",
            category="Food",
            description="Weekly groceries",
            amount=2500,
            db_path=self.temp_db_path,
        )
        self.assertGreater(tx_id, 0)
        tx = service.get_transaction(tx_id, db_path=self.temp_db_path)
        self.assertIsNotNone(tx)
        self.assertEqual(tx["transaction_type"], "expense")
        self.assertEqual(tx["category"], "Food")
        self.assertEqual(tx["amount_paise"], 250000)  # ₹2,500 = 250,000 paise
        self.assertEqual(tx["formatted_amount"], "₹2500.00")

    # 3. Invalid Amounts (Zero & Negative)
    def test_03_invalid_amount_zero_or_negative(self):
        with self.assertRaises(ValueError):
            validate_amount(0)
        with self.assertRaises(ValueError):
            validate_amount("-50")
        with self.assertRaises(ValueError):
            service.record_income("2026-11-01", "Salary", "Bonus", 0, db_path=self.temp_db_path)
        with self.assertRaises(ValueError):
            service.record_expense("2026-11-01", "Food", "Dinner", -100, db_path=self.temp_db_path)

    # 4. Invalid Amounts (Non-numeric & Empty)
    def test_04_invalid_amount_non_numeric(self):
        with self.assertRaises(ValueError):
            validate_amount("abc")
        with self.assertRaises(ValueError):
            validate_amount("")
        with self.assertRaises(ValueError):
            validate_amount(None)

    # 5. Invalid Dates
    def test_05_invalid_date(self):
        # Malformed format
        with self.assertRaises(ValueError):
            validate_date("01-11-2026")
        with self.assertRaises(ValueError):
            validate_date("2026/11/01")
        # Non-existent calendar date (February 30)
        with self.assertRaises(ValueError):
            validate_date("2026-02-30")
        # Non-existent month 13
        with self.assertRaises(ValueError):
            validate_date("2026-13-01")

    # 6. Invalid Categories
    def test_06_invalid_category(self):
        # Valid expense category used for income should fail
        with self.assertRaises(ValueError):
            validate_category("Food", "income")
        # Valid income category used for expense should fail
        with self.assertRaises(ValueError):
            validate_category("Salary", "expense")
        # Completely unknown category
        with self.assertRaises(ValueError):
            validate_category("Cryptocurrency", "expense")

    # 7. Viewing Transactions (Newest first)
    def test_07_view_transactions_order(self):
        service.record_income("2026-11-01", "Salary", "Salary", 10000, db_path=self.temp_db_path)
        service.record_expense("2026-11-05", "Food", "Groceries", 1500, db_path=self.temp_db_path)
        service.record_expense("2026-11-03", "Transport", "Metro", 500, db_path=self.temp_db_path)

        txs = service.list_transactions(db_path=self.temp_db_path)
        self.assertEqual(len(txs), 3)
        # Should be ordered newest date first (2026-11-05, then 2026-11-03, then 2026-11-01)
        self.assertEqual(txs[0]["transaction_date"], "2026-11-05")
        self.assertEqual(txs[1]["transaction_date"], "2026-11-03")
        self.assertEqual(txs[2]["transaction_date"], "2026-11-01")

    # 8. Filtering by Month
    def test_08_filter_by_month(self):
        service.record_income("2026-10-15", "Salary", "October Salary", 10000, db_path=self.temp_db_path)
        service.record_income("2026-11-01", "Salary", "November Salary", 10000, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Food", "Groceries", 2000, db_path=self.temp_db_path)

        nov_txs = service.list_transactions(month="2026-11", db_path=self.temp_db_path)
        self.assertEqual(len(nov_txs), 2)
        for tx in nov_txs:
            self.assertTrue(tx["transaction_date"].startswith("2026-11"))

        oct_txs = service.list_transactions(month="2026-10", db_path=self.temp_db_path)
        self.assertEqual(len(oct_txs), 1)
        self.assertEqual(oct_txs[0]["description"], "October Salary")

    # 9. Filtering by Category & Type
    def test_09_filter_by_category_and_type(self):
        service.record_expense("2026-11-01", "Food", "Groceries", 2000, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Transport", "Bus pass", 800, db_path=self.temp_db_path)
        service.record_expense("2026-11-03", "Food", "Lunch", 350, db_path=self.temp_db_path)
        service.record_income("2026-11-04", "Freelance", "Web design", 5000, db_path=self.temp_db_path)

        food_txs = service.list_transactions(category="Food", db_path=self.temp_db_path)
        self.assertEqual(len(food_txs), 2)

        income_txs = service.list_transactions(transaction_type="income", db_path=self.temp_db_path)
        self.assertEqual(len(income_txs), 1)
        self.assertEqual(income_txs[0]["category"], "Freelance")

    # 10. Updating Transactions
    def test_10_update_transaction(self):
        tx_id = service.record_expense("2026-11-01", "Food", "Snack", 100, db_path=self.temp_db_path)

        # Update category, description, and amount
        updated = service.edit_transaction(
            transaction_id=tx_id,
            date="2026-11-01",
            transaction_type="expense",
            category="Shopping",
            description="Book purchase",
            amount=650,
            db_path=self.temp_db_path,
        )
        self.assertTrue(updated)

        tx = service.get_transaction(tx_id, db_path=self.temp_db_path)
        self.assertEqual(tx["category"], "Shopping")
        self.assertEqual(tx["description"], "Book purchase")
        self.assertEqual(tx["amount_paise"], 65000)
        self.assertEqual(tx["formatted_amount"], "₹650.00")

    # 11. Deleting Transactions
    def test_11_delete_transaction(self):
        tx_id = service.record_income("2026-11-01", "Gift", "Birthday gift", 1000, db_path=self.temp_db_path)
        self.assertIsNotNone(service.get_transaction(tx_id, db_path=self.temp_db_path))

        deleted = service.remove_transaction(tx_id, db_path=self.temp_db_path)
        self.assertTrue(deleted)
        self.assertIsNone(service.get_transaction(tx_id, db_path=self.temp_db_path))

    # 12. Known Financial Calculations: Income ₹10,000, Expenses ₹2,500 + ₹1,500
    def test_12_known_financial_calculations(self):
        # Known transaction amounts:
        # Income: ₹10,000
        # Expense: ₹2,500
        # Expense: ₹1,500
        # Expected total expenses: ₹4,000
        # Expected balance: ₹6,000
        service.record_income("2026-11-01", "Salary", "Main job", 10000, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Food", "Groceries", 2500, db_path=self.temp_db_path)
        service.record_expense("2026-11-03", "Transport", "Fuel", 1500, db_path=self.temp_db_path)

        summary = service.get_monthly_summary("2026-11", db_path=self.temp_db_path)
        self.assertEqual(summary["total_income_paise"], 1000000)  # ₹10,000
        self.assertEqual(summary["total_expenses_paise"], 400000)  # ₹4,000
        self.assertEqual(summary["balance_paise"], 600000)         # ₹6,000

        self.assertEqual(summary["formatted_income"], "₹10000.00")
        self.assertEqual(summary["formatted_expenses"], "₹4000.00")
        self.assertEqual(summary["formatted_balance"], "₹6000.00")

    # 13. Category-wise Expense Summaries
    def test_13_category_wise_expense_summary(self):
        service.record_expense("2026-11-01", "Food", "Groceries", 2500, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Transport", "Taxi", 1500, db_path=self.temp_db_path)
        service.record_expense("2026-11-03", "Food", "Restaurant", 500, db_path=self.temp_db_path)

        cat_summary = service.get_category_summary("2026-11", db_path=self.temp_db_path)
        # Expected: Food = 3000 (300,000 paise), Transport = 1500 (150,000 paise)
        self.assertEqual(len(cat_summary), 2)
        cat_dict = {item["category"]: item["total_paise"] for item in cat_summary}
        self.assertEqual(cat_dict["Food"], 300000)
        self.assertEqual(cat_dict["Transport"], 150000)

    # 14. Budget Not Set
    def test_14_budget_not_set(self):
        service.record_expense("2026-11-01", "Food", "Lunch", 500, db_path=self.temp_db_path)
        status = service.get_budget_status("2026-11", db_path=self.temp_db_path)

        self.assertFalse(status["has_budget"])
        self.assertEqual(status["status"], "Budget not set")
        self.assertIsNone(status["remaining_budget_paise"])
        self.assertEqual(status["formatted_budget"], "Budget not set")

    # 15. Within Budget Status
    def test_15_within_budget_status(self):
        # Budget = ₹5,000, Expenses = ₹4,000 -> Remaining = ₹1,000
        service.save_budget("2026-11", 5000, db_path=self.temp_db_path)
        service.record_expense("2026-11-01", "Food", "Groceries", 2500, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Transport", "Train", 1500, db_path=self.temp_db_path)

        status = service.get_budget_status("2026-11", db_path=self.temp_db_path)
        self.assertTrue(status["has_budget"])
        self.assertEqual(status["status"], "Within budget")
        self.assertEqual(status["remaining_budget_paise"], 100000)  # ₹1,000
        self.assertEqual(status["formatted_remaining"], "₹1000.00")

    # 16. Over Budget Status & Overspending
    def test_16_over_budget_status(self):
        # Budget = ₹3,500, Expenses = ₹4,000 -> Remaining = -₹500 (Over budget)
        service.save_budget("2026-11", 3500, db_path=self.temp_db_path)
        service.record_expense("2026-11-01", "Food", "Groceries", 2500, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Transport", "Train", 1500, db_path=self.temp_db_path)

        status = service.get_budget_status("2026-11", db_path=self.temp_db_path)
        self.assertTrue(status["has_budget"])
        self.assertEqual(status["status"], "Over budget")
        self.assertEqual(status["remaining_budget_paise"], -50000)  # -₹500
        self.assertEqual(status["formatted_remaining"], "-₹500.00")

    # 17. Negative Balance Handling
    def test_17_negative_balance(self):
        # Income = ₹1,000, Expenses = ₹2,500 -> Balance = -₹1,500
        service.record_income("2026-11-01", "Allowance", "Allowance", 1000, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Food", "Restaurant", 2500, db_path=self.temp_db_path)

        summary = service.get_monthly_summary("2026-11", db_path=self.temp_db_path)
        self.assertEqual(summary["balance_paise"], -150000)
        self.assertEqual(summary["formatted_balance"], "-₹1500.00")

    # 18. Recalculation on Update & Delete
    def test_18_recalculation_on_update_and_delete(self):
        tx_id1 = service.record_expense("2026-11-01", "Food", "Groceries", 2000, db_path=self.temp_db_path)
        tx_id2 = service.record_expense("2026-11-02", "Bills", "Electricity", 1500, db_path=self.temp_db_path)

        summary1 = service.get_monthly_summary("2026-11", db_path=self.temp_db_path)
        self.assertEqual(summary1["total_expenses_paise"], 350000)

        # Update tx_id2 from 1500 to 2500
        service.edit_transaction(
            tx_id2, "2026-11-02", "expense", "Bills", "Electricity", 2500, db_path=self.temp_db_path
        )
        summary2 = service.get_monthly_summary("2026-11", db_path=self.temp_db_path)
        self.assertEqual(summary2["total_expenses_paise"], 450000)

        # Delete tx_id1 (2000)
        service.remove_transaction(tx_id1, db_path=self.temp_db_path)
        summary3 = service.get_monthly_summary("2026-11", db_path=self.temp_db_path)
        self.assertEqual(summary3["total_expenses_paise"], 250000)

    # 19. Database Persistence across connections
    def test_19_database_persistence(self):
        # Insert record with one operation
        tx_id = service.record_income("2026-11-01", "Salary", "Persistence test", 5000, db_path=self.temp_db_path)

        # In a completely separate query and connection, fetch it
        tx = service.get_transaction(tx_id, db_path=self.temp_db_path)
        self.assertIsNotNone(tx)
        self.assertEqual(tx["description"], "Persistence test")
        self.assertEqual(tx["amount_paise"], 500000)


if __name__ == "__main__":
    unittest.main()
