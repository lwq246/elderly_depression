from fastapi import APIRouter, File, HTTPException, UploadFile

from app.schemas import (
    ConversationHistoryResponse,
    ConversationStartRequest,
    ConversationStartResponse,
    ConversationTurnRequest,
    ConversationTurnResponse,
    LocaleOption,
    MessageRole,
    RiskAnalysisRequest,
    RiskAnalysisResponse,
    SessionSummary,
    TranscriptionResponse,
)
from app.conversation import ConversationError, conversation_service
from app.conversation.locale import get_locale_profile, list_locale_options
from app.conversation.prompts import get_greeting
from app.risk import RiskAnalysisError, risk_analysis_service
from app.speech import AudioValidationError, speech_service
from app.storage import DISCLAIMER, session_store

router = APIRouter(prefix="/api/v1")


@router.get("/locales", response_model=list[LocaleOption])
def list_locales() -> list[LocaleOption]:
    return [LocaleOption(**option) for option in list_locale_options()]


@router.post("/conversation/start", response_model=ConversationStartResponse)
def start_conversation(
    request: ConversationStartRequest = ConversationStartRequest(),
) -> ConversationStartResponse:
    locale = get_locale_profile(request.locale).code
    session_id = session_store.create_session(locale)
    return ConversationStartResponse(
        session_id=session_id,
        locale=locale,
        greeting=get_greeting(locale),
        disclaimer=DISCLAIMER,
        topic_coverage=session_store.get_topic_coverage(session_id),
    )


@router.post("/conversation/turn", response_model=ConversationTurnResponse)
def conversation_turn(request: ConversationTurnRequest) -> ConversationTurnResponse:
    if not session_store.get_session(request.session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        reply, turn_count, ready = conversation_service.generate_reply(
            request.session_id, request.message
        )
    except ConversationError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return ConversationTurnResponse(
        session_id=request.session_id,
        reply=reply,
        turn_count=turn_count,
        ready_for_analysis=ready,
        topic_coverage=session_store.get_topic_coverage(request.session_id),
    )


@router.get("/conversation/{session_id}", response_model=ConversationHistoryResponse)
def get_conversation_history(session_id: str) -> ConversationHistoryResponse:
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    memory = session_store.get_memory(session_id)
    messages = [m for m in session_store.get_messages(session_id) if m.role != MessageRole.SYSTEM]

    return ConversationHistoryResponse(
        session_id=session_id,
        messages=messages,
        turn_count=session["turn_count"],
        topic_coverage=session_store.get_topic_coverage(session_id),
        ready_for_analysis=memory.is_ready_for_analysis(session["turn_count"]),
    )


@router.post("/speech/transcribe", response_model=TranscriptionResponse)
async def transcribe_speech(audio: UploadFile = File(...)) -> TranscriptionResponse:
    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Empty audio file")

    try:
        result = speech_service.transcribe(audio_bytes, audio.filename or "audio.webm")
    except AudioValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Transcription failed: {exc}") from exc

    return TranscriptionResponse.from_result(
        transcript=result.transcript,
        language=result.language,
        confidence=result.confidence,
    )


@router.post("/risk/analyse", response_model=RiskAnalysisResponse)
def analyse_risk(request: RiskAnalysisRequest) -> RiskAnalysisResponse:
    session = session_store.get_session(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session["turn_count"] < 1:
        raise HTTPException(status_code=400, detail="Not enough conversation data for analysis")

    try:
        return risk_analysis_service.analyse(request.session_id)
    except RiskAnalysisError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@router.get("/risk/{session_id}", response_model=RiskAnalysisResponse)
def get_risk_analysis(session_id: str) -> RiskAnalysisResponse:
    analysis = session_store.get_analysis(session_id)
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found for this session")
    return analysis


@router.get("/sessions", response_model=list[SessionSummary])
def list_sessions() -> list[SessionSummary]:
    return session_store.list_sessions()
