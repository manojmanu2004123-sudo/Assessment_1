"""Personal Expense & Budget Tracker - GUI Entry Point.
Starts the Tkinter application.
"""

import sys
from gui.main_window import ExpenseTrackerApp


def main() -> None:
    """Launch the Tkinter GUI interface."""
    app = ExpenseTrackerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
