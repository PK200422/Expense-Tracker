import argparse
import csv
import datetime as dt
import sys
from collections import deque
from typing import Callable, Optional, List, Dict
import tempfile
import os
import unittest


class ExpenseTracker:
    """
    A simple in-memory expense tracker.

    Expense schema:
      {
        "id": int,
        "description": str,
        "amount": float,
        "category": str,
        "date": datetime.date
      }

    Notes
    -----
    - Budgets are tracked per *month number* (1-12) for the current year summaries.
    - Designed to be non-interactive friendly; core methods return data so they are testable.
    """

    def __init__(self):
        self.expenses: List[Dict] = []
        self.budget: Dict[int, float] = {}
        self.expense_id: int = 1

    # ---------- CRUD ----------
    def add_expense(
        self,
        description: str,
        amount: float,
        category: str = "General",
        date: Optional[dt.date] = None,
    ) -> Dict:
        if description is None or str(description).strip() == "":
            raise ValueError("description is required")
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            raise ValueError("amount must be a number")
        if amount < 0:
            raise ValueError("amount cannot be negative")
        if date is None:
            date = dt.date.today()
        expense = {
            "id": self.expense_id,
            "description": str(description),
            "amount": float(amount),
            "category": str(category) if category else "General",
            "date": date,
        }
        self.expenses.append(expense)
        self.expense_id += 1
        return expense

    def update_expense(
        self,
        expense_id: int,
        description: Optional[str] = None,
        amount: Optional[float] = None,
        category: Optional[str] = None,
        date: Optional[dt.date] = None,
    ) -> bool:
        for exp in self.expenses:
            if exp["id"] == expense_id:
                if description is not None:
                    exp["description"] = description
                if amount is not None:
                    exp["amount"] = float(amount)
                if category is not None:
                    exp["category"] = category
                if date is not None:
                    exp["date"] = date
                return True
        return False

    def delete_expense(self, expense_id: int) -> bool:
        for i, exp in enumerate(self.expenses):
            if exp["id"] == expense_id:
                del self.expenses[i]
                return True
        return False

    # ---------- Queries & Summaries ----------
    def get_expenses(self, category: Optional[str] = None) -> List[Dict]:
        if category is None:
            return list(self.expenses)
        return [e for e in self.expenses if e["category"] == category]

    def total_all(self) -> float:
        return sum(e["amount"] for e in self.expenses)

    def total_for_month(self, year: int, month: int) -> float:
        return sum(
            e["amount"]
            for e in self.expenses
            if e["date"].year == year and e["date"].month == month
        )

    def summary_all(self) -> str:
        total = self.total_all()
        return f"Total Expenses: ${total:.2f}"

    def summary_month(self, month: int) -> str:
        if not (1 <= month <= 12):
            raise ValueError("month must be between 1 and 12")
        current_year = dt.date.today().year
        total = self.total_for_month(current_year, month)
        month_name = dt.date(current_year, month, 1).strftime("%B")
        lines = [f"Expenses for {month_name} {current_year}: ${total:.2f}"]
        if month in self.budget:
            budget = self.budget[month]
            if total > budget:
                lines.append(f"WARNING: Budget exceeded! Limit: ${budget:.2f}")
            else:
                lines.append(f"Remaining budget: ${budget - total:.2f}")
        return "\n".join(lines)

    # ---------- Budgets ----------
    def set_budget(self, month: int, amount: float) -> None:
        if not (1 <= month <= 12):
            raise ValueError("month must be between 1 and 12")
        self.budget[month] = float(amount)

    # ---------- Export ----------
    def export_csv(self, filename: str = "expenses.csv") -> str:
        # Ensure directory exists
        directory = os.path.dirname(filename)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with open(filename, "w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(["ID", "Description", "Amount", "Category", "Date"])
            for e in self.expenses:
                writer.writerow([e["id"], e["description"], e["amount"], e["category"], e["date"].isoformat()])
        return filename


# ======================= CLI (with non-interactive fallback) =======================

def build_demo_commands() -> deque:
    """A deterministic demo script used when stdin is not interactive.
    This prevents OSError/EOFError caused by sandboxed environments lacking input().
    """
    today = dt.date.today()
    m = today.month
    return deque([
        # Add a few expenses
        "1", "Groceries", "1500", "Food",
        "1", "Metro Card", "600", "Transport",
        "1", "Electricity Bill", "1200", "Utilities",
        # View all
        "4", "",
        # Set budget for current month and show summary
        "7", str(m), "3000",
        "6", str(m),
        # Update one expense (id=2 -> Metro Card)
        "2", "2", "Monthly Pass", "700", "Transport",
        # Delete an expense (id=1 -> Groceries)
        "3", "1",
        # Export
        "8",
        # Final summary + exit
        "5",
        "9",
    ])


def make_safe_input(input_queue: Optional[deque]) -> Callable[[str], str]:
    """Return an input function that uses builtin input() when possible,
    and falls back to a predefined queue to avoid I/O errors in non-interactive environments.
    """
    def _safe_input(prompt: str) -> str:
        try:
            # If running in a real terminal, use normal input
            if sys.stdin and sys.stdin.isatty():
                return input(prompt)
            # Otherwise, use the queue (non-interactive demo or tests)
            if input_queue and len(input_queue) > 0:
                value = input_queue.popleft()
                # Echo the value so users can see what's being "typed"
                print(f"{prompt}{value}")
                return value
            # If no queue provided, raise to notify caller
            raise EOFError("No interactive input available and no demo queue provided.")
        except (OSError, EOFError):
            if input_queue and len(input_queue) > 0:
                value = input_queue.popleft()
                print(f"{prompt}{value}")
                return value
            raise
    return _safe_input


def menu(tracker: Optional[ExpenseTracker] = None, input_func: Optional[Callable[[str], str]] = None) -> None:
    tracker = tracker or ExpenseTracker()
    # Prepare safe input provider
    if input_func is None:
        # Use demo commands when not interactive
        input_queue = build_demo_commands() if not (sys.stdin and sys.stdin.isatty()) else None
        input_func = make_safe_input(input_queue)

    def prompt_int(msg: str) -> int:
        while True:
            try:
                return int(input_func(msg))
            except ValueError:
                print("Please enter a valid integer.")

    def prompt_float(msg: str) -> float:
        while True:
            try:
                return float(input_func(msg))
            except ValueError:
                print("Please enter a valid number.")

    while True:
        print("\n===== Expense Tracker =====")
        print("1. Add Expense")
        print("2. Update Expense")
        print("3. Delete Expense")
        print("4. View Expenses")
        print("5. Summary of All Expenses")
        print("6. Summary of Specific Month (current year)")
        print("7. Set Monthly Budget")
        print("8. Export to CSV")
        print("9. Exit")

        choice = input_func("Choose an option: ")

        if choice == "1":
            desc = input_func("Enter description: ")
            amt = prompt_float("Enter amount: ")
            cat = input_func("Enter category (default 'General'): ") or "General"
            exp = tracker.add_expense(desc, amt, cat)
            print(f"Added: [{exp['id']}] {exp['description']} - ${exp['amount']} ({exp['category']}) on {exp['date']}")

        elif choice == "2":
            eid = prompt_int("Enter expense ID to update: ")
            new_desc = input_func("New description (leave blank to skip): ")
            amt_raw = input_func("New amount (leave blank to skip): ")
            new_amt = float(amt_raw) if amt_raw.strip() != "" else None
            new_cat = input_func("New category (leave blank to skip): ") or None
            ok = tracker.update_expense(eid, description=(new_desc or None), amount=new_amt, category=new_cat)
            print("Expense updated." if ok else "Expense not found.")

        elif choice == "3":
            eid = prompt_int("Enter expense ID to delete: ")
            ok = tracker.delete_expense(eid)
            print("Expense deleted." if ok else "Expense not found.")

        elif choice == "4":
            cat = input_func("Filter by category (leave blank for all): ") or None
            items = tracker.get_expenses(cat)
            if not items:
                print("No expenses recorded.")
            else:
                print("\n--- Expenses ---")
                for e in items:
                    print(f"[{e['id']}] {e['description']} - ${e['amount']} ({e['category']}) on {e['date']}")

        elif choice == "5":
            print(tracker.summary_all())

        elif choice == "6":
            month = prompt_int("Enter month (1-12): ")
            try:
                print(tracker.summary_month(month))
            except ValueError as e:
                print(e)

        elif choice == "7":
            month = prompt_int("Enter month (1-12): ")
            amount = prompt_float("Enter budget amount: ")
            try:
                tracker.set_budget(month, amount)
                month_name = dt.date(dt.date.today().year, month, 1).strftime("%B")
                print(f"Budget set for {month_name}: ${amount:.2f}")
            except ValueError as e:
                print(e)

        elif choice == "8":
            # Save to a safe location in sandbox if possible
            try:
                default_path = os.path.join("/mnt/data", "expenses.csv") if os.path.exists("/mnt/data") else "expenses.csv"
                path = input_func(f"Enter filename (default: {default_path}): ") or default_path
                out = tracker.export_csv(path)
                print(f"Expenses exported to {out}")
            except Exception as e:
                print(f"Export failed: {e}")

        elif choice == "9":
            print("Goodbye!")
            break
        else:
            print("Invalid choice, try again.")


# ======================= Tests =======================

class TestExpenseTracker(unittest.TestCase):
    def setUp(self):
        self.t = ExpenseTracker()
        # Fixed dates for determinism
        self.d_jan = dt.date(2025, 1, 15)
        self.d_feb = dt.date(2025, 2, 10)

    def test_add_and_total(self):
        self.t.add_expense("Coffee", 100, "Food", self.d_jan)
        self.t.add_expense("Bus", 50, "Transport", self.d_jan)
        self.assertAlmostEqual(self.t.total_all(), 150.0, places=2)

    def test_update(self):
        e = self.t.add_expense("Coffee", 100, "Food", self.d_jan)
        ok = self.t.update_expense(e["id"], amount=120)
        self.assertTrue(ok)
        self.assertAlmostEqual(self.t.total_all(), 120.0, places=2)
        # Ensure amount=0 is allowed
        ok = self.t.update_expense(e["id"], amount=0)
        self.assertTrue(ok)
        self.assertAlmostEqual(self.t.total_all(), 0.0, places=2)

    def test_delete(self):
        e1 = self.t.add_expense("A", 10, date=self.d_jan)
        e2 = self.t.add_expense("B", 20, date=self.d_jan)
        ok = self.t.delete_expense(e1["id"])
        self.assertTrue(ok)
        self.assertAlmostEqual(self.t.total_all(), 20.0, places=2)
        self.assertFalse(self.t.delete_expense(999))

    def test_month_totals(self):
        self.t.add_expense("A", 100, date=self.d_jan)
        self.t.add_expense("B", 200, date=self.d_feb)
        self.assertAlmostEqual(self.t.total_for_month(2025, 1), 100.0, places=2)
        self.assertAlmostEqual(self.t.total_for_month(2025, 2), 200.0, places=2)

    def test_budget_logic(self):
        today = dt.date.today()
        m = today.month
        self.t.add_expense("A", 2000, date=today)
        self.t.set_budget(m, 1500)
        summary = self.t.summary_month(m)
        self.assertIn("Budget exceeded", summary)

    def test_export_csv(self):
        self.t.add_expense("Coffee", 100)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "out.csv")
            out = self.t.export_csv(path)
            self.assertTrue(os.path.exists(out))
            # Simple integrity check
            with open(out, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("ID,Description,Amount,Category,Date", content.splitlines()[0])


# ======================= Entrypoint =======================

def run_tests():
    unittest.main(argv=["-m"], exit=False)


def main():
    parser = argparse.ArgumentParser(description="CLI Expense Tracker")
    parser.add_argument("--test", action="store_true", help="Run unit tests and exit")
    parser.add_argument("--demo", action="store_true", help="Force demo mode (non-interactive)")
    args = parser.parse_args()

    if args.test:
        run_tests()
        return

    # If explicitly asked for demo OR stdin is not a TTY, use demo-friendly input
    if args.demo or not (sys.stdin and sys.stdin.isatty()):
        print("Running in non-interactive demo mode (no stdin). To run tests, use --test.")
        menu()  # menu() will auto-install a safe input provider with demo commands
    else:
        menu()


if __name__ == "__main__":
    main()
