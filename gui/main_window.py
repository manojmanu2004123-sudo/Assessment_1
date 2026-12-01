# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

"""Personal Expense & Budget Tracker - Tkinter GUI.
Intermediate Python standard library desktop interface.
Uses ttk widgets and calls shared core service functions.
"""

from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Dict, Any, Callable

import config
from core import expense_service as service
from core.validators import format_currency


class TransactionDialog(tk.Toplevel):
    """Modal dialog for adding or editing a transaction."""

    def __init__(
        self,
        parent: tk.Widget,
        title: str,
        transaction: Optional[Dict[str, Any]] = None,
        on_save: Optional[Callable[[], None]] = None,
    ):
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.transaction = transaction
        self.on_save = on_save

        # Make dialog modal
        self.transient(parent)
        self.grab_set()

        self._build_ui()
        self._center_window()

    def _center_window(self) -> None:
        """Center modal dialog over the parent window."""
        self.update_idletasks()
        width = 420
        height = 360
        x = self.master.winfo_x() + (self.master.winfo_width() // 2) - (width // 2)
        y = self.master.winfo_y() + (self.master.winfo_height() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{max(0, x)}+{max(0, y)}")

    def _build_ui(self) -> None:
        frame = ttk.Frame(self, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        # Date
        ttk.Label(frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, sticky=tk.W, pady=6)
        self.date_var = tk.StringVar(
            value=self.transaction["transaction_date"]
            if self.transaction
            else datetime.today().strftime("%Y-%m-%d")
        )
        self.date_entry = ttk.Entry(frame, textvariable=self.date_var, width=28)
        self.date_entry.grid(row=0, column=1, sticky=tk.W, pady=6)

        # Type
        ttk.Label(frame, text="Transaction Type:").grid(row=1, column=0, sticky=tk.W, pady=6)
        initial_type = (
            self.transaction["transaction_type"] if self.transaction else "expense"
        )
        self.type_var = tk.StringVar(value=initial_type)
        self.type_combo = ttk.Combobox(
            frame,
            textvariable=self.type_var,
            values=["expense", "income"],
            state="readonly",
            width=26,
        )
        self.type_combo.grid(row=1, column=1, sticky=tk.W, pady=6)
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_changed)

        # Category
        ttk.Label(frame, text="Category:").grid(row=2, column=0, sticky=tk.W, pady=6)
        self.category_var = tk.StringVar(
            value=self.transaction["category"] if self.transaction else config.EXPENSE_CATEGORIES[0]
        )
        self.category_combo = ttk.Combobox(
            frame, textvariable=self.category_var, state="readonly", width=26
        )
        self.category_combo.grid(row=2, column=1, sticky=tk.W, pady=6)
        self._update_category_options()

        # Description
        ttk.Label(frame, text="Description:").grid(row=3, column=0, sticky=tk.W, pady=6)
        self.desc_var = tk.StringVar(
            value=self.transaction["description"] if self.transaction else ""
        )
        self.desc_entry = ttk.Entry(frame, textvariable=self.desc_var, width=28)
        self.desc_entry.grid(row=3, column=1, sticky=tk.W, pady=6)

        # Amount
        current_rupees = ""
        if self.transaction:
            current_rupees = f"{self.transaction['amount_paise'] / 100:.2f}"
        ttk.Label(frame, text=f"Amount ({config.CURRENCY_SYMBOL}):").grid(
            row=4, column=0, sticky=tk.W, pady=6
        )
        self.amount_var = tk.StringVar(value=current_rupees)
        self.amount_entry = ttk.Entry(frame, textvariable=self.amount_var, width=28)
        self.amount_entry.grid(row=4, column=1, sticky=tk.W, pady=6)

        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=18)

        ttk.Button(btn_frame, text="Save", command=self._save_transaction).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(btn_frame, text="Cancel", command=self.destroy).pack(
            side=tk.LEFT, padx=8
        )

    def _on_type_changed(self, event=None) -> None:
        """Update category dropdown when type changes."""
        self._update_category_options()
        categories = self.category_combo["values"]
        if categories:
            self.category_var.set(categories[0])

    def _update_category_options(self) -> None:
        tx_type = self.type_var.get().lower()
        if tx_type == "income":
            self.category_combo["values"] = list(config.INCOME_CATEGORIES)
        else:
            self.category_combo["values"] = list(config.EXPENSE_CATEGORIES)

    def _save_transaction(self) -> None:
        date_val = self.date_var.get().strip()
        type_val = self.type_var.get().strip()
        category_val = self.category_var.get().strip()
        desc_val = self.desc_var.get().strip()
        amount_val = self.amount_var.get().strip()

        try:
            if self.transaction:
                # Update existing transaction
                service.edit_transaction(
                    transaction_id=self.transaction["transaction_id"],
                    date=date_val,
                    transaction_type=type_val,
                    category=category_val,
                    description=desc_val,
                    amount=amount_val,
                )
                messagebox.showinfo("Success", "Transaction updated successfully!", parent=self)
            else:
                # Add new transaction
                if type_val == "income":
                    service.record_income(date_val, category_val, desc_val, amount_val)
                else:
                    service.record_expense(date_val, category_val, desc_val, amount_val)
                messagebox.showinfo("Success", "Transaction added successfully!", parent=self)

            if self.on_save:
                self.on_save()
            self.destroy()
        except ValueError as err:
            messagebox.showerror("Validation Error", str(err), parent=self)


class ExpenseTrackerApp(tk.Tk):
    """Main Application Window for Personal Expense & Budget Tracker."""

    def __init__(self):
        super().__init__()
        self.title("Personal Expense & Budget Tracker")
        self.geometry("960x650")
        self.minsize(860, 560)

        self._configure_styles()
        self._build_layout()
        self.refresh_all_views()

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        # Apply standard clean theme
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure("Header.TLabel", font=("Helvetica", 14, "bold"))
        style.configure("Subheader.TLabel", font=("Helvetica", 11, "bold"))
        style.configure("CardTitle.TLabel", font=("Helvetica", 10), foreground="#555555")
        style.configure("CardValue.TLabel", font=("Helvetica", 16, "bold"))
        style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))

    def _build_layout(self) -> None:
        # Top title banner
        banner = ttk.Frame(self, padding=(16, 12))
        banner.pack(fill=tk.X)
        ttk.Label(
            banner, text="Personal Expense & Budget Tracker", style="Header.TLabel"
        ).pack(side=tk.LEFT)
        ttk.Button(banner, text="Refresh All", command=self.refresh_all_views).pack(
            side=tk.RIGHT
        )

        # Tabbed navigation
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        # Tab Frames
        self.dashboard_tab = ttk.Frame(self.notebook, padding=12)
        self.transactions_tab = ttk.Frame(self.notebook, padding=12)
        self.reports_tab = ttk.Frame(self.notebook, padding=12)
        self.budget_tab = ttk.Frame(self.notebook, padding=12)

        self.notebook.add(self.dashboard_tab, text=" Dashboard ")
        self.notebook.add(self.transactions_tab, text=" Transactions ")
        self.notebook.add(self.reports_tab, text=" Monthly Reports ")
        self.notebook.add(self.budget_tab, text=" Budget Management ")

        self._build_dashboard_tab()
        self._build_transactions_tab()
        self._build_reports_tab()
        self._build_budget_tab()

    # --- TAB 1: DASHBOARD ---

    def _build_dashboard_tab(self) -> None:
        # Month indicator & selector for dashboard
        top_ctrl = ttk.Frame(self.dashboard_tab)
        top_ctrl.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_ctrl, text="Dashboard Period (Month):", style="Subheader.TLabel").pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self.dash_month_var = tk.StringVar(value=datetime.today().strftime("%Y-%m"))
        dash_month_entry = ttk.Entry(top_ctrl, textvariable=self.dash_month_var, width=10)
        dash_month_entry.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(top_ctrl, text="Update Dashboard", command=self._refresh_dashboard).pack(
            side=tk.LEFT
        )

        # Cards summary frame
        cards_frame = ttk.Frame(self.dashboard_tab)
        cards_frame.pack(fill=tk.X, pady=8)

        # Card: Total Income
        card_inc = ttk.LabelFrame(cards_frame, text=" Total Income ", padding=10)
        card_inc.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_dash_income = ttk.Label(
            card_inc, text="₹0.00", style="CardValue.TLabel", foreground="#2e7d32"
        )
        self.lbl_dash_income.pack(anchor=tk.CENTER)

        # Card: Total Expenses
        card_exp = ttk.LabelFrame(cards_frame, text=" Total Expenses ", padding=10)
        card_exp.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_dash_expenses = ttk.Label(
            card_exp, text="₹0.00", style="CardValue.TLabel", foreground="#c62828"
        )
        self.lbl_dash_expenses.pack(anchor=tk.CENTER)

        # Card: Net Balance
        card_bal = ttk.LabelFrame(cards_frame, text=" Available Balance ", padding=10)
        card_bal.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_dash_balance = ttk.Label(
            card_bal, text="₹0.00", style="CardValue.TLabel", foreground="#1565c0"
        )
        self.lbl_dash_balance.pack(anchor=tk.CENTER)

        # Card: Budget Status
        card_bud = ttk.LabelFrame(cards_frame, text=" Budget Status ", padding=10)
        card_bud.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        self.lbl_dash_budget = ttk.Label(
            card_bud, text="Budget not set", style="CardValue.TLabel", foreground="#616161"
        )
        self.lbl_dash_budget.pack(anchor=tk.CENTER)

        # Recent transactions section
        ttk.Label(
            self.dashboard_tab, text="Recent Transactions", style="Subheader.TLabel"
        ).pack(anchor=tk.W, pady=(16, 6))

        recent_cols = ("date", "type", "category", "description", "amount")
        self.recent_tree = ttk.Treeview(
            self.dashboard_tab, columns=recent_cols, show="headings", height=8
        )
        self.recent_tree.heading("date", text="Date")
        self.recent_tree.heading("type", text="Type")
        self.recent_tree.heading("category", text="Category")
        self.recent_tree.heading("description", text="Description")
        self.recent_tree.heading("amount", text="Amount")

        self.recent_tree.column("date", width=100, anchor=tk.CENTER)
        self.recent_tree.column("type", width=90, anchor=tk.CENTER)
        self.recent_tree.column("category", width=130)
        self.recent_tree.column("description", width=250)
        self.recent_tree.column("amount", width=110, anchor=tk.E)

        self.recent_tree.pack(fill=tk.BOTH, expand=True)

    def _refresh_dashboard(self) -> None:
        month = self.dash_month_var.get().strip()
        try:
            summary = service.get_monthly_summary(month)
            b_info = summary["budget_status"]

            self.lbl_dash_income.config(text=summary["formatted_income"])
            self.lbl_dash_expenses.config(text=summary["formatted_expenses"])
            self.lbl_dash_balance.config(text=summary["formatted_balance"])

            # Set balance color depending on positive or negative
            if summary["balance_paise"] < 0:
                self.lbl_dash_balance.config(foreground="#c62828")
            else:
                self.lbl_dash_balance.config(foreground="#1565c0")

            # Budget status display
            if b_info["status"] == "Over budget":
                self.lbl_dash_budget.config(
                    text="Over budget!", foreground="#c62828"
                )
            elif b_info["status"] == "Within budget":
                self.lbl_dash_budget.config(
                    text="Within budget", foreground="#2e7d32"
                )
            else:
                self.lbl_dash_budget.config(
                    text="Budget not set", foreground="#616161"
                )

            # Populate recent transactions
            self.recent_tree.delete(*self.recent_tree.get_children())
            recent_txs = service.list_transactions(month=month)
            for tx in recent_txs[:10]:
                self.recent_tree.insert(
                    "",
                    tk.END,
                    values=(
                        tx["transaction_date"],
                        tx["transaction_type"].capitalize(),
                        tx["category"],
                        tx["description"],
                        tx["formatted_amount"],
                    ),
                )
        except ValueError as err:
            messagebox.showerror("Dashboard Error", str(err))

    # --- TAB 2: TRANSACTIONS ---

    def _build_transactions_tab(self) -> None:
        # Filter controls
        filter_box = ttk.LabelFrame(self.transactions_tab, text=" Search & Filters ", padding=8)
        filter_box.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_box, text="Month (YYYY-MM):").pack(side=tk.LEFT, padx=(4, 2))
        self.tx_filter_month = tk.StringVar()
        ttk.Entry(filter_box, textvariable=self.tx_filter_month, width=9).pack(
            side=tk.LEFT, padx=(0, 8)
        )

        ttk.Label(filter_box, text="Type:").pack(side=tk.LEFT, padx=(4, 2))
        self.tx_filter_type = tk.StringVar(value="All")
        type_opts = ["All", "income", "expense"]
        ttk.Combobox(
            filter_box,
            textvariable=self.tx_filter_type,
            values=type_opts,
            state="readonly",
            width=8,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Label(filter_box, text="Category:").pack(side=tk.LEFT, padx=(4, 2))
        self.tx_filter_cat = tk.StringVar(value="All")
        all_categories = ["All"] + sorted(
            list(set(config.EXPENSE_CATEGORIES + config.INCOME_CATEGORIES))
        )
        ttk.Combobox(
            filter_box,
            textvariable=self.tx_filter_cat,
            values=all_categories,
            state="readonly",
            width=14,
        ).pack(side=tk.LEFT, padx=(0, 8))

        ttk.Button(filter_box, text="Apply Filter", command=self._refresh_transactions).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(filter_box, text="Reset", command=self._reset_filters).pack(
            side=tk.LEFT, padx=4
        )

        # Transactions table with scrollbar
        table_frame = ttk.Frame(self.transactions_tab)
        table_frame.pack(fill=tk.BOTH, expand=True)

        cols = ("id", "date", "type", "category", "amount", "description")
        self.tx_tree = ttk.Treeview(table_frame, columns=cols, show="headings", selectmode="browse")

        self.tx_tree.heading("id", text="ID")
        self.tx_tree.heading("date", text="Date")
        self.tx_tree.heading("type", text="Type")
        self.tx_tree.heading("category", text="Category")
        self.tx_tree.heading("amount", text="Amount")
        self.tx_tree.heading("description", text="Description")

        self.tx_tree.column("id", width=55, anchor=tk.CENTER)
        self.tx_tree.column("date", width=100, anchor=tk.CENTER)
        self.tx_tree.column("type", width=90, anchor=tk.CENTER)
        self.tx_tree.column("category", width=130)
        self.tx_tree.column("amount", width=110, anchor=tk.E)
        self.tx_tree.column("description", width=340)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tx_tree.yview)
        self.tx_tree.configure(yscroll=scrollbar.set)

        self.tx_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Buttons bar for transactions
        action_bar = ttk.Frame(self.transactions_tab, padding=(0, 10))
        action_bar.pack(fill=tk.X)

        ttk.Button(action_bar, text="+ Add Transaction", command=self._open_add_dialog).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(action_bar, text="Edit Selected", command=self._open_edit_dialog).pack(
            side=tk.LEFT, padx=4
        )
        ttk.Button(
            action_bar, text="Delete Selected", command=self._delete_selected_transaction
        ).pack(side=tk.LEFT, padx=4)
        ttk.Button(action_bar, text="Refresh", command=self._refresh_transactions).pack(
            side=tk.RIGHT, padx=4
        )

        self.lbl_tx_count = ttk.Label(action_bar, text="Records: 0")
        self.lbl_tx_count.pack(side=tk.RIGHT, padx=12)

    def _reset_filters(self) -> None:
        self.tx_filter_month.set("")
        self.tx_filter_type.set("All")
        self.tx_filter_cat.set("All")
        self._refresh_transactions()

    def _refresh_transactions(self) -> None:
        month_val = self.tx_filter_month.get().strip() or None
        type_val = self.tx_filter_type.get().strip()
        type_arg = None if type_val == "All" else type_val
        cat_val = self.tx_filter_cat.get().strip()
        cat_arg = None if cat_val == "All" else cat_val

        try:
            records = service.list_transactions(
                month=month_val, transaction_type=type_arg, category=cat_arg
            )
            self.tx_tree.delete(*self.tx_tree.get_children())
            for tx in records:
                self.tx_tree.insert(
                    "",
                    tk.END,
                    values=(
                        tx["transaction_id"],
                        tx["transaction_date"],
                        tx["transaction_type"].capitalize(),
                        tx["category"],
                        tx["formatted_amount"],
                        tx["description"],
                    ),
                )
            self.lbl_tx_count.config(text=f"Records: {len(records)}")
        except ValueError as err:
            messagebox.showerror("Filter Error", str(err))

    def _open_add_dialog(self) -> None:
        TransactionDialog(self, title="Add Transaction", on_save=self.refresh_all_views)

    def _open_edit_dialog(self) -> None:
        selected = self.tx_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a transaction to edit.")
            return

        item = self.tx_tree.item(selected[0])
        tx_id = int(item["values"][0])
        tx_data = service.get_transaction(tx_id)
        if not tx_data:
            messagebox.showerror("Error", f"Transaction #{tx_id} not found.")
            return

        TransactionDialog(
            self,
            title=f"Edit Transaction #{tx_id}",
            transaction=tx_data,
            on_save=self.refresh_all_views,
        )

    def _delete_selected_transaction(self) -> None:
        selected = self.tx_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select a transaction to delete.")
            return

        item = self.tx_tree.item(selected[0])
        tx_id = int(item["values"][0])
        tx_desc = item["values"][5]
        tx_amount = item["values"][4]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete transaction #{tx_id}?\n\nAmount: {tx_amount}\nDescription: {tx_desc}",
        )
        if confirm:
            try:
                service.remove_transaction(tx_id)
                messagebox.showinfo("Deleted", f"Transaction #{tx_id} deleted successfully.")
                self.refresh_all_views()
            except Exception as err:
                messagebox.showerror("Delete Error", str(err))

    # --- TAB 3: MONTHLY REPORTS ---

    def _build_reports_tab(self) -> None:
        top_ctrl = ttk.Frame(self.reports_tab)
        top_ctrl.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_ctrl, text="Select Month (YYYY-MM):", style="Subheader.TLabel").pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self.report_month_var = tk.StringVar(value=datetime.today().strftime("%Y-%m"))
        ttk.Entry(top_ctrl, textvariable=self.report_month_var, width=10).pack(
            side=tk.LEFT, padx=(0, 8)
        )
        ttk.Button(top_ctrl, text="Generate Report", command=self._refresh_reports).pack(
            side=tk.LEFT
        )

        # Financial Summary Card Frame
        summary_card = ttk.LabelFrame(self.reports_tab, text=" Financial Summary ", padding=12)
        summary_card.pack(fill=tk.X, pady=(0, 12))

        grid = ttk.Frame(summary_card)
        grid.pack(fill=tk.X)

        ttk.Label(grid, text="Total Income:", font=("Helvetica", 10, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_rep_income = ttk.Label(grid, text="₹0.00", foreground="#2e7d32", font=("Helvetica", 11, "bold"))
        self.lbl_rep_income.grid(row=0, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(grid, text="Total Expenses:", font=("Helvetica", 10, "bold")).grid(
            row=0, column=2, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_rep_expenses = ttk.Label(grid, text="₹0.00", foreground="#c62828", font=("Helvetica", 11, "bold"))
        self.lbl_rep_expenses.grid(row=0, column=3, sticky=tk.W, pady=4, padx=8)

        ttk.Label(grid, text="Net Balance:", font=("Helvetica", 10, "bold")).grid(
            row=1, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_rep_balance = ttk.Label(grid, text="₹0.00", font=("Helvetica", 11, "bold"))
        self.lbl_rep_balance.grid(row=1, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(grid, text="Transactions Count:", font=("Helvetica", 10, "bold")).grid(
            row=1, column=2, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_rep_txcount = ttk.Label(grid, text="0", font=("Helvetica", 11))
        self.lbl_rep_txcount.grid(row=1, column=3, sticky=tk.W, pady=4, padx=8)

        # Category Breakdown Table
        ttk.Label(
            self.reports_tab, text="Category-wise Expense Breakdown", style="Subheader.TLabel"
        ).pack(anchor=tk.W, pady=(8, 4))

        cat_frame = ttk.Frame(self.reports_tab)
        cat_frame.pack(fill=tk.BOTH, expand=True)

        cat_cols = ("category", "total", "percentage")
        self.cat_tree = ttk.Treeview(cat_frame, columns=cat_cols, show="headings", height=8)
        self.cat_tree.heading("category", text="Category")
        self.cat_tree.heading("total", text="Total Expense")
        self.cat_tree.heading("percentage", text="% of Total")

        self.cat_tree.column("category", width=220)
        self.cat_tree.column("total", width=150, anchor=tk.E)
        self.cat_tree.column("percentage", width=120, anchor=tk.CENTER)

        cat_scroll = ttk.Scrollbar(cat_frame, orient=tk.VERTICAL, command=self.cat_tree.yview)
        self.cat_tree.configure(yscroll=cat_scroll.set)

        self.cat_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        cat_scroll.pack(side=tk.RIGHT, fill=tk.Y)

    def _refresh_reports(self) -> None:
        month = self.report_month_var.get().strip()
        try:
            summary = service.get_monthly_summary(month)
            self.lbl_rep_income.config(text=summary["formatted_income"])
            self.lbl_rep_expenses.config(text=summary["formatted_expenses"])
            self.lbl_rep_balance.config(text=summary["formatted_balance"])
            if summary["balance_paise"] < 0:
                self.lbl_rep_balance.config(foreground="#c62828")
            else:
                self.lbl_rep_balance.config(foreground="#1565c0")
            self.lbl_rep_txcount.config(text=str(summary["transaction_count"]))

            # Populate category breakdown
            categories = service.get_category_summary(month)
            self.cat_tree.delete(*self.cat_tree.get_children())
            total_exp = summary["total_expenses_paise"]

            for item in categories:
                pct = (
                    f"{(item['total_paise'] / total_exp * 100):.1f}%"
                    if total_exp > 0
                    else "0.0%"
                )
                self.cat_tree.insert(
                    "",
                    tk.END,
                    values=(item["category"], item["formatted_total"], pct),
                )
        except ValueError as err:
            messagebox.showerror("Report Error", str(err))

    # --- TAB 4: BUDGET MANAGEMENT ---

    def _build_budget_tab(self) -> None:
        # Form to set budget
        form_box = ttk.LabelFrame(self.budget_tab, text=" Set Monthly Budget ", padding=12)
        form_box.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(form_box, text="Month (YYYY-MM):").grid(row=0, column=0, sticky=tk.W, padx=6, pady=6)
        self.budget_month_var = tk.StringVar(value=datetime.today().strftime("%Y-%m"))
        ttk.Entry(form_box, textvariable=self.budget_month_var, width=12).grid(
            row=0, column=1, sticky=tk.W, padx=6, pady=6
        )

        ttk.Label(form_box, text=f"Budget Limit ({config.CURRENCY_SYMBOL}):").grid(
            row=0, column=2, sticky=tk.W, padx=6, pady=6
        )
        self.budget_limit_var = tk.StringVar()
        ttk.Entry(form_box, textvariable=self.budget_limit_var, width=14).grid(
            row=0, column=3, sticky=tk.W, padx=6, pady=6
        )

        ttk.Button(form_box, text="Save Budget", command=self._save_budget_action).grid(
            row=0, column=4, padx=12, pady=6
        )

        # Budget Status Card
        self.status_box = ttk.LabelFrame(self.budget_tab, text=" Budget Status ", padding=16)
        self.status_box.pack(fill=tk.BOTH, expand=True)

        s_grid = ttk.Frame(self.status_box)
        s_grid.pack(anchor=tk.W, pady=6)

        ttk.Label(s_grid, text="Month:", font=("Helvetica", 11, "bold")).grid(
            row=0, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_b_month = ttk.Label(s_grid, text="-", font=("Helvetica", 11))
        self.lbl_b_month.grid(row=0, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(s_grid, text="Budget Limit:", font=("Helvetica", 11, "bold")).grid(
            row=1, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_b_limit = ttk.Label(s_grid, text="-", font=("Helvetica", 11))
        self.lbl_b_limit.grid(row=1, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(s_grid, text="Total Spent:", font=("Helvetica", 11, "bold")).grid(
            row=2, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_b_spent = ttk.Label(s_grid, text="-", font=("Helvetica", 11))
        self.lbl_b_spent.grid(row=2, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(s_grid, text="Remaining Budget:", font=("Helvetica", 11, "bold")).grid(
            row=3, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_b_remaining = ttk.Label(s_grid, text="-", font=("Helvetica", 11))
        self.lbl_b_remaining.grid(row=3, column=1, sticky=tk.W, pady=4, padx=8)

        ttk.Label(s_grid, text="Status:", font=("Helvetica", 11, "bold")).grid(
            row=4, column=0, sticky=tk.W, pady=4, padx=8
        )
        self.lbl_b_status = ttk.Label(
            s_grid, text="-", font=("Helvetica", 12, "bold")
        )
        self.lbl_b_status.grid(row=4, column=1, sticky=tk.W, pady=4, padx=8)

        self.lbl_b_alert = ttk.Label(
            self.status_box, text="", font=("Helvetica", 11, "italic")
        )
        self.lbl_b_alert.pack(anchor=tk.W, padx=8, pady=12)

    def _save_budget_action(self) -> None:
        month = self.budget_month_var.get().strip()
        limit_val = self.budget_limit_var.get().strip()

        try:
            service.save_budget(month, limit_val)
            messagebox.showinfo("Success", f"Budget for {month} saved successfully!")
            self.budget_limit_var.set("")
            self.refresh_all_views()
        except ValueError as err:
            messagebox.showerror("Budget Error", str(err))

    def _refresh_budget_status(self) -> None:
        month = self.budget_month_var.get().strip()
        try:
            info = service.get_budget_status(month)
            self.lbl_b_month.config(text=info["month"])
            self.lbl_b_limit.config(text=info["formatted_budget"])
            self.lbl_b_spent.config(text=info["formatted_expenses"])
            self.lbl_b_remaining.config(text=info["formatted_remaining"])
            self.lbl_b_status.config(text=info["status"])

            if info["status"] == "Over budget":
                self.lbl_b_status.config(foreground="#c62828")
                over = info["total_expenses_paise"] - info["budget_paise"]
                self.lbl_b_alert.config(
                    text=f"ALERT: You have exceeded your budget by {format_currency(over)}!",
                    foreground="#c62828",
                )
            elif info["status"] == "Within budget":
                self.lbl_b_status.config(foreground="#2e7d32")
                rem = info["remaining_budget_paise"]
                self.lbl_b_alert.config(
                    text=f"GOOD: You have {format_currency(rem)} remaining in this month's budget.",
                    foreground="#2e7d32",
                )
            else:
                self.lbl_b_status.config(foreground="#616161")
                self.lbl_b_alert.config(
                    text="INFO: No budget has been set for this month yet.",
                    foreground="#616161",
                )
        except ValueError as err:
            messagebox.showerror("Budget Error", str(err))

    def refresh_all_views(self) -> None:
        """Refresh all tabs to synchronize with database changes."""
        self._refresh_dashboard()
        self._refresh_transactions()
        self._refresh_reports()
        self._refresh_budget_status()
