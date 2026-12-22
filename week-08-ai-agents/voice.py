"""Local speech recognition with the VoxNexus English ASR model."""
import io
import wave
from functools import lru_cache
from importlib.util import find_spec
from pathlib import Path

MODEL_ID = "voxnexusai/VoxNexus-ASR-en-24M-v1"
MODEL_ROOT = Path(__file__).resolve().parent / "models" / "voxnexus"
MODEL_DIR = MODEL_ROOT / "offline-int8"
MODEL_FILES = ("encoder.onnx", "decoder.onnx", "joiner.onnx", "tokens.txt")
SAMPLE_RATE = 16000
MAX_SECONDS = 60


def voice_ready(model_dir=MODEL_DIR):
    """Keep text chat available even before the optional voice setup."""
    return find_spec("sherpa_onnx") is not None and all(
        (Path(model_dir) / name).is_file() for name in MODEL_FILES
    )


def read_wav(audio_bytes):
    """Decode a short 16 kHz, mono, 16-bit WAV clip into normalized samples."""
    import numpy as np

    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (SAMPLE_RATE, 1, 2):
                raise ValueError("Use 16 kHz mono, 16-bit WAV audio.")
            frame_count = audio.getnframes()
            if not 0 < frame_count <= MAX_SECONDS * SAMPLE_RATE:
                raise ValueError(f"Record a message of up to {MAX_SECONDS} seconds.")
            frames = audio.readframes(frame_count)
            if len(frames) != frame_count * 2:
                raise ValueError("The recording is incomplete. Record it again.")
    except (wave.Error, EOFError) as error:
        raise ValueError("The recording is not a valid WAV file.") from error
    return np.frombuffer(frames, dtype="<i2").astype(np.float32) / 32768.0


@lru_cache(maxsize=1)
def load_recognizer(model_dir=MODEL_DIR):
    """Load the quantized full-context recognizer once on CPU."""
    if not voice_ready(model_dir):
        raise RuntimeError("Install the voice requirements and run download_voice_model.py first.")
    import sherpa_onnx

    path = Path(model_dir)
    return sherpa_onnx.OfflineRecognizer.from_transducer(
        tokens=str(path / "tokens.txt"),
        encoder=str(path / "encoder.onnx"),
        decoder=str(path / "decoder.onnx"),
        joiner=str(path / "joiner.onnx"),
        sample_rate=SAMPLE_RATE,
        feature_dim=80,
        num_threads=2,
        provider="cpu",
        decoding_method="modified_beam_search",
        max_active_paths=4,
        blank_penalty=0.0,
    )


def transcribe_audio(audio_bytes, model_dir=MODEL_DIR):
    """Transcribe a complete recording locally; the audio is never uploaded."""
    samples = read_wav(audio_bytes)
    recognizer = load_recognizer(model_dir)
    stream = recognizer.create_stream()
    stream.accept_waveform(SAMPLE_RATE, samples)
    recognizer.decode_stream(stream)
    transcript = stream.result.text.strip()
    if not transcript:
        raise ValueError("No speech detected. Try recording again.")
    return transcript
