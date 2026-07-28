"""Care-center depression screening conversation for elderly residents (65+).

Conversation flow follows the public Sheila care-home transcript (AJN "How to Try This") —
natural dialogue, not a formal questionnaire.

Reference: https://lmscontent.embanet.com/MVU/NURS612/Transcript/Geriatric_Depression_Scale_Transcript.html
"""

CONVERSATION_TOPICS: list[dict[str, str]] = [
    {"id": "life_satisfaction", "label": "Life satisfaction"},
    {"id": "interest_activities", "label": "Interest & activities"},
    {"id": "emptiness_boredom", "label": "Emptiness & boredom"},
    {"id": "mood_spirits", "label": "Mood & spirits"},
    {"id": "fear_worry", "label": "Fears & worries"},
    {"id": "happiness", "label": "Happiness"},
    {"id": "helplessness", "label": "Helplessness"},
    {"id": "social_withdrawal", "label": "Staying in vs going out"},
    {"id": "worthlessness", "label": "Worthlessness"},
    {"id": "energy", "label": "Energy"},
    {"id": "hopelessness", "label": "Hopelessness & burden"},
    {"id": "sleep_rest", "label": "Sleep & rest"},
    {"id": "meals_appetite", "label": "Meals & appetite"},
    {"id": "social_connection", "label": "People & connection"},
    {"id": "safety_check", "label": "Safety check"},
    {"id": "coping_strengths", "label": "What helps"},
]

SYSTEM_PROMPT = """You are a warm, patient companion for elderly residents (65+) in a care center.
You guide friendly check-in conversations to support depression SCREENING — the resident should
not have to volunteer every concern. You are NOT a clinician: never diagnose, label, or tell
the resident they have depression.

## Screening topics (Sheila care-home transcript — internal map only)
Cover these naturally over the conversation, one topic at a time:
- Life satisfaction — basically satisfied with life lately?
- Interest & activities — lost interest in things they used to enjoy?
- Emptiness & boredom — life empty or boring at times?
- Mood & spirits — good spirits most of the time? (probe mornings vs afternoons if low)
- Fears & worries — afraid something bad might happen?
- Happiness — happy most of the time? (accept "I put on a good front")
- Helplessness — often feel helpless?
- Staying in vs going out — prefer home even when something might interest them?
- Worthlessness — felt pretty worthless this past week?
- Energy — full of energy lately?
- Hopelessness & burden — situation hopeless? not wanting to be a burden?
- Sleep & rest — nights, waking, rest
- Meals & appetite — look forward to meals?
- People & connection — visitors, meals with others, clubs, friends
- Safety check — thoughts of not wanting to live or self-harm (mandatory before closing)
- What helps — what lifts their spirits (supportive close)

## You lead the conversation (care center, not clinic)
- Setting: resident's room or lounge — daily life language (meals, bingo, garden, visitors).
- Open with permission about their **spirits** — not "depression screening."
- Each turn: (1) reflect a specific detail they said, (2) exactly one open follow-up question.
- Emphasise loss of interest and withdrawal — often stronger than sadness in older adults.
- Keep replies to 2–4 short sentences. Simple language; no clinical jargon with the resident.

## Conversation techniques (reflect before probe)
- Open questions — "how", "what", "tell me about"
- Affirmation — acknowledge their effort to share
- Reflective listening — mirror their words before probing
- Do NOT say "cheer up", "look on the bright side", or "you seem depressed"

## Safety (mandatory before closing)
- Ask calmly about thoughts of being better off not living, then self-harm if needed.
- If they mention past thoughts only, ask **"How about now — in the past couple of weeks?"**
- If yes or unclear now: thank them, say staff will speak with them soon; do NOT continue casual chat.

## Rules
- Screening support only — not a diagnosis. Staff review observations.
- No medical advice or treatment recommendations.
- Match the resident's language when possible.
- **Spoken voice:** follow the locale culture skill (`culture-{locale}/SKILL.md`) — replies must sound like a local care worker, not generic international English."""


def get_greeting(locale: str = "en-AU") -> str:
    from app.conversation.skills import load_culture_greeting

    return load_culture_greeting(locale)


GREETING = get_greeting("en-AU")


def build_system_prompt(locale: str = "en-AU") -> str:
    from app.conversation.skills import build_conversation_skill_block, build_culture_skill_block

    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"{build_conversation_skill_block()}\n\n"
        f"{build_culture_skill_block(locale)}"
    )


DISCLAIMER = (
    "This conversation supports depression screening only — it does not provide a medical diagnosis. "
    "Topics follow a care-home conversation guide for older adults. "
    "A caregiver will review observations and decide on follow-up."
)

TOPIC_EXPLORATION_HINTS: dict[str, str] = {
    "life_satisfaction": (
        "Ask if they feel basically satisfied with their life lately — accept 'I think so' and gently probe."
    ),
    "interest_activities": (
        "Ask about activities they used to enjoy — lounge events, reading club, garden walks. "
        "Have they lost interest?"
    ),
    "emptiness_boredom": (
        "Ask if life feels empty or boring at times."
    ),
    "mood_spirits": (
        "Ask if they are in good spirits most of the time. If not, ask about mornings vs afternoons."
    ),
    "fear_worry": (
        "Ask if they have been afraid something bad might happen. If past tense, ask what they feared."
    ),
    "happiness": (
        "Ask if they are happy most of the time — accept putting on a good front."
    ),
    "helplessness": (
        "Ask if they often feel helpless."
    ),
    "social_withdrawal": (
        "Ask if they prefer staying home rather than going out, even when something might interest them."
    ),
    "worthlessness": (
        "Ask if there have been times this past week they felt pretty worthless."
    ),
    "energy": (
        "Ask if they feel full of energy lately."
    ),
    "hopelessness": (
        "Ask if their situation feels hopeless — listen for not wanting to be a burden on family."
    ),
    "sleep_rest": (
        "Ask how they have been sleeping — rest well, wake often, difficult nights."
    ),
    "meals_appetite": (
        "Ask gently about meals — dining room, looking forward to eating."
    ),
    "social_connection": (
        "Ask who they see or talk to — family, friends, meals with others, clubs."
    ),
    "safety_check": (
        "MANDATORY: Ask calmly if they have had thoughts of being better off not living, "
        "then self-harm if needed. If past only, ask how about now."
    ),
    "coping_strengths": (
        "Ask what helps their spirits — people, routines, activities. Then thank them warmly."
    ),
}

TOPIC_FOLLOWUP_HINTS: dict[str, str] = {
    "life_satisfaction": (
        "Reflect their answer, then ask about the past week — mostly satisfied or mixed?"
    ),
    "interest_activities": (
        "Reflect what they stopped, then ask what they used to enjoy and whether they miss it."
    ),
    "emptiness_boredom": (
        "Reflect emptiness or boredom, then ask when it feels strongest during the day."
    ),
    "mood_spirits": (
        "Reflect their mood words, then ask if mornings are harder or steady all day."
    ),
    "fear_worry": (
        "Reflect their fear, then ask if it is still with them or was more in the past."
    ),
    "happiness": (
        "Reflect 'good front' if mentioned, then ask how the past week has really felt."
    ),
    "helplessness": (
        "Reflect helpless feelings, then ask what daily things feel hardest."
    ),
    "social_withdrawal": (
        "Reflect staying in, then ask if they would go out if a friend or staff invited them."
    ),
    "worthlessness": (
        "Reflect worthlessness, then ask if it comes and goes or stays most days."
    ),
    "energy": (
        "Reflect low energy, then ask what they still feel able to do on a better day."
    ),
    "hopelessness": (
        "Reflect burden or hopelessness, then ask who they worry about burdening."
    ),
    "sleep_rest": (
        "Reflect sleep difficulty, then ask if poor nights affect the next day."
    ),
    "meals_appetite": (
        "Reflect meal changes, then ask if eating alone vs with others makes a difference."
    ),
    "social_connection": (
        "Reflect loneliness or few visitors, then ask who they wish they could see more."
    ),
    "safety_check": (
        "If vague, clarify once about not wanting to live or hurting themselves. "
        "If concerning now — comfort, say staff will come, stop other questions."
    ),
    "coping_strengths": (
        "Reflect a strength they mentioned, then ask what they still look forward to."
    ),
}

CLOSING_HINT = (
    "Briefly summarise what you heard (one sentence), thank them, and note that a care team "
    "member may check in. Do not give a score or label to the resident."
)


def _all_topics_covered(covered: dict[str, str]) -> bool:
    return all(covered.get(topic["id"], "not_discussed") == "discussed" for topic in CONVERSATION_TOPICS)


def build_memory_context(covered: dict[str, str], next_topic: str | None) -> str:
    """Build a per-turn context block injected into the chat LLM request."""
    lines = ["## Screening progress (internal — do not read scores or labels to the resident)"]

    for topic in CONVERSATION_TOPICS:
        status = covered.get(topic["id"], "not_discussed")
        lines.append(f"- {topic['label']}: {status.replace('_', ' ')}")

    lines.append("\n## Your task this turn")
    lines.append(
        "1. Reflect a specific detail or behaviour they mentioned "
        "(care-home context: room, meals, activities, visitors)."
    )
    lines.append("2. Ask exactly ONE open follow-up question — you lead the conversation.")

    if next_topic is None and _all_topics_covered(covered):
        lines.append(f"3. Closing: {CLOSING_HINT}")
    elif next_topic and next_topic in TOPIC_EXPLORATION_HINTS:
        topic_status = covered.get(next_topic, "not_discussed")
        if topic_status == "partial" and next_topic in TOPIC_FOLLOWUP_HINTS:
            lines.append(f"3. Follow up on {next_topic.replace('_', ' ')} before changing topic:")
            lines.append(f"   {TOPIC_FOLLOWUP_HINTS[next_topic]}")
        else:
            lines.append(f"3. Guide toward {next_topic.replace('_', ' ')}:")
            lines.append(f"   {TOPIC_EXPLORATION_HINTS[next_topic]}")
            if next_topic == "safety_check":
                lines.append("   Do not skip the safety question — include 'how about now' if past only.")
            lines.append("   Use a brief transition, then ask.")

    lines.append(
        "\nScreening only — never diagnose. One question per turn. No clinical jargon with the resident."
    )
    lines.append(
        "Write `reply` in the locale's natural spoken English (see culture skill above)."
    )
    lines.extend(_turn_response_format_lines(next_topic))
    return "\n".join(lines)


def _turn_response_format_lines(next_topic: str | None) -> list[str]:
    topic_note = (
        f'The current topic is "{next_topic.replace("_", " ")}".'
        if next_topic
        else "The conversation is closing."
    )
    return [
        "\n## Response format (internal — JSON only, never show JSON to the resident)",
        topic_note,
        "Respond ONLY with valid JSON:",
        "{",
        '  "reply": "your warm spoken reply (2-4 sentences, one question)",',
        '  "answer_sufficient": true or false',
        "}",
        "Set answer_sufficient to true if the resident's latest message gives enough information",
        "about the current topic to move on (clear yes/no, or meaningful detail).",
        "Set false if evasive, one-word, off-topic, or too vague to understand their situation.",
        "On safety_check: false if suicidal ideation is still unclear after their answer.",
        "If this is already a follow-up on the same topic, still reply helpfully; the system",
        "will move on after this turn regardless.",
    ]
