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
        app.selectbox[1].select("2026-12").run()
        self.assertEqual(app.metric[0].value, "$1,964.00")
        app.selectbox[0].select("My expenses").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.metric[0].value, "$0.00")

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
            app.selectbox[1].select("2026-12").run()
            app.chat_input[0].set_value("Record lunch and transport for December 22, 2026.").run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, "$1,986.00")
            self.assertEqual(app.metric[1].value, "20")
            self.assertEqual(client.responses.create.call_count, 2)
            self.assertTrue(any("Recorded both expenses" in item.value for item in app.markdown))
            next(button for button in app.button if button.label == "Clear chat").click().run()
            self.assertEqual(app.metric[0].value, "$1,986.00")
            self.assertFalse(any("Recorded both expenses" in item.value for item in app.markdown))

    def test_navigation_shows_separate_views(self):
        app = AppTest.from_file(APP, default_timeout=15).run()
        self.assertEqual(len(app.chat_input), 1)
        app.segmented_control[0].set_value("Overview").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_input), 0)
        app.segmented_control[0].set_value("Transactions").run()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(len(app.dataframe) >= 1)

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
            app.selectbox[1].select("2026-12").run()
            app.audio_input[0].set_value(("recording.wav", b"RIFF test audio", "audio/wav")).run()
            self.assertEqual(len(app.exception), 0)
            transcribe.assert_called_once()
            client.responses.create.assert_not_called()
            self.assertEqual(app.metric[0].value, "$1,964.00")
            app.text_area[0].set_value("I spent $12 on lunch on December 22, 2026.").run()
            transcribe.assert_called_once()
            next(b for b in app.button if b.label == "Send message").click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.metric[0].value, "$1,976.00")
            self.assertEqual(client.responses.create.call_count, 2)
            self.assertTrue(any("Lunch recorded" in item.value for item in app.markdown))
            self.assertEqual(len(app.text_area), 0)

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
        self.assertTrue(any(item.value == "What did you spend today?" for item in app.subheader))
        self.assertFalse(any(item.value == "Latest response" for item in app.subheader))
        self.assertFalse(any(button.label == "Clear chat" for button in app.button))
        self.assertFalse(any(item.label.startswith("View tool calls") for item in app.expander))

    def test_latest_exchange_and_optional_history(self):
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
            self.assertFalse(any("First answer." in item.value for item in app.markdown))
            app.toggle[0].set_value(True).run()
            self.assertTrue(any("First answer." in item.value for item in app.markdown))
            self.assertEqual(client.responses.create.call_count, 2)


if __name__ == "__main__":
    unittest.main()
