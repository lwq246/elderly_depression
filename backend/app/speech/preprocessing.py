"""Audio validation and preprocessing for elderly speech transcription."""

import logging
import struct
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

MAX_AUDIO_BYTES = 25 * 1024 * 1024  # 25 MB — Whisper limit
MIN_AUDIO_BYTES = 256

SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".m4a", ".webm", ".ogg", ".flac", ".aac"}

FORMAT_MAP = {
    ".wav": "wav",
    ".mp3": "mp3",
    ".m4a": "m4a",
    ".webm": "webm",
    ".ogg": "ogg",
    ".flac": "flac",
    ".aac": "aac",
}

# Magic-byte signatures for basic format detection
_SIGNATURES: list[tuple[bytes, str]] = [
    (b"RIFF", "wav"),
    (b"ID3", "mp3"),
    (b"\xff\xfb", "mp3"),
    (b"\xff\xf3", "mp3"),
    (b"\xff\xf2", "mp3"),
    (b"fLaC", "flac"),
    (b"OggS", "ogg"),
]


@dataclass
class PreprocessedAudio:
    data: bytes
    filename: str
    format: str
    original_size: int
    notes: list[str]


class AudioValidationError(ValueError):
    pass


def detect_format(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in FORMAT_MAP:
        return FORMAT_MAP[suffix]

    for signature, fmt in _SIGNATURES:
        if data[: len(signature)] == signature:
            return fmt

    if len(data) >= 4 and data[:4] == b"\x1a\x45\xdf\xa3":
        return "webm"

    return "webm"


def validate_audio(data: bytes, filename: str) -> None:
    if not data:
        raise AudioValidationError("Audio file is empty.")
    if len(data) < MIN_AUDIO_BYTES:
        raise AudioValidationError("Audio recording is too short. Please speak for at least one second.")
    if len(data) > MAX_AUDIO_BYTES:
        raise AudioValidationError("Audio file exceeds the 25 MB upload limit.")


def preprocess_audio(data: bytes, filename: str) -> PreprocessedAudio:
    """Validate and prepare audio for Whisper transcription.

    Elderly speech often arrives as browser WebM with background noise and a slow pace.
    We pass through the original bytes when conversion tooling is unavailable, but
    normalise metadata and reject unusable uploads early.
    """
    validate_audio(data, filename)
    audio_format = detect_format(filename, data)
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        filename = f"{Path(filename).stem or 'recording'}.{audio_format}"

    notes: list[str] = []
    processed = data

    if audio_format == "wav":
        processed, wav_note = _normalise_wav_header(data)
        if wav_note:
            notes.append(wav_note)

    notes.append(f"format={audio_format}")
    notes.append(f"size_kb={len(processed) // 1024}")

    return PreprocessedAudio(
        data=processed,
        filename=filename,
        format=audio_format,
        original_size=len(data),
        notes=notes,
    )


def _normalise_wav_header(data: bytes) -> tuple[bytes, str | None]:
    """Ensure WAV header is readable; return original bytes if parsing fails."""
    if len(data) < 44 or data[:4] != b"RIFF":
        return data, None

    try:
        _chunk_id, _chunk_size, wave_format = struct.unpack("<4sI4s", data[:12])
        if wave_format != b"WAVE":
            return data, "non_standard_wav_header"
    except struct.error:
        return data, "wav_header_parse_skipped"

    return data, "wav_validated"
