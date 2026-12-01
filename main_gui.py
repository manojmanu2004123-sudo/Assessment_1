# GenAI Acknowledgement:
# I acknowledge the use of OpenAI ChatGPT
# (https://chatgpt.com/) to review my code
# and provide feedback on potential improvements.
# The application code was written by me.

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
