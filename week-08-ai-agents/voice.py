"""Optional microphone transcription using Mistral Voxtral 3.1."""
import httpx

DEFAULT_VOICE_MODEL = "voxtral-mini-transcribe-3-1"


def transcribe_audio(audio_bytes, api_key, model=DEFAULT_VOICE_MODEL):
    """Send a completed WAV recording to the transcription endpoint."""
    if not api_key:
        raise ValueError("Set MISTRAL_API_KEY to use voice input.")
    if not audio_bytes or len(audio_bytes) > 10 * 1024 * 1024:
        raise ValueError("Record a short voice message (up to 10 MB).")
    response = httpx.post(
        "https://api.mistral.ai/v1/audio/transcriptions",
        headers={"Authorization": f"Bearer {api_key}"},
        data={"model": model},
        files={"file": ("expense.wav", audio_bytes, "audio/wav")},
        timeout=60,
    )
    response.raise_for_status()
    transcript = response.json().get("text", "").strip()
    if not transcript:
        raise ValueError("No speech was detected. Try recording again.")
    return transcript
