import json
import logging

from app.config import settings
from app.schemas import ConversationMessage, MessageRole
from app.conversation.context import trim_messages_for_llm
from app.conversation.errors import ConversationError
from app.conversation.prompts import build_memory_context, build_system_prompt
from app.llm.router import chat_complete, provider_label
from app.storage.session_store import session_store

logger = logging.getLogger(__name__)


def _messages_for_api(
    messages: list[ConversationMessage],
    memory_context: str,
    locale: str,
) -> list[dict]:
    system_content = f"{build_system_prompt(locale)}\n\n{memory_context}"
    api_messages: list[dict] = []
    for message in messages:
        if message.role == MessageRole.SYSTEM:
            api_messages.append({"role": "system", "content": system_content})
        else:
            api_messages.append({"role": message.role.value, "content": message.content})
    return api_messages


def _parse_turn_response(raw: str | None) -> tuple[str | None, bool]:
    if not raw:
        return None, True

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("LLM returned non-JSON conversation response; advancing step")
        return raw.strip() or None, True

    reply = (data.get("reply") or "").strip()
    sufficient = data.get("answer_sufficient")
    if sufficient is None:
        logger.warning("LLM JSON missing answer_sufficient; advancing step")
        return reply or None, True

    return reply or None, bool(sufficient)


class ConversationService:
    def generate_reply(self, session_id: str, user_message: str) -> tuple[str, int, bool]:
        session_store.add_message(session_id, MessageRole.USER, user_message)

        session = session_store.get_session(session_id)
        memory = session_store.get_memory(session_id)
        turn_count = session["turn_count"]
        next_topic = memory.next_topic()
        memory_context = build_memory_context(memory.to_dict(), next_topic)

        try:
            messages = trim_messages_for_llm(
                session_store.get_messages(session_id),
                max_turn_pairs=settings.max_context_turn_pairs,
            )
            raw = chat_complete(
                _messages_for_api(
                    messages,
                    memory_context,
                    session_store.get_locale(session_id),
                ),
                temperature=0.7,
                max_tokens=400,
                json_mode=True,
            )
            if not raw:
                raise ConversationError("LLM is not configured or returned no response")

            reply, answer_sufficient = _parse_turn_response(raw)
            if not reply:
                raise ConversationError("LLM returned an empty reply")
        except ConversationError:
            raise
        except Exception as exc:
            logger.exception("%s conversation call failed", provider_label())
            raise ConversationError("Conversation LLM request failed") from exc

        session_store.add_message(session_id, MessageRole.ASSISTANT, reply)
        if memory.should_stay_on_step(answer_sufficient):
            memory.mark_follow_up_pending()
        else:
            memory.advance_step()
        ready = memory.is_ready_for_analysis(turn_count)
        return reply, turn_count, ready


conversation_service = ConversationService()
