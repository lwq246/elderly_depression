from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    ELEVATED = "elevated"


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ConversationMessage(BaseModel):
    role: MessageRole
    content: str


class TopicCoverage(BaseModel):
    topic_id: str
    label: str
    status: Literal["not_discussed", "partial", "discussed"]


class ConversationStartRequest(BaseModel):
    locale: str = Field(
        default="en-AU",
        description="Locale code for cultural tone, e.g. en-AU, en-SG, or en-GB",
    )


class ConversationStartResponse(BaseModel):
    session_id: str
    locale: str
    greeting: str
    disclaimer: str
    topic_coverage: list[TopicCoverage]


class LocaleOption(BaseModel):
    code: str
    label: str


class ConversationHistoryResponse(BaseModel):
    session_id: str
    messages: list[ConversationMessage]
    turn_count: int
    topic_coverage: list[TopicCoverage]
    ready_for_analysis: bool


class ConversationTurnRequest(BaseModel):
    session_id: str
    message: str


class ConversationTurnResponse(BaseModel):
    session_id: str
    reply: str
    turn_count: int
    ready_for_analysis: bool
    topic_coverage: list[TopicCoverage]


class TranscriptionResponse(BaseModel):
    transcript: str
    language: str
    confidence: str
    text: str = Field(description="Alias for transcript — backward compatibility")

    @classmethod
    def from_result(cls, transcript: str, language: str, confidence: str) -> "TranscriptionResponse":
        return cls(
            transcript=transcript,
            language=language,
            confidence=confidence,
            text=transcript,
        )


class RiskIndicator(BaseModel):
    domain: Literal["emotional", "behavioural", "physical", "elderly_specific"] = "emotional"
    indicator: str
    present: bool = False
    observation: str
    severity: Literal["none", "mild", "moderate", "notable"] = "none"


class TranscriptTopicFinding(BaseModel):
    topic_id: str
    label: str
    concern: bool = False
    evidence: str = ""
    discussed: bool = False


class TranscriptScreening(BaseModel):
    """Conversation screening mapped to Sheila care-home transcript domains."""

    topics: list[TranscriptTopicFinding]
    concern_count: int = Field(ge=0)
    topics_discussed: int = Field(ge=0)
    screen_positive: bool = Field(
        description="True when >= 5 concern domains discussed (Sheila case threshold)",
    )
    suicide_risk_flag: bool
    passive_suicidal_thoughts: bool = False
    active_suicidal_ideation: bool = False
    items_with_evidence: int = Field(ge=0)
    estimate_confidence: Literal["low", "medium", "high"] = "medium"


class RiskAnalysisRequest(BaseModel):
    session_id: str


class RiskAnalysisResponse(BaseModel):
    session_id: str
    screening: TranscriptScreening
    risk_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Derived 0.0–1.0 score for sorting; based on transcript domain concerns",
    )
    risk_level: RiskLevel
    explanation: str
    recommendation: str
    summary: str
    indicators: list[RiskIndicator]
    recommended_actions: list[str]
    disclaimer: str = Field(
        default=(
            "This is a screening tool only — not a medical diagnosis. "
            "A qualified healthcare professional should review these results."
        )
    )


class SessionSummary(BaseModel):
    session_id: str
    turn_count: int
    created_at: str
    has_analysis: bool
    risk_level: RiskLevel | None = None
