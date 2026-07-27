"""Load conversation skills (markdown) for the runtime system prompt."""

from functools import lru_cache
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"
DEFAULT_SKILL = "gds-sheila-conversation"


@lru_cache(maxsize=8)
def load_conversation_skill(name: str = DEFAULT_SKILL) -> str:
    path = CONTENT_DIR / "skills" / name / "SKILL.md"
    if not path.is_file():
        raise FileNotFoundError(f"Conversation skill not found: {path}")
    return path.read_text(encoding="utf-8").strip()


def build_conversation_skill_block(name: str = DEFAULT_SKILL) -> str:
    """Return the active conversation skill for the system prompt."""
    body = load_conversation_skill(name)
    return f"## Conversation skill ({name})\n\n{body}"
