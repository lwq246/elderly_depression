"""Context window management for conversation LLM calls."""

from app.schemas import ConversationMessage, MessageRole


def trim_messages_for_llm(
    messages: list[ConversationMessage],
    *,
    max_turn_pairs: int = 8,
) -> list[ConversationMessage]:
    """Keep the system message plus the most recent user/assistant turns."""
    system_messages = [m for m in messages if m.role == MessageRole.SYSTEM]
    dialogue = [m for m in messages if m.role != MessageRole.SYSTEM]

    if max_turn_pairs <= 0 or len(dialogue) <= max_turn_pairs * 2:
        return system_messages + dialogue

    return system_messages + dialogue[-(max_turn_pairs * 2) :]
