import json
import sqlite3
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from agent import MAX_TOOL_CALLS, execute_tool, run_agent
from expense_tools import ExpenseStore, amount_to_cents

TODAY = date(2026, 12, 22)
LUNCH = {"date": "2026-12-22", "category": "food",
         "description": "Lunch", "amount_usd": "12.50"}
RIDE = {"date": "2026-12-22", "category": "transport",
        "description": "Ride", "amount_usd": "10"}


SALARY = {"date": "2026-12-22", "source": "Salary", "amount_usd": "10000"}


def call(name, arguments, call_id="call_1"):
    return SimpleNamespace(type="function_call", name=name,
                           arguments=json.dumps(arguments), call_id=call_id)


def response(*items, text=""):
    return SimpleNamespace(output=list(items), output_text=text)


class FakeResponses:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append({**kwargs, "input": list(kwargs["input"])})
        reply = next(self.replies)
        if isinstance(reply, Exception):
            raise reply
        return reply


def fake_client(*replies):
    return SimpleNamespace(responses=FakeResponses(replies))


class LedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.path = Path(self.temp.name) / "demo-usd.sqlite3"
        self.store = ExpenseStore(self.path, seed_demo=True)

    def tearDown(self):
        self.temp.cleanup()

    def test_demo_seed_and_reopen(self):
        summary = self.store.get_spending_summary("2026-11", None)
        self.assertEqual(summary["total_usd"], "2095.00")
        self.assertEqual(summary["transaction_count"], 18)
        self.assertEqual(summary["by_category_usd"]["food"], "378.00")
        reopened = ExpenseStore(self.path, seed_demo=True)
        self.assertEqual(reopened.get_spending_summary("2026-11", None), summary)

    def test_personal_workspace_starts_empty(self):
        personal = ExpenseStore(Path(self.temp.name) / "personal-usd.sqlite3")
        self.assertEqual(personal.get_transactions("2026-12", None)["transactions"], [])
        self.assertEqual(personal.get_budget_status("2026-12", None)["categories"], [])

    def test_record_multiple_and_persist(self):
        result = self.store.record_expenses([LUNCH, RIDE])
        self.assertEqual(result["total_usd"], "22.50")
        self.assertEqual(len(result["recorded"]), 2)
        reopened = ExpenseStore(self.path, seed_demo=True)
        summary = reopened.get_spending_summary("2026-12", None)
        self.assertEqual(summary["transaction_count"], 20)
        self.assertEqual(summary["total_usd"], "1986.50")

    def test_income_and_cash_flow(self):
        personal = ExpenseStore(Path(self.temp.name) / "personal-usd.sqlite3")
        self.assertIsNone(personal.get_cash_flow("2026-12")["percent_income_spent"])
        personal.record_expenses([
            {**LUNCH, "amount_usd": "500"},
            {**LUNCH, "category": "shopping", "description": "Laptop", "amount_usd": "1500"},
            {**LUNCH, "amount_usd": "300"},
        ])
        self.assertEqual(personal.record_income([SALARY])["total_usd"], "10000.00")
        self.assertEqual(personal.get_cash_flow("2026-12"), {
            "month": "2026-12", "income_usd": "10000.00", "expenses_usd": "2300.00",
            "net_cash_flow_usd": "7700.00", "income_count": 1, "expense_count": 3,
            "percent_income_spent": "23.00",
        })
        self.assertEqual(personal.get_income("2026-12")["entries"][0]["source"], "Salary")
        reopened = ExpenseStore(personal.path)
        self.assertEqual(reopened.get_cash_flow("2026-12"), personal.get_cash_flow("2026-12"))

    def test_income_validation_and_income_only_month(self):
        personal = ExpenseStore(Path(self.temp.name) / "personal-usd.sqlite3")
        with self.assertRaises(ValueError):
            personal.record_income([SALARY, {**SALARY, "amount_usd": "-10"}])
        self.assertEqual(personal.get_income("2026-12")["transaction_count"], 0)
        personal.record_income([{**SALARY, "date": "2027-01-01"}])
        self.assertIn("2027-01", personal.available_months())
        self.assertEqual(personal.get_cash_flow("2027-01")["net_cash_flow_usd"], "10000.00")
        self.assertEqual(personal.get_cash_flow("2027-01")["percent_income_spent"], "0.00")

    def test_existing_database_migration(self):
        personal = ExpenseStore(Path(self.temp.name) / "personal-usd.sqlite3")
        personal.record_expenses([LUNCH])
        personal.set_budget("2026-12", "food", "100")
        for store, seed in ((personal, False), (self.store, True)):
            before = store.get_spending_summary("2026-12", None)
            budgets = store.get_budget_status("2026-12", None)
            # Reproduce the v1 database shape before migration.
            with sqlite3.connect(store.path) as db:
                db.execute("DROP TABLE income")
                db.execute("PRAGMA user_version = 1")
            migrated = ExpenseStore(store.path, seed_demo=seed)
            self.assertEqual(migrated.get_spending_summary("2026-12", None), before)
            self.assertEqual(migrated.get_budget_status("2026-12", None), budgets)
            self.assertEqual(migrated.get_income("2026-12")["total_usd"], "3200.00" if seed else "0.00")
            self.assertEqual(ExpenseStore(store.path, seed_demo=seed).get_income("2026-12"),
                             migrated.get_income("2026-12"))

    def test_transaction_filter(self):
        rows = self.store.get_transactions("2026-11", "food")["transactions"]
        self.assertEqual(len(rows), 6)

    def test_budget_and_update(self):
        status = self.store.get_budget_status("2026-11", "food")["categories"][0]
        self.assertEqual(status["remaining_usd"], "-28.00")
        self.store.record_expenses([RIDE])
        self.assertEqual(self.store.get_budget_status("2026-12", "transport")["categories"][0]["remaining_usd"],
                         "2.00")
        self.store.set_budget("2026-12", "transport", "150")
        reopened = ExpenseStore(self.path, seed_demo=True)
        status = reopened.get_budget_status("2026-12", "transport")["categories"][0]
        self.assertEqual(status["remaining_usd"], "32.00")
        self.assertEqual(reopened.get_budget_status("2026-11", "transport")["categories"][0]["budget_usd"],
                         "120.00")

    def test_invalid_batch_is_atomic(self):
        with self.assertRaises(ValueError):
            self.store.record_expenses([LUNCH, {**RIDE, "amount_usd": "-1"}])
        self.assertEqual(self.store.get_spending_summary("2026-12", None)["transaction_count"], 18)

    def test_invalid_arguments(self):
        for amount in ("0", "-4", "1.001", "NaN", "1e9", None):
            with self.subTest(amount=amount), self.assertRaises(ValueError):
                amount_to_cents(amount)
        for params in (
            {"month": "2026-13", "category": None},
            {"month": "2026-12", "category": "bad"},
            {"month": "2026-12"},
        ):
            self.assertIn("error", execute_tool(self.store, "get_transactions", json.dumps(params)))
        self.assertIn("error", execute_tool(self.store, "delete_file", "{}"))
        self.assertIn("error", execute_tool(self.store, "get_transactions", "not JSON"))
        with self.assertRaises(ValueError):
            self.store.record_expenses([{**LUNCH, "date": "2026-02-30"}])

    def test_new_month_and_no_budget(self):
        self.assertEqual(self.store.get_spending_summary("2027-01", None)["transaction_count"], 0)
        self.assertEqual(self.store.get_budget_status("2027-01", None)["categories"], [])
        self.store.set_budget("2027-01", "food", "100")
        self.assertIn("2027-01", self.store.available_months())
        self.assertEqual(self.store.get_budget_status("2027-01", "food")["categories"][0]["remaining_usd"],
                         "100.00")

    def test_descriptions_are_data(self):
        self.store.record_expenses([{**LUNCH, "description": "'; DROP TABLE expenses; --"}])
        self.assertEqual(self.store.get_spending_summary("2026-12", None)["transaction_count"], 19)


class AgentLoopTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.store = ExpenseStore(Path(self.temp.name) / "demo-usd.sqlite3", seed_demo=True)

    def tearDown(self):
        self.temp.cleanup()

    def test_record_then_read_budget(self):
        client = fake_client(
            response(call("record_expenses", {"expenses": [LUNCH, RIDE]})),
            response(call("get_budget_status", {"month": "2026-12", "category": "transport"}, "call_2")),
            response(text="Sample answer."),
        )
        answer, trace = run_agent("Record lunch and ride, then check transport budget.", client,
                                  "fake-model", self.store, today=TODAY)
        self.assertEqual(answer, "Sample answer.")
        self.assertEqual([entry["tool"] for entry in trace], ["record_expenses", "get_budget_status"])
        self.assertEqual(trace[1]["result"]["categories"][0]["remaining_usd"], "2.00")
        second_request = client.responses.requests[1]["input"]
        self.assertEqual(second_request[-1]["call_id"], "call_1")
        self.assertEqual(json.loads(second_request[-1]["output"])["total_usd"], "22.50")
        self.assertIn("2026-12-22", client.responses.requests[0]["instructions"])

    def test_mixed_income_expenses_and_cash_flow(self):
        personal = ExpenseStore(Path(self.temp.name) / "personal-usd.sqlite3")
        client = fake_client(
            response(call("record_income", {"entries": [SALARY]})),
            response(call("record_expenses", {"expenses": [LUNCH, RIDE]}, "call_2")),
            response(call("get_cash_flow", {"month": "2026-12"}, "call_3")),
            response(text="Recorded salary and both expenses."),
        )
        answer, trace = run_agent("I received $10,000 and spent $12.50 on lunch and $10 on a ride.",
                                  client, "fake-model", personal, today=TODAY)
        self.assertEqual([item["tool"] for item in trace], ["record_income", "record_expenses", "get_cash_flow"])
        self.assertEqual(trace[-1]["result"]["net_cash_flow_usd"], "9977.50")
        self.assertIn("both expenses", answer)

    def test_duplicate_income_write(self):
        client = fake_client(
            response(call("record_income", {"entries": [SALARY]})),
            response(call("record_income", {"entries": [SALARY]}, "call_2")),
            response(text="Recorded salary."),
        )
        _, trace = run_agent("Record my salary.", client, "fake-model", self.store)
        self.assertTrue(trace[1]["reused"])
        self.assertEqual(self.store.get_income("2026-12")["total_usd"], "13200.00")

    def test_duplicate_write_reuses_result(self):
        client = fake_client(
            response(call("record_expenses", {"expenses": [RIDE]})),
            response(call("record_expenses", {"expenses": [RIDE]}, "call_2")),
            response(text="Recorded."),
        )
        _, trace = run_agent("Record the ride.", client, "fake-model", self.store)
        self.assertTrue(trace[1]["reused"])
        self.assertEqual(trace[0]["result"], trace[1]["result"])
        self.assertEqual(self.store.get_spending_summary("2026-12", None)["transaction_count"], 19)

    def test_history_is_available(self):
        client = fake_client(response(text="Which month?"))
        answer, trace = run_agent("What about transport?", client, "fake-model", self.store,
                                  history=[{"role": "user", "content": "Check December food spending."},
                                           {"role": "assistant", "content": "Food total."}])
        self.assertEqual(trace, [])
        self.assertEqual(answer, "Which month?")
        self.assertEqual(len(client.responses.requests[0]["input"]), 3)

    def test_tool_limit(self):
        client = fake_client(*[
            response(call("get_spending_summary", {"month": "2026-12", "category": None}, f"call_{i}"))
            for i in range(MAX_TOOL_CALLS + 1)
        ])
        answer, trace = run_agent("Keep checking.", client, "fake-model", self.store)
        self.assertEqual(len(trace), MAX_TOOL_CALLS)
        self.assertIn("limit", answer)

    def test_failure_after_write_reports_saved_results(self):
        client = fake_client(
            response(call("record_expenses", {"expenses": [RIDE]})),
            RuntimeError("network failure"),
        )
        answer, trace = run_agent("Record ride.", client, "fake-model", self.store)
        self.assertIn("already saved", answer)
        self.assertEqual(len(trace), 1)
        self.assertEqual(self.store.get_spending_summary("2026-12", None)["transaction_count"], 19)


if __name__ == "__main__":
    unittest.main()
