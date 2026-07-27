"""Hugging Face Inference API chat for Qwen2.5 and similar instruct models."""

from __future__ import annotations

import logging
import re

from huggingface_hub.errors import BadRequestError

from app.config import settings

logger = logging.getLogger(__name__)


def _messages_for_hf(messages: list[dict[str, str]], json_mode: bool) -> list[dict[str, str]]:
    if not json_mode:
        return messages

    json_hint = "Respond ONLY with valid JSON. Do not include markdown fences or extra text."
    adapted = [dict(message) for message in messages]
    if adapted and adapted[-1]["role"] == "user":
        adapted[-1] = {
            "role": "user",
            "content": f"{adapted[-1]['content']}\n\n{json_hint}",
        }
    else:
        adapted.append({"role": "user", "content": json_hint})
    return adapted


def _extract_json(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("```"):
        stripped = re.sub(r"^```(?:json)?\s*", "", stripped)
        stripped = re.sub(r"\s*```$", "", stripped)
    return stripped.strip()


def _build_client():
    from huggingface_hub import InferenceClient

    if not settings.huggingface_token:
        raise RuntimeError(
            "HUGGINGFACE_TOKEN is required. Create one at https://huggingface.co/settings/tokens"
        )

    return InferenceClient(
        model=settings.huggingface_model,
        token=settings.huggingface_token,
        provider=settings.huggingface_provider or "auto",
    )


def _raise_model_help(error: BadRequestError) -> None:
    message = str(error)
    if "model_not_supported" not in message and "not supported by any provider" not in message:
        raise error

    raise RuntimeError(
        f"Model '{settings.huggingface_model}' is not available on your Hugging Face Inference "
        "router account. Check HUGGINGFACE_MODEL in .env, or enable inference providers at "
        "https://huggingface.co/settings/inference-providers"
    ) from error


def chat_complete(
    messages: list[dict[str, str]],
    *,
    temperature: float = 0.7,
    max_tokens: int = 300,
    json_mode: bool = False,
) -> str:
    client = _build_client()
    logger.debug(
        "Calling Hugging Face Inference API for model %s (provider=%s)",
        settings.huggingface_model,
        settings.huggingface_provider,
    )

    try:
        response = client.chat_completion(
            messages=_messages_for_hf(messages, json_mode),
            max_tokens=max_tokens,
            temperature=temperature,
        )
    except BadRequestError as error:
        _raise_model_help(error)
        raise

    content = response.choices[0].message.content or ""
    return _extract_json(content) if json_mode else content.strip()
