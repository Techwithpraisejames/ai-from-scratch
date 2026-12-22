"""The agent's tools: validated, persistent operations on a SQLite ledger."""
import csv
import re
import sqlite3
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
CATEGORIES = ("housing", "food", "transport", "utilities", "shopping", "entertainment", "other")
DEMO_MONTHS = ("2026-10", "2026-11", "2026-12")


def amount_to_cents(amount_usd):
    """Convert a positive decimal dollar amount to exact integer cents."""
    if not isinstance(amount_usd, str) or not re.fullmatch(r"\d{1,10}(\.\d{1,2})?", amount_usd):
        raise ValueError("Provide a positive dollar amount with at most two decimal places.")
    cents = int(Decimal(amount_usd) * 100)
    if cents <= 0:
        raise ValueError("Amount must be greater than zero.")
    return cents


def dollars(cents):
    """Return an exact decimal string for display and tool results."""
    return f"{Decimal(cents) / 100:.2f}"


def validate_month(month):
    if not isinstance(month, str) or not re.fullmatch(r"\d{4}-\d{2}", month):
        raise ValueError("Use YYYY-MM for the month.")
    date.fromisoformat(month + "-01")
    return month


def validate_category(category, optional=False):
    if category is None and optional:
        return
    if category not in CATEGORIES:
        raise ValueError("Choose a valid expense category.")


def validated_expense(expense):
    if not isinstance(expense, dict) or set(expense) != {"date", "category", "description", "amount_usd"}:
        raise ValueError("Each expense needs a date, category, description and amount.")
    day = expense["date"]
    if not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise ValueError("Use YYYY-MM-DD for the expense date.")
    date.fromisoformat(day)
    validate_category(expense["category"])
    description = expense["description"]
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 200:
        raise ValueError("Provide a description of 1 to 200 characters.")
    return day, expense["category"], description.strip(), amount_to_cents(expense["amount_usd"])


class ExpenseStore:
    """One local ledger. SQL statements always use bound parameters."""

    def __init__(self, path, seed_demo=False):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""
                CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY,
                    date TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT NOT NULL,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS budgets (
                    month TEXT NOT NULL,
                    category TEXT NOT NULL,
                    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
                    PRIMARY KEY (month, category)
                )
            """)
            # Initialize only once, so reopening never duplicates demo rows.
            if db.execute("PRAGMA user_version").fetchone()[0] == 0:
                if seed_demo:
                    self.seed_demo(db)
                db.execute("PRAGMA user_version = 1")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def seed_demo(self, db):
        with (DATA / "transactions.csv").open(encoding="utf-8", newline="") as file:
            rows = [validated_expense(row) for row in csv.DictReader(file)]
        db.executemany(
            "INSERT INTO expenses (date, category, description, amount_cents) VALUES (?, ?, ?, ?)",
            rows,
        )
        with (DATA / "budgets.csv").open(encoding="utf-8", newline="") as file:
            budgets = list(csv.DictReader(file))
        db.executemany(
            "INSERT INTO budgets (month, category, amount_cents) VALUES (?, ?, ?)",
            [(month, row["category"], amount_to_cents(row["monthly_budget_usd"]))
             for month in DEMO_MONTHS for row in budgets],
        )

    def record_expenses(self, expenses):
        """Validate every entry first, then save the entire batch atomically."""
        if not isinstance(expenses, list) or not 1 <= len(expenses) <= 20:
            raise ValueError("Record between 1 and 20 expenses at a time.")
        rows = [validated_expense(expense) for expense in expenses]
        saved = []
        with self.connect() as db:
            for day, category, description, amount in rows:
                cursor = db.execute(
                    "INSERT INTO expenses (date, category, description, amount_cents) VALUES (?, ?, ?, ?)",
                    (day, category, description, amount),
                )
                saved.append({"id": cursor.lastrowid, "date": day, "category": category,
                              "description": description, "amount_usd": dollars(amount)})
        return {"recorded": saved, "total_usd": dollars(sum(row[3] for row in rows))}

    def get_transactions(self, month, category):
        validate_month(month)
        validate_category(category, optional=True)
        sql = "SELECT * FROM expenses WHERE substr(date, 1, 7) = ?"
        params = [month]
        if category is not None:
            sql += " AND category = ?"
            params.append(category)
        with self.connect() as db:
            rows = db.execute(sql + " ORDER BY date DESC, id DESC", params).fetchall()
        transactions = [
            {"id": row["id"], "date": row["date"], "category": row["category"],
             "description": row["description"], "amount_usd": dollars(row["amount_cents"])}
            for row in rows
        ]
        return {"month": month, "category": category, "transactions": transactions}

    def get_spending_summary(self, month, category):
        validate_month(month)
        validate_category(category, optional=True)
        sql = """
            SELECT category, SUM(amount_cents) AS total, COUNT(*) AS count
            FROM expenses WHERE substr(date, 1, 7) = ?
        """
        params = [month]
        if category is not None:
            sql += " AND category = ?"
            params.append(category)
        with self.connect() as db:
            rows = db.execute(sql + " GROUP BY category", params).fetchall()
        return {
            "month": month,
            "category": category,
            "total_usd": dollars(sum(row["total"] for row in rows)),
            "transaction_count": sum(row["count"] for row in rows),
            "by_category_usd": {row["category"]: dollars(row["total"]) for row in rows},
        }

    def set_budget(self, month, category, amount_usd):
        """Create or replace one category budget for a specified month."""
        validate_month(month)
        validate_category(category)
        amount = amount_to_cents(amount_usd)
        with self.connect() as db:
            db.execute("""
                INSERT INTO budgets (month, category, amount_cents) VALUES (?, ?, ?)
                ON CONFLICT(month, category) DO UPDATE SET amount_cents = excluded.amount_cents
            """, (month, category, amount))
        return {"month": month, "category": category, "budget_usd": dollars(amount)}

    def get_budget_status(self, month, category):
        validate_month(month)
        validate_category(category, optional=True)
        sql = """
            SELECT b.category, b.amount_cents AS budget,
                   COALESCE(SUM(e.amount_cents), 0) AS spent
            FROM budgets b
            LEFT JOIN expenses e
                ON e.category = b.category AND substr(e.date, 1, 7) = b.month
            WHERE b.month = ?
        """
        params = [month]
        if category is not None:
            sql += " AND b.category = ?"
            params.append(category)
        with self.connect() as db:
            rows = db.execute(sql + " GROUP BY b.category, b.amount_cents ORDER BY b.category", params).fetchall()
        return {
            "month": month,
            "categories": [
                {"category": row["category"], "budget_usd": dollars(row["budget"]),
                 "spent_usd": dollars(row["spent"]),
                 "remaining_usd": dollars(row["budget"] - row["spent"])}
                for row in rows
            ],
        }

    def available_months(self):
        with self.connect() as db:
            rows = db.execute("""
                SELECT substr(date, 1, 7) AS month FROM expenses
                UNION SELECT month FROM budgets ORDER BY month DESC
            """).fetchall()
        return [row["month"] for row in rows]
