"""UI smoke tests with a mock model; no API key or real account is used."""
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from expense_tools import DATA

APP = str(Path(__file__).resolve().parents[1] / "app.py")


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        data = Path(self.tmp.name)
        for name in ("transactions.csv", "budgets.csv"):
            shutil.copyfile(DATA / name, data / name)
        self.patcher = patch("expense_tools.DATA", data)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_workspaces_are_separate(self):
        app = AppTest.from_file(APP, default_timeout=15).run()
        self.assertEqual(len(app.exception), 0)
        app.selectbox[0].select("2026-12").run()
        self.assertEqual(app.metric[0].value, "₦411,000.00")
        app.radio[0].set_value("My expenses").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "₦0.00")

    def test_chat_write_refreshes_dashboard(self):
        tool_call = SimpleNamespace(
            type="function_call", name="record_expenses", call_id="demo_call",
            arguments=json.dumps({"expenses": [
                {"date": "2026-12-22", "category": "food", "description": "Lunch",
                 "amount_ngn": "3500"},
                {"date": "2026-12-22", "category": "transport", "description": "Ride",
                 "amount_ngn": "1500"},
            ]}),
        )
        client = SimpleNamespace(responses=SimpleNamespace(
            create=Mock(side_effect=[
                SimpleNamespace(output=[tool_call], output_text=""),
                SimpleNamespace(output=[], output_text="Recorded both expenses."),
            ])
        ))
        with patch.dict("os.environ", {"OPENAI_API_KEY": "offline-test-key"}), patch("openai.OpenAI", return_value=client):
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.selectbox[0].select("2026-12").run()
            app.chat_input[0].set_value("Record lunch and transport for December 22, 2026.").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, "₦416,000.00")
            self.assertEqual(app.metric[1].value, "20")
            self.assertEqual(client.responses.create.call_count, 2)
            self.assertTrue(any("Recorded both expenses" in item.value for item in app.markdown))
            app.button[0].click().run()
            self.assertEqual(app.metric[0].value, "₦416,000.00")
            self.assertFalse(any("Recorded both expenses" in item.value for item in app.markdown))


if __name__ == "__main__":
    unittest.main()
