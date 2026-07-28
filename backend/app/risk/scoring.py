"""Risk scoring logic for explainable depression risk screening."""

from typing import Literal

from app.conversation.prompts import CONVERSATION_TOPICS
from app.schemas import (
    RiskIndicator,
    RiskLevel,
    TranscriptScreening,
    TranscriptTopicFinding,
)

SCREEN_POSITIVE_THRESHOLD = 5

SEVERITY_WEIGHTS: dict[str, float] = {
    "none": 0.0,
    "mild": 0.25,
    "moderate": 0.55,
    "notable": 0.85,
}

DOMAIN_WEIGHTS: dict[str, float] = {
    "emotional": 1.2,
    "behavioural": 1.0,
    "physical": 0.9,
    "elderly_specific": 1.1,
}

LEVEL_FROM_SCORE: list[tuple[float, RiskLevel]] = [
    (0.65, RiskLevel.ELEVATED),
    (0.35, RiskLevel.MODERATE),
    (0.0, RiskLevel.LOW),
]

EstimateConfidence = Literal["low", "medium", "high"]


def score_to_level(score: float) -> RiskLevel:
    for threshold, level in LEVEL_FROM_SCORE:
        if score >= threshold:
            return level
    return RiskLevel.LOW


def compute_risk_score(indicators: list[RiskIndicator]) -> float:
    if not indicators:
        return 0.0

    weighted_sum = 0.0
    weight_total = 0.0

    for indicator in indicators:
        if not indicator.present:
            continue
        domain_weight = DOMAIN_WEIGHTS.get(indicator.domain, 1.0)
        severity_weight = SEVERITY_WEIGHTS.get(indicator.severity, 0.0)
        weighted_sum += severity_weight * domain_weight
        weight_total += domain_weight

    if weight_total == 0.0:
        return 0.0

    return round(min(weighted_sum / weight_total, 1.0), 2)


def merge_transcript_topics(raw: list[dict] | None) -> list[TranscriptTopicFinding]:
    by_id: dict[str, dict] = {}
    if raw:
        for item in raw:
            topic_id = str(item.get("topic_id", "")).strip()
            if topic_id:
                by_id[topic_id] = item

    findings: list[TranscriptTopicFinding] = []
    for topic in CONVERSATION_TOPICS:
        topic_id = topic["id"]
        raw_item = by_id.get(topic_id, {})
        findings.append(
            TranscriptTopicFinding(
                topic_id=topic_id,
                label=str(raw_item.get("label") or topic["label"]),
                concern=bool(raw_item.get("concern", False)),
                evidence=str(raw_item.get("evidence", "")),
                discussed=bool(raw_item.get("discussed", False)),
            )
        )
    return findings


def _normalise_confidence(raw: str | None, topics_discussed: int, total_topics: int) -> EstimateConfidence:
    if raw in ("low", "medium", "high"):
        return raw
    if total_topics == 0:
        return "low"
    ratio = topics_discussed / total_topics
    if ratio >= 0.6:
        return "high"
    if ratio >= 0.3:
        return "medium"
    return "low"


def build_transcript_screening(
    topics: list[TranscriptTopicFinding],
    *,
    estimate_confidence: str | None = None,
    suicide_override: bool | None = None,
    passive_suicidal_thoughts: bool = False,
    active_suicidal_ideation: bool = False,
) -> TranscriptScreening:
    discussed = [t for t in topics if t.discussed]
    concerns = [t for t in discussed if t.concern]
    concern_count = len(concerns)
    topics_discussed = len(discussed)
    total_topics = len(topics)

    safety = next((t for t in topics if t.topic_id == "safety_check"), None)
    suicide_from_safety = bool(safety and safety.discussed and safety.concern)
    suicide_risk_flag = (
        bool(suicide_override)
        if suicide_override is not None
        else suicide_from_safety or active_suicidal_ideation
    )

    items_with_evidence = sum(1 for t in topics if t.discussed and t.evidence.strip())

    return TranscriptScreening(
        topics=topics,
        concern_count=concern_count,
        topics_discussed=topics_discussed,
        screen_positive=concern_count >= SCREEN_POSITIVE_THRESHOLD,
        suicide_risk_flag=suicide_risk_flag,
        passive_suicidal_thoughts=passive_suicidal_thoughts,
        active_suicidal_ideation=active_suicidal_ideation,
        items_with_evidence=items_with_evidence,
        estimate_confidence=_normalise_confidence(
            estimate_confidence,
            topics_discussed,
            total_topics,
        ),
    )


def derive_risk_from_screening(screening: TranscriptScreening) -> tuple[float, RiskLevel]:
    total_topics = len(screening.topics) or 1
    score = round(screening.concern_count / total_topics, 2)

    if screening.active_suicidal_ideation or screening.suicide_risk_flag:
        return max(score, 0.85), RiskLevel.ELEVATED

    if screening.screen_positive:
        return max(score, 0.65), RiskLevel.ELEVATED

    if screening.concern_count >= 3:
        return max(score, 0.35), RiskLevel.MODERATE

    return score, RiskLevel.LOW
