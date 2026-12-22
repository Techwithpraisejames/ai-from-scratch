"""UI smoke tests with a mock model; no API key or real account is used."""
import json
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from streamlit.testing.v1 import AppTest

from expense_tools import DATA, ExpenseStore

APP = str(Path(__file__).resolve().parents[1] / "app.py")


class AppTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        data = Path(self.tmp.name)
        for name in ("transactions.csv", "budgets.csv", "income.csv"):
            shutil.copyfile(DATA / name, data / name)
        self.data = data
        self.patcher = patch("expense_tools.DATA", data)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def demo(self):
        return ExpenseStore(self.data / "demo-usd.sqlite3", seed_demo=True)

    def test_workspaces_are_separate(self):
        app = AppTest.from_file(APP, default_timeout=15).run()
        self.assertEqual(len(app.exception), 0)
        app.radio[0].set_value("Overview").run()
        app.selectbox[1].select("2026-12").run()
        self.assertEqual(app.metric[0].value, "$3,200.00")
        self.assertEqual(app.metric[1].value, "$1,964.00")
        self.assertEqual(app.metric[2].value, "$1,236.00")
        app.selectbox[0].select("My finances").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "$0.00")
        self.assertEqual(app.metric[1].value, "$0.00")

    def test_chat_write_refreshes_dashboard(self):
        tool_call = SimpleNamespace(
            type="function_call", name="record_expenses", call_id="demo_call",
            arguments=json.dumps({"expenses": [
                {"date": "2026-12-22", "category": "food", "description": "Lunch",
                 "amount_usd": "12"},
                {"date": "2026-12-22", "category": "transport", "description": "Ride",
                 "amount_usd": "10"},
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
            app.chat_input[0].set_value("Record lunch and transport for December 22, 2026.").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(self.demo().get_cash_flow("2026-12")["expenses_usd"], "1986.00")
            self.assertEqual(self.demo().get_cash_flow("2026-12")["expense_count"], 20)
            self.assertEqual(client.responses.create.call_count, 2)
            self.assertTrue(any("Recorded both expenses" in item.value for item in app.markdown))
            app.radio[0].set_value("Overview").run()
            app.selectbox[1].select("2026-12").run()
            self.assertEqual(app.metric[1].value, "$1,986.00")
            app.radio[0].set_value("Chat").run()
            next(button for button in app.button if button.label == "New chat").click().run()
            self.assertEqual(self.demo().get_cash_flow("2026-12")["expenses_usd"], "1986.00")
            self.assertFalse(any("Recorded both expenses" in item.value for item in app.markdown))

    def test_navigation_shows_separate_views(self):
        app = AppTest.from_file(APP, default_timeout=15).run()
        self.assertEqual(len(app.chat_input), 1)
        app.radio[0].set_value("Overview").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_input), 0)
        app.radio[0].set_value("Transactions").run()
        self.assertEqual(len(app.exception), 0)
        app.selectbox[1].select("2026-12").run()
        self.assertTrue(len(app.dataframe) >= 1)
        self.assertIn("Income", app.dataframe[0].value["Type"].tolist())
        app.segmented_control[0].set_value("Income").run()
        self.assertEqual(app.dataframe[0].value["Type"].tolist(), ["Income"])

    def test_voice_requires_review_before_agent_runs(self):
        tool_call = SimpleNamespace(
            type="function_call", name="record_expenses", call_id="voice_call",
            arguments=json.dumps({"expenses": [
                {"date": "2026-12-22", "category": "food", "description": "Lunch",
                 "amount_usd": "12"},
            ]}),
        )
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(side_effect=[
            SimpleNamespace(output=[tool_call], output_text=""),
            SimpleNamespace(output=[], output_text="Lunch recorded."),
        ])))
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test"}), \
             patch("openai.OpenAI", return_value=client), \
             patch("voice.voice_ready", return_value=True), \
             patch("voice.transcribe_audio", return_value="I spent $10 on lunch.") as transcribe:
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.audio_input[0].set_value(("recording.wav", b"RIFF test audio", "audio/wav")).run()
            self.assertEqual(len(app.exception), 0)
            transcribe.assert_called_once()
            client.responses.create.assert_not_called()
            self.assertEqual(self.demo().get_cash_flow("2026-12")["expenses_usd"], "1964.00")
            app.text_area[0].set_value("I spent $12 on lunch on December 22, 2026.").run()
            transcribe.assert_called_once()
            next(b for b in app.button if b.label == "Send message").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(self.demo().get_cash_flow("2026-12")["expenses_usd"], "1976.00")
            self.assertEqual(client.responses.create.call_count, 2)
            self.assertTrue(any("Lunch recorded" in item.value for item in app.markdown))
            self.assertEqual(len(app.text_area), 0)

    def test_voice_records_mixed_income_and_expenses(self):
        salary = SimpleNamespace(type="function_call", name="record_income", call_id="salary",
            arguments=json.dumps({"entries": [{"date": "2026-12-22", "source": "Salary",
                                              "amount_usd": "10000"}]}))
        spending = SimpleNamespace(type="function_call", name="record_expenses", call_id="expenses",
            arguments=json.dumps({"expenses": [{"date": "2026-12-22", "category": "food",
                "description": "Groceries", "amount_usd": "300"}]}))
        transcript = "I received $10,000 in salary and spent $300 on groceries."
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(side_effect=[
            SimpleNamespace(output=[salary], output_text=""),
            SimpleNamespace(output=[spending], output_text=""),
            SimpleNamespace(output=[], output_text="Recorded both transactions."),
        ])))
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test"}), \
             patch("openai.OpenAI", return_value=client), \
             patch("voice.voice_ready", return_value=True), \
             patch("voice.transcribe_audio", return_value=transcript):
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.selectbox[0].select("My finances").run()
            app.audio_input[0].set_value(("recording.wav", b"RIFF test", "audio/wav")).run()
            client.responses.create.assert_not_called()
            next(button for button in app.button if button.label == "Send message").click().run()
            self.assertEqual(len(app.exception), 0)
            personal = ExpenseStore(self.data / "personal-usd.sqlite3")
            flow = personal.get_cash_flow("2026-12")
            self.assertEqual(flow["income_usd"], "10000.00")
            self.assertEqual(flow["expenses_usd"], "300.00")
            self.assertEqual(flow["net_cash_flow_usd"], "9700.00")
            app.radio[0].set_value("Overview").run()
            app.selectbox[1].select("2026-12").run()
            self.assertEqual([metric.value for metric in app.metric],
                             ["$10,000.00", "$300.00", "$9,700.00"])

    def test_new_recording_replaces_previous_transcript(self):
        with patch("voice.voice_ready", return_value=True), \
             patch("voice.transcribe_audio", side_effect=["First clip", "Second clip"]) as transcribe:
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.audio_input[0].set_value(("first.wav", b"RIFF first", "audio/wav")).run()
            self.assertEqual(app.text_area[0].value, "First clip")
            app.audio_input[0].set_value(("second.wav", b"RIFF second", "audio/wav")).run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.text_area[0].value, "Second clip")
            self.assertEqual(transcribe.call_count, 2)
            app.run()
            self.assertEqual(transcribe.call_count, 2)

    def test_transcription_failure_can_be_retried(self):
        with patch("voice.voice_ready", return_value=True), \
             patch("voice.transcribe_audio", side_effect=[ValueError("No speech detected."), "Recovered"]) as transcribe:
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.audio_input[0].set_value(("retry.wav", b"RIFF retry", "audio/wav")).run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("No speech detected" in error.value for error in app.error))
            self.assertEqual(len(app.text_area), 0)
            app.run()
            transcribe.assert_called_once()
            next(button for button in app.button if button.label == "Retry transcription").click().run()
            self.assertEqual(transcribe.call_count, 2)
            self.assertEqual(app.text_area[0].value, "Recovered")
            self.assertEqual(len(app.exception), 0)

    def test_empty_chat_has_clear_composer_and_no_output_area(self):
        app = AppTest.from_file(APP, default_timeout=15).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_input), 1)
        self.assertTrue(any(item.value == "What would you like to track today?" for item in app.title))
        self.assertEqual(len(app.metric), 0)
        self.assertFalse(any(item.value == "Latest response" for item in app.subheader))
        self.assertFalse(any(button.label == "New chat" for button in app.button))
        self.assertFalse(any(item.label.startswith("View tool calls") for item in app.expander))

    def test_conversation_in_chronological_order(self):
        client = SimpleNamespace(responses=SimpleNamespace(create=Mock(side_effect=[
            SimpleNamespace(output=[], output_text="First answer."),
            SimpleNamespace(output=[], output_text="Second answer."),
        ])))
        with patch.dict("os.environ", {"OPENAI_API_KEY": "test"}), \
             patch("openai.OpenAI", return_value=client):
            app = AppTest.from_file(APP, default_timeout=15).run()
            app.chat_input[0].set_value("First question.").run()
            app.chat_input[0].set_value("Second question.").run()
            self.assertEqual(len(app.exception), 0)
            self.assertTrue(any("Second answer." in item.value for item in app.markdown))
            rendered = [item.value for item in app.markdown]
            self.assertLess(rendered.index("First answer."), rendered.index("Second answer."))
            self.assertEqual(len(app.chat_message), 4)
            self.assertEqual(client.responses.create.call_count, 2)


if __name__ == "__main__":
    unittest.main()
