"""Verify local audio handling and model setup without downloading weights."""
import hashlib
import io
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

from download_voice_model import verify_model
from voice import MODEL_FILES, load_recognizer, read_wav, transcribe_audio


def wav_bytes(rate=16000, channels=1, frames=b"\x00\x00\x00\x40"):
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(rate)
        audio.writeframes(frames)
    return buffer.getvalue()


class VoiceTests(unittest.TestCase):
    def tearDown(self):
        load_recognizer.cache_clear()

    def test_wav_is_normalized(self):
        samples = read_wav(wav_bytes())
        self.assertEqual(samples.tolist(), [0.0, 0.5])
        self.assertEqual(str(samples.dtype), "float32")

    def test_invalid_wav_and_sample_rate(self):
        for audio in (b"bad audio", wav_bytes(rate=8000), wav_bytes(channels=2), wav_bytes(frames=b"")):
            with self.subTest(audio=audio), self.assertRaises(ValueError):
                read_wav(audio)

    @patch("voice.load_recognizer")
    def test_local_transcription(self, load):
        stream = Mock()
        stream.result.text = "I spent twelve dollars on lunch."
        recognizer = load.return_value
        recognizer.create_stream.return_value = stream
        result = transcribe_audio(wav_bytes())
        self.assertEqual(result, "I spent twelve dollars on lunch.")
        stream.accept_waveform.assert_called_once()
        self.assertEqual(stream.accept_waveform.call_args.args[0], 16000)
        recognizer.decode_stream.assert_called_once_with(stream)

    @patch("voice.load_recognizer")
    def test_empty_transcript(self, load):
        load.return_value.create_stream.return_value.result.text = " "
        with self.assertRaises(ValueError):
            transcribe_audio(wav_bytes())

    def test_missing_model(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(RuntimeError):
                load_recognizer(Path(tmp))

    def test_quantized_recognizer_configuration_and_cache(self):
        factory = Mock()
        module = SimpleNamespace(OfflineRecognizer=SimpleNamespace(from_transducer=factory))
        with TemporaryDirectory() as tmp, patch("voice.voice_ready", return_value=True), \
                patch.dict("sys.modules", {"sherpa_onnx": module}):
            model = Path(tmp)
            self.assertIs(load_recognizer(model), load_recognizer(model))
            factory.assert_called_once()
            self.assertEqual(factory.call_args.kwargs["provider"], "cpu")
            self.assertEqual(factory.call_args.kwargs["encoder"], str(model / "encoder.onnx"))
            self.assertEqual(factory.call_args.kwargs["num_threads"], 2)

    def test_model_manifest_verification(self):
        with TemporaryDirectory() as tmp:
            model = Path(tmp)
            entries = []
            for name in MODEL_FILES:
                content = name.encode()
                (model / name).write_bytes(content)
                entries.append(f"{hashlib.sha256(content).hexdigest()}  {name}")
            (model / "SHA256SUMS").write_text("\n".join(entries), encoding="utf-8")
            verify_model(model)
            (model / "encoder.onnx").write_bytes(b"corrupted")
            with self.assertRaises(RuntimeError):
                verify_model(model)
