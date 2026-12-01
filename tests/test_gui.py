# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Unit tests for Tkinter GUI and CLI/GUI feature parity.
Verifies GUI components integrate directly with core services.
"""

import os
import tempfile
import unittest
import tkinter as tk

import config
from core import expense_service as service
from gui.main_window import ExpenseTrackerApp, TransactionDialog


class TestGUIIntegration(unittest.TestCase):
    """Test GUI window lifecycle, data rendering, and parity with service layer."""

    def setUp(self):
        self.temp_db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        os.close(self.temp_db_fd)
        # Point config to temp db for GUI tests
        self.orig_db = config.DB_NAME
        config.DB_NAME = self.temp_db_path

        # Seed known test data
        service.record_income("2026-11-01", "Salary", "Main job", 10000, db_path=self.temp_db_path)
        service.record_expense("2026-11-02", "Food", "Groceries", 2500, db_path=self.temp_db_path)
        service.record_expense("2026-11-03", "Transport", "Fuel", 1500, db_path=self.temp_db_path)
        service.save_budget("2026-11", 5000, db_path=self.temp_db_path)

    def tearDown(self):
        config.DB_NAME = self.orig_db
        if os.path.exists(self.temp_db_path):
            try:
                os.remove(self.temp_db_path)
            except OSError:
                pass

    def test_gui_dashboard_renders_correct_data(self):
        """Verify GUI dashboard loads and formats the same data as CLI."""
        app = ExpenseTrackerApp()
        app.dash_month_var.set("2026-11")
        app._refresh_dashboard()

        # Income: ₹10000.00
        self.assertEqual(app.lbl_dash_income.cget("text"), "₹10000.00")
        # Expenses: ₹4000.00
        self.assertEqual(app.lbl_dash_expenses.cget("text"), "₹4000.00")
        # Available Balance: ₹6000.00
        self.assertEqual(app.lbl_dash_balance.cget("text"), "₹6000.00")
        # Budget Status: Within budget
        self.assertEqual(app.lbl_dash_budget.cget("text"), "Within budget")

        app.destroy()

    def test_gui_transactions_table_and_filtering(self):
        """Verify transactions table populates and filters accurately."""
        app = ExpenseTrackerApp()
        app.tx_filter_month.set("2026-11")
        app.tx_filter_type.set("expense")
        app.tx_filter_cat.set("Food")
        app._refresh_transactions()

        # Should only have 1 matching record (Food expense)
        children = app.tx_tree.get_children()
        self.assertEqual(len(children), 1)

        row_vals = app.tx_tree.item(children[0])["values"]
        self.assertEqual(row_vals[1], "2026-11-02")
        self.assertEqual(row_vals[2], "Expense")
        self.assertEqual(row_vals[3], "Food")
        self.assertEqual(row_vals[4], "₹2500.00")

        app.destroy()

    def test_gui_reports_tab(self):
        """Verify monthly reports tab calculates summaries and categories."""
        app = ExpenseTrackerApp()
        app.report_month_var.set("2026-11")
        app._refresh_reports()

        self.assertEqual(app.lbl_rep_income.cget("text"), "₹10000.00")
        self.assertEqual(app.lbl_rep_expenses.cget("text"), "₹4000.00")
        self.assertEqual(app.lbl_rep_balance.cget("text"), "₹6000.00")
        self.assertEqual(app.lbl_rep_txcount.cget("text"), "3")

        # Check category breakdown tree
        cat_children = app.cat_tree.get_children()
        self.assertEqual(len(cat_children), 2)  # Food and Transport

        app.destroy()

    def test_gui_budget_tab(self):
        """Verify budget status card displays remaining and status."""
        app = ExpenseTrackerApp()
        app.budget_month_var.set("2026-11")
        app._refresh_budget_status()

        self.assertEqual(app.lbl_b_month.cget("text"), "2026-11")
        self.assertEqual(app.lbl_b_limit.cget("text"), "₹5000.00")
        self.assertEqual(app.lbl_b_spent.cget("text"), "₹4000.00")
        self.assertEqual(app.lbl_b_remaining.cget("text"), "₹1000.00")
        self.assertEqual(app.lbl_b_status.cget("text"), "Within budget")

        app.destroy()


if __name__ == "__main__":
    unittest.main()
