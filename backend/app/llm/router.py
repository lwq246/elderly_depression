"""Unified chat completion across OpenRouter, OpenAI, and Hugging Face."""

from __future__ import annotations

import logging

from app.config import settings
from app.llm.openai_client import get_openai_chat_client

logger = logging.getLogger(__name__)


def chat_complete(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.7,
    max_tokens: int = 300,
    json_mode: bool = False,
) -> str | None:
    if settings.uses_huggingface:
        from app.llm.huggingface import chat_complete as hf_chat_complete

        return hf_chat_complete(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
            json_mode=json_mode,
        )

    client = get_openai_chat_client()
    if not client:
        return None

    kwargs: dict = {
        "model": settings.chat_model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    return response.choices[0].message.content or ""


def provider_label() -> str:
    if settings.uses_huggingface:
        return "Hugging Face Inference API"
    if settings.uses_openrouter:
        return "OpenRouter"
    return "OpenAI"
