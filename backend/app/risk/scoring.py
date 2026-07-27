"""Risk scoring logic for explainable depression risk screening."""

from typing import Literal

from app.schemas import (
    GdsItemEstimate,
    InstrumentScreening,
    Phq9ItemEstimate,
    RiskIndicator,
    RiskLevel,
)

PHQ9_LABELS: dict[int, str] = {
    1: "Little interest or pleasure in doing things",
    2: "Feeling down, depressed, or hopeless",
    3: "Trouble falling or staying asleep, or sleeping too much",
    4: "Feeling tired or having little energy",
    5: "Poor appetite or overeating",
    6: "Feeling bad about yourself — or that you are a failure",
    7: "Trouble concentrating on things",
    8: "Moving or speaking slowly, or being fidgety or restless",
    9: "Thoughts of being better off dead, or of hurting yourself",
}

GDS15_LABELS: dict[int, str] = {
    1: "Basically satisfied with life",
    2: "Dropped many activities and interests",
    3: "Life is empty",
    4: "Often get bored",
    5: "In good spirits most of the time",
    6: "Afraid something bad is going to happen",
    7: "Feel happy most of the time",
    8: "Often feel helpless",
    9: "Prefer to stay at home rather than going out",
    10: "More memory problems than most",
    11: "Wonderful to be alive now",
    12: "Feel worthless",
    13: "Feel full of energy",
    14: "Situation is hopeless",
    15: "Most people are better off than you are",
}

PHQ9_BANDS: list[tuple[int, str]] = [
    (20, "severe"),
    (15, "moderately_severe"),
    (10, "moderate"),
    (5, "mild"),
    (0, "minimal"),
]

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
Phq9SeverityBand = Literal["minimal", "mild", "moderate", "moderately_severe", "severe"]


def phq9_severity_band(total: int) -> Phq9SeverityBand:
    for threshold, band in PHQ9_BANDS:
        if total >= threshold:
            return band  # type: ignore[return-value]
    return "minimal"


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


def merge_phq9_items(raw: list[dict] | None) -> list[Phq9ItemEstimate]:
    by_item: dict[int, dict] = {}
    if raw:
        for item in raw:
            try:
                number = int(item.get("item", 0))
            except (TypeError, ValueError):
                continue
            if 1 <= number <= 9:
                by_item[number] = item

    return [
        Phq9ItemEstimate(
            item=number,
            label=str(by_item.get(number, {}).get("label") or PHQ9_LABELS[number]),
            score=min(3, max(0, int(by_item.get(number, {}).get("score", 0)))),
            evidence=str(by_item.get(number, {}).get("evidence", "")),
            discussed=bool(by_item.get(number, {}).get("discussed", False)),
        )
        for number in range(1, 10)
    ]


def merge_gds_items(raw: list[dict] | None) -> list[GdsItemEstimate]:
    by_item: dict[int, dict] = {}
    if raw:
        for item in raw:
            try:
                number = int(item.get("item", 0))
            except (TypeError, ValueError):
                continue
            if 1 <= number <= 15:
                by_item[number] = item

    return [
        GdsItemEstimate(
            item=number,
            label=str(by_item.get(number, {}).get("label") or GDS15_LABELS[number]),
            concern=bool(by_item.get(number, {}).get("concern", False)),
            evidence=str(by_item.get(number, {}).get("evidence", "")),
            discussed=bool(by_item.get(number, {}).get("discussed", False)),
        )
        for number in range(1, 16)
    ]


def _normalise_confidence(raw: str | None, items_with_evidence: int) -> EstimateConfidence:
    if raw in ("low", "medium", "high"):
        return raw
    ratio = items_with_evidence / 24
    if ratio >= 0.6:
        return "high"
    if ratio >= 0.3:
        return "medium"
    return "low"


def build_instrument_screening(
    phq9_items: list[Phq9ItemEstimate],
    gds_items: list[GdsItemEstimate],
    *,
    estimate_confidence: str | None = None,
    suicide_override: bool | None = None,
) -> InstrumentScreening:
    gds15_total = sum(1 for item in gds_items if item.concern and item.discussed)
    phq9_total = sum(item.score for item in phq9_items if item.discussed)
    phq9_item_9 = next(item for item in phq9_items if item.item == 9)
    suicide_risk_flag = (
        bool(suicide_override)
        if suicide_override is not None
        else phq9_item_9.discussed and phq9_item_9.score >= 1
    )
    items_with_evidence = sum(1 for item in phq9_items if item.discussed) + sum(
        1 for item in gds_items if item.discussed
    )

    return InstrumentScreening(
        gds15_total=gds15_total,
        gds15_screen_positive=gds15_total >= 5,
        phq9_total=phq9_total,
        phq9_screen_positive=phq9_total >= 10,
        phq9_severity_band=phq9_severity_band(phq9_total),
        suicide_risk_flag=suicide_risk_flag,
        phq9_items=phq9_items,
        gds_items=gds_items,
        items_with_evidence=items_with_evidence,
        estimate_confidence=_normalise_confidence(estimate_confidence, items_with_evidence),
    )


def derive_risk_from_screening(screening: InstrumentScreening) -> tuple[float, RiskLevel]:
    gds_norm = screening.gds15_total / 15
    phq_norm = screening.phq9_total / 27
    score = round(max(gds_norm, phq_norm), 2)

    if screening.suicide_risk_flag:
        return max(score, 0.85), RiskLevel.ELEVATED

    if screening.gds15_screen_positive or screening.phq9_screen_positive:
        return max(score, 0.65), RiskLevel.ELEVATED

    if screening.gds15_total >= 3 or screening.phq9_total >= 5:
        return max(score, 0.35), RiskLevel.MODERATE

    return score, RiskLevel.LOW
