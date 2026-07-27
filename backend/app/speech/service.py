"""Speech transcription service using Whisper via OpenRouter."""

import logging
import math
import tempfile
from dataclasses import dataclass
from pathlib import Path

from app.config import settings
from app.llm.openai_client import get_transcription_client
from app.speech.preprocessing import AudioValidationError, preprocess_audio

logger = logging.getLogger(__name__)

# Hints Whisper about the expected elderly wellbeing conversation context
WHISPER_PROMPT = (
    "Elderly person speaking about daily life in a care center: mood, activities, meals, "
    "sleep, loneliness, family, energy, and how they have been feeling."
    "health, retirement, and emotional wellbeing. European accents, slow pace."
)

DEMO_TRANSCRIPT = "I've been feeling a bit lonely lately, but I'm managing."


@dataclass
class TranscriptionResult:
    transcript: str
    language: str
    confidence: str


class SpeechService:
    def transcribe(self, audio_bytes: bytes, filename: str) -> TranscriptionResult:
        try:
            prepared = preprocess_audio(audio_bytes, filename)
        except AudioValidationError:
            raise

        client = get_transcription_client()
        if not client:
            return TranscriptionResult(
                transcript=DEMO_TRANSCRIPT,
                language="en",
                confidence="demo",
            )

        suffix = Path(prepared.filename).suffix or f".{prepared.format}"
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            tmp.write(prepared.data)
            tmp_path = tmp.name

        try:
            with open(tmp_path, "rb") as audio_file:
                kwargs: dict = {
                    "model": settings.transcription_model,
                    "file": audio_file,
                    "response_format": "verbose_json",
                    "prompt": WHISPER_PROMPT,
                }
                if settings.whisper_language:
                    kwargs["language"] = settings.whisper_language

                response = client.audio.transcriptions.create(**kwargs)

            transcript = (response.text or "").strip()
            language = getattr(response, "language", None) or "unknown"
            confidence = self._estimate_confidence(response, transcript)

            logger.info(
                "Transcribed audio (%s, %s): %d chars, confidence=%s",
                prepared.format,
                ", ".join(prepared.notes),
                len(transcript),
                confidence,
            )

            return TranscriptionResult(
                transcript=transcript,
                language=language,
                confidence=confidence,
            )
        except Exception:
            provider = "OpenRouter" if settings.uses_openrouter else "OpenAI"
            logger.exception("%s transcription failed", provider)
            raise
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def _estimate_confidence(self, response, transcript: str) -> str:
        """Derive a 0.00–1.00 confidence string from Whisper segment log-probabilities."""
        segments = getattr(response, "segments", None) or []
        logprobs = [
            segment.avg_logprob
            for segment in segments
            if getattr(segment, "avg_logprob", None) is not None
        ]

        if logprobs:
            avg_logprob = sum(logprobs) / len(logprobs)
            # avg_logprob typically ranges from ~-1.0 (poor) to ~0.0 (excellent)
            score = min(1.0, max(0.0, math.exp(avg_logprob)))
            return f"{score:.2f}"

        if not transcript:
            return "0.00"

        duration = getattr(response, "duration", None)
        if duration and duration > 0:
            chars_per_second = len(transcript) / duration
            # Very slow elderly speech ~2-8 chars/s; silence-heavy audio scores lower
            score = min(1.0, max(0.3, chars_per_second / 10.0))
            return f"{score:.2f}"

        return "0.70"


speech_service = SpeechService()
