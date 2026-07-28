"""Load conversation skills (markdown) for the runtime system prompt."""

from functools import lru_cache
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"
DEFAULT_SKILL = "sheila-conversation"
DEFAULT_LOCALE = "en-AU"


def _skill_dir(name: str) -> Path:
    return CONTENT_DIR / "skills" / name


def _skill_path(name: str) -> Path:
    return _skill_dir(name) / "SKILL.md"


@lru_cache(maxsize=16)
def load_conversation_skill(name: str = DEFAULT_SKILL) -> str:
    path = _skill_path(name)
    if not path.is_file():
        raise FileNotFoundError(f"Conversation skill not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def culture_skill_name(locale: str) -> str:
    return f"culture-{locale.strip()}"


@lru_cache(maxsize=16)
def load_culture_skill(locale: str) -> str:
    path = _skill_path(culture_skill_name(locale))
    if path.is_file():
        return path.read_text(encoding="utf-8").strip()

    fallback = _skill_path(culture_skill_name(DEFAULT_LOCALE))
    if fallback.is_file():
        return fallback.read_text(encoding="utf-8").strip()

    raise FileNotFoundError(f"Culture skill not found for locale: {locale}")


@lru_cache(maxsize=16)
def load_culture_greeting(locale: str) -> str:
    """Session opener shown to the resident — from culture skill folder."""
    for skill_name in (culture_skill_name(locale), culture_skill_name(DEFAULT_LOCALE)):
        path = _skill_dir(skill_name) / "greeting.txt"
        if path.is_file():
            text = path.read_text(encoding="utf-8").strip()
            if text:
                return text

    raise FileNotFoundError(f"Culture greeting not found for locale: {locale}")


def build_conversation_skill_block(name: str = DEFAULT_SKILL) -> str:
    """Return the active conversation skill for the system prompt."""
    body = load_conversation_skill(name)
    return f"## Conversation skill ({name})\n\n{body}"


def build_culture_skill_block(locale: str) -> str:
    """Return the locale culture skill for the system prompt."""
    body = load_culture_skill(locale)
    return f"## Cultural adaptation ({locale})\n\n{body}"
