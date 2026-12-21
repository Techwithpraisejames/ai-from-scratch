import json
import unittest
from types import SimpleNamespace

from agent import MAX_TOOL_ROUNDS, execute_tool, run_agent
from expense_tools import get_budget_status, get_spending_summary, get_transactions


def call(name, month="2026-11", category=None, call_id="call_1"):
    return SimpleNamespace(
        type="function_call",
        name=name,
        arguments=json.dumps({"month": month, "category": category}),
        call_id=call_id,
    )


def response(*items, text=""):
    return SimpleNamespace(output=list(items), output_text=text)


class FakeResponses:
    """Return a predetermined response sequence without making API requests."""

    def __init__(self, replies):
        self.replies = iter(replies)
        self.requests = []

    def create(self, **kwargs):
        self.requests.append({**kwargs, "input": list(kwargs["input"])})
        return next(self.replies)


def fake_client(*replies):
    return SimpleNamespace(responses=FakeResponses(replies))


class ExpenseToolTests(unittest.TestCase):
    def test_ledger_total(self):
        summary = get_spending_summary("2026-11")
        self.assertEqual(summary["total_ngn"], 451000)
        self.assertEqual(summary["transaction_count"], 18)
        self.assertEqual(summary["by_category_ngn"]["food"], 115500)

    def test_transaction_filter(self):
        rows = get_transactions("2026-11", "food")["transactions"]
        self.assertEqual(len(rows), 6)
        self.assertEqual(sum(row["amount_ngn"] for row in rows), 115500)

    def test_budget_status(self):
        status = get_budget_status("2026-11", "food")["categories"][0]
        self.assertEqual(status["budget_ngn"], 95000)
        self.assertEqual(status["remaining_ngn"], -20500)

    def test_unsupported_month_and_unknown_tool(self):
        self.assertIn("error", execute_tool(
            "get_transactions", '{"month":"2027-01","category":null}'
        ))
        self.assertIn("error", execute_tool("delete_file", "{}"))
        self.assertIn("error", execute_tool("get_transactions", "not JSON"))
        self.assertIn("error", execute_tool(
            "get_transactions", '{"month":"2026-11","category":"unknown"}'
        ))


class AgentLoopTests(unittest.TestCase):
    def test_two_tool_calls_and_final_answer(self):
        client = fake_client(
            response(call("get_spending_summary")),
            response(call("get_transactions", category="food", call_id="call_2")),
            response(text="Sample final answer."),
        )
        answer, trace = run_agent("Summarize spending and list food expenses.", client, "fake-model")
        self.assertEqual(answer, "Sample final answer.")
        self.assertEqual([entry["tool"] for entry in trace],
                         ["get_spending_summary", "get_transactions"])
        self.assertEqual(trace[0]["result"]["total_ngn"], 451000)
        second_request = client.responses.requests[1]["input"]
        self.assertEqual(second_request[-1]["call_id"], "call_1")
        self.assertEqual(json.loads(second_request[-1]["output"])["total_ngn"], 451000)
        third_request = client.responses.requests[2]["input"]
        self.assertEqual(third_request[-1]["call_id"], "call_2")

    def test_model_can_answer_without_tools(self):
        client = fake_client(response(text="Which month?"))
        answer, trace = run_agent("How much did I spend?", client, "fake-model")
        self.assertEqual(answer, "Which month?")
        self.assertEqual(trace, [])

    def test_tool_limit(self):
        client = fake_client(*[
            response(call("get_spending_summary", call_id=f"call_{i}"))
            for i in range(MAX_TOOL_ROUNDS + 1)
        ])
        answer, trace = run_agent("Keep checking.", client, "fake-model")
        self.assertEqual(len(trace), MAX_TOOL_ROUNDS)
        self.assertIn("limit", answer)


if __name__ == "__main__":
    unittest.main()
