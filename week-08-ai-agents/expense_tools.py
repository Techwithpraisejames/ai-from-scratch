"""Read the sample ledger and calculate exact amounts in naira."""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
CATEGORIES = ("housing", "food", "transport", "utilities", "shopping", "entertainment")
MONTHS = ("2026-10", "2026-11", "2026-12")


def read_csv(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def get_transactions(month, category=None):
    """Return the recorded transactions for a month and optional category."""
    if month not in MONTHS:
        raise ValueError("Choose a recorded month: October, November or December 2026.")
    if category is not None and category not in CATEGORIES:
        raise ValueError("Unknown spending category.")
    rows = [
        {**row, "amount_ngn": int(row["amount_ngn"])}
        for row in read_csv("transactions.csv")
        if row["date"].startswith(month)
        and (category is None or row["category"] == category)
    ]
    return {"month": month, "category": category, "transactions": rows}


def get_spending_summary(month, category=None):
    """Calculate the total, counts and category breakdown from the ledger."""
    rows = get_transactions(month, category)["transactions"]
    totals = {}
    for row in rows:
        key = row["category"]
        totals[key] = totals.get(key, 0) + row["amount_ngn"]
    return {
        "month": month,
        "category": category,
        "total_ngn": sum(totals.values()),
        "transaction_count": len(rows),
        "by_category_ngn": totals,
    }


def get_budget_status(month, category=None):
    """Compare recorded spending against the fictional monthly budget."""
    spending = get_spending_summary(month, category)["by_category_ngn"]
    budgets = [
        row for row in read_csv("budgets.csv")
        if category is None or row["category"] == category
    ]
    results = []
    for row in budgets:
        key = row["category"]
        limit = int(row["monthly_budget_ngn"])
        spent = spending.get(key, 0)
        results.append({
            "category": key,
            "budget_ngn": limit,
            "spent_ngn": spent,
            "remaining_ngn": limit - spent,
        })
    return {"month": month, "categories": results}
