from openai import OpenAI

from app.config import settings


def get_openai_chat_client() -> OpenAI | None:
    """OpenAI-compatible client for cloud chat models (OpenRouter / OpenAI)."""
    if settings.uses_huggingface:
        return None
    if not settings.api_key:
        return None

    kwargs: dict = {"api_key": settings.api_key}
    if settings.uses_openrouter:
        kwargs["base_url"] = settings.openrouter_base_url
        kwargs["default_headers"] = {
            "HTTP-Referer": "http://localhost:5173",
            "X-Title": "Elderly Wellbeing Screening",
        }

    return OpenAI(**kwargs)


def get_transcription_client() -> OpenAI | None:
    """Whisper STT via OpenRouter or OpenAI (independent of chat LLM provider)."""
    if not settings.api_key:
        return None

    kwargs: dict = {"api_key": settings.api_key}
    if settings.uses_openrouter or settings.api_key.startswith("sk-or-"):
        kwargs["base_url"] = settings.openrouter_base_url
        kwargs["default_headers"] = {
            "HTTP-Referer": "http://localhost:5173",
            "X-Title": "Elderly Wellbeing Screening",
        }

    return OpenAI(**kwargs)


def get_llm_client() -> OpenAI | None:
    """Backward-compatible alias for transcription and legacy callers."""
    return get_transcription_client()
