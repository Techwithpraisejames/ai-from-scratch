"""Verify the transcription request and response handling without API calls."""
import unittest
from unittest.mock import Mock, patch

from voice import DEFAULT_VOICE_MODEL, transcribe_audio


class VoiceTests(unittest.TestCase):
    @patch("voice.httpx.post")
    def test_transcription_request(self, post):
        post.return_value = Mock()
        post.return_value.json.return_value = {"text": "I spent twelve dollars on lunch."}
        result = transcribe_audio(b"RIFF example WAV", "test-key")
        self.assertEqual(result, "I spent twelve dollars on lunch.")
        _, kwargs = post.call_args
        self.assertEqual(kwargs["data"]["model"], DEFAULT_VOICE_MODEL)
        self.assertEqual(kwargs["files"]["file"][2], "audio/wav")
        post.return_value.raise_for_status.assert_called_once()

    @patch("voice.httpx.post")
    def test_missing_key_or_recording(self, post):
        for audio, key in ((b"x", ""), (b"", "test-key")):
            with self.assertRaises(ValueError):
                transcribe_audio(audio, key)
        post.assert_not_called()

    @patch("voice.httpx.post")
    def test_empty_transcript(self, post):
        post.return_value.json.return_value = {"text": " "}
        with self.assertRaises(ValueError):
            transcribe_audio(b"RIFF", "test-key")
