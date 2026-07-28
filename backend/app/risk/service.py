import json
import logging

from app.schemas import (
    MessageRole,
    RiskAnalysisResponse,
    RiskIndicator,
    RiskLevel,
)
from app.llm.router import chat_complete, provider_label
from app.risk.errors import RiskAnalysisError
from app.risk.prompts import ANALYSIS_SYSTEM_PROMPT, ANALYSIS_USER_TEMPLATE
from app.risk.scoring import (
    build_transcript_screening,
    derive_risk_from_screening,
    merge_transcript_topics,
)
from app.storage.session_store import session_store

logger = logging.getLogger(__name__)

RECOMMENDATION_TEXT: dict[str, str] = {
    "none": "Monitor and follow up within one week.",
    "check_in": "Schedule a friendly check-in within one week.",
    "visit_soon": "Nurse or clinician review recommended within 48 hours.",
    "urgent": "Urgent: speak with the resident immediately and follow suicide-risk protocol.",
}


class RiskAnalysisService:
    def analyse(self, session_id: str) -> RiskAnalysisResponse:
        conversation_text = self._format_conversation(session_id)

        try:
            reply = chat_complete(
                [
                    {"role": "system", "content": ANALYSIS_SYSTEM_PROMPT},
                    {
                        "role": "user",
                        "content": ANALYSIS_USER_TEMPLATE.format(conversation=conversation_text),
                    },
                ],
                temperature=0.2,
                max_tokens=3000,
                json_mode=True,
            )
            if not reply:
                raise RiskAnalysisError("LLM is not configured or returned no response")

            data = json.loads(reply)
            return self._build_response(session_id, data)
        except RiskAnalysisError:
            raise
        except json.JSONDecodeError as exc:
            logger.exception("%s risk analysis returned invalid JSON", provider_label())
            raise RiskAnalysisError("Risk analysis LLM returned invalid JSON") from exc
        except Exception as exc:
            logger.exception("%s risk analysis failed", provider_label())
            raise RiskAnalysisError("Risk analysis LLM request failed") from exc

    def _format_conversation(self, session_id: str) -> str:
        messages = session_store.get_messages(session_id)
        return "\n".join(
            f"{m.role.value.upper()}: {m.content}"
            for m in messages
            if m.role != MessageRole.SYSTEM
        )

    def _parse_indicators(self, data: dict) -> list[RiskIndicator]:
        return [
            RiskIndicator(
                domain=ind.get("domain", "emotional"),
                indicator=ind.get("indicator", ind.get("category", "Unknown")),
                present=bool(ind.get("present", ind.get("severity", "none") != "none")),
                observation=ind.get("observation", ""),
                severity=ind.get("severity", "none"),
            )
            for ind in data.get("indicators", [])
        ]

    def _resolve_recommendation(self, data: dict, level: RiskLevel, suicide: bool) -> tuple[str, list[str]]:
        raw = str(data.get("recommendation", "")).strip().lower()
        if suicide or raw == "urgent":
            text = RECOMMENDATION_TEXT["urgent"]
            return text, [text, "Alert on-duty care staff and document the conversation."]
        if raw in RECOMMENDATION_TEXT:
            text = RECOMMENDATION_TEXT[raw]
            actions = [text]
            if raw in ("visit_soon",) or level == RiskLevel.ELEVATED:
                actions.append("Continue conversation-based screening and schedule clinician review.")
            return text, actions

        actions = data.get("recommended_actions") or []
        if actions:
            return str(actions[0]), [str(action) for action in actions]

        if level == RiskLevel.ELEVATED:
            text = RECOMMENDATION_TEXT["visit_soon"]
            return text, [text, "Continue conversation-based screening and schedule clinician review."]
        if level == RiskLevel.MODERATE:
            text = RECOMMENDATION_TEXT["check_in"]
            return text, [text]
        text = RECOMMENDATION_TEXT["none"]
        return text, [text]

    def _build_response(self, session_id: str, data: dict) -> RiskAnalysisResponse:
        indicators = self._parse_indicators(data)
        topics = merge_transcript_topics(data.get("transcript_topics"))

        screening = build_transcript_screening(
            topics,
            estimate_confidence=data.get("estimate_confidence"),
            suicide_override=bool(data.get("suicide_risk_flag")),
            passive_suicidal_thoughts=bool(data.get("passive_suicidal_thoughts")),
            active_suicidal_ideation=bool(data.get("active_suicidal_ideation")),
        )

        score, level = derive_risk_from_screening(screening)

        recommendation, actions = self._resolve_recommendation(
            data,
            level,
            screening.suicide_risk_flag,
        )
        explanation = data.get("explanation") or data.get("summary", "Analysis completed.")

        result = RiskAnalysisResponse(
            session_id=session_id,
            screening=screening,
            risk_score=score,
            risk_level=level,
            explanation=explanation,
            recommendation=recommendation,
            summary=explanation,
            indicators=indicators,
            recommended_actions=actions,
        )
        session_store.set_analysis(session_id, result)
        return result


risk_analysis_service = RiskAnalysisService()
