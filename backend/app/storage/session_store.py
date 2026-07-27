from datetime import datetime, timezone
from uuid import uuid4

from app.config import settings
from app.conversation.locale import get_locale_profile
from app.conversation.memory import ConversationMemory
from app.conversation.prompts import build_system_prompt
from app.schemas import (
    ConversationMessage,
    MessageRole,
    RiskAnalysisResponse,
    SessionSummary,
    TopicCoverage,
)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: dict[str, dict] = {}

    def create_session(self, locale: str | None = None) -> str:
        session_locale = get_locale_profile(locale or settings.locale).code
        session_id = str(uuid4())
        self._sessions[session_id] = {
            "locale": session_locale,
            "messages": [
                ConversationMessage(
                    role=MessageRole.SYSTEM,
                    content=build_system_prompt(session_locale),
                ),
            ],
            "memory": ConversationMemory(),
            "turn_count": 0,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "analysis": None,
        }
        return session_id

    def get_session(self, session_id: str) -> dict | None:
        return self._sessions.get(session_id)

    def get_locale(self, session_id: str) -> str:
        session = self._sessions.get(session_id)
        if not session:
            return settings.locale
        return session.get("locale", settings.locale)

    def add_message(self, session_id: str, role: MessageRole, content: str) -> None:
        session = self._sessions[session_id]
        session["messages"].append(ConversationMessage(role=role, content=content))
        if role == MessageRole.USER:
            session["turn_count"] += 1

    def get_messages(self, session_id: str) -> list[ConversationMessage]:
        return self._sessions[session_id]["messages"]

    def get_memory(self, session_id: str) -> ConversationMemory:
        return self._sessions[session_id]["memory"]

    def get_topic_coverage(self, session_id: str) -> list[TopicCoverage]:
        from app.conversation.prompts import CONVERSATION_TOPICS

        memory = self.get_memory(session_id)
        covered = memory.to_dict()
        return [
            TopicCoverage(
                topic_id=topic["id"],
                label=topic["label"],
                status=covered[topic["id"]],
            )
            for topic in CONVERSATION_TOPICS
        ]

    def set_analysis(self, session_id: str, analysis: RiskAnalysisResponse) -> None:
        self._sessions[session_id]["analysis"] = analysis

    def get_analysis(self, session_id: str) -> RiskAnalysisResponse | None:
        return self._sessions[session_id].get("analysis")

    def list_sessions(self) -> list[SessionSummary]:
        summaries: list[SessionSummary] = []
        for session_id, data in self._sessions.items():
            analysis = data.get("analysis")
            summaries.append(
                SessionSummary(
                    session_id=session_id,
                    turn_count=data["turn_count"],
                    created_at=data["created_at"],
                    has_analysis=analysis is not None,
                    risk_level=analysis.risk_level if analysis else None,
                )
            )
        return sorted(summaries, key=lambda s: s.created_at, reverse=True)


session_store = SessionStore()
