"""Conversation memory — step-index flow with one optional follow-up per step."""

from app.conversation.prompts import CONVERSATION_TOPICS

TopicStatus = str  # "not_discussed" | "partial" | "discussed"

MIN_TOPICS_FOR_ANALYSIS = 5
MIN_TURNS_FOR_ANALYSIS = 6


class ConversationMemory:
    """Tracks screening progress: fixed step order, LLM chooses wording per step."""

    def __init__(self) -> None:
        self.step_index: int = 0
        self.follow_up_pending: bool = False

    def next_topic(self) -> str | None:
        if self.step_index >= len(CONVERSATION_TOPICS):
            return None
        return CONVERSATION_TOPICS[self.step_index]["id"]

    def should_stay_on_step(self, answer_sufficient: bool) -> bool:
        """Stay on the current step once if the LLM judged the answer insufficient."""
        if self.step_index >= len(CONVERSATION_TOPICS):
            return False
        if self.follow_up_pending:
            return False
        return not answer_sufficient

    def mark_follow_up_pending(self) -> None:
        self.follow_up_pending = True

    def advance_step(self) -> None:
        self.follow_up_pending = False
        if self.step_index < len(CONVERSATION_TOPICS):
            self.step_index += 1

    def discussed_count(self) -> int:
        return min(self.step_index, len(CONVERSATION_TOPICS))

    def partial_or_discussed_count(self) -> int:
        if self.step_index >= len(CONVERSATION_TOPICS):
            return len(CONVERSATION_TOPICS)
        return self.step_index + 1

    def is_ready_for_analysis(self, turn_count: int) -> bool:
        return (
            self.step_index >= MIN_TOPICS_FOR_ANALYSIS
            or turn_count >= MIN_TURNS_FOR_ANALYSIS
        )

    def to_dict(self) -> dict[str, TopicStatus]:
        covered: dict[str, TopicStatus] = {}
        for index, topic in enumerate(CONVERSATION_TOPICS):
            if index < self.step_index:
                covered[topic["id"]] = "discussed"
            elif index == self.step_index and self.step_index < len(CONVERSATION_TOPICS):
                covered[topic["id"]] = "partial" if self.follow_up_pending else "not_discussed"
            else:
                covered[topic["id"]] = "not_discussed"
        return covered

    @classmethod
    def from_dict(cls, data: dict[str, TopicStatus]) -> "ConversationMemory":
        memory = cls()
        if not data:
            return memory

        for index, topic in enumerate(CONVERSATION_TOPICS):
            status = data.get(topic["id"], "not_discussed")
            if status == "discussed":
                continue
            memory.step_index = index
            memory.follow_up_pending = status == "partial"
            return memory

        memory.step_index = len(CONVERSATION_TOPICS)
        return memory
