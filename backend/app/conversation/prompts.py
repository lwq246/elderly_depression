"""Care-center depression screening conversation template for elderly residents (65+).

Conversation domains are informed by validated screening instruments — rephrased for
daily care-home dialogue, not administered as formal questionnaires.

References (primary sources):
- GDS-15: Yesavage et al.; public domain — https://web.stanford.edu/~yesavage/GDS.html
  Questions PDF: https://geriatrictoolkit.missouri.edu/cog/GDS_SHORT_FORM.PDF
  Score >= 5 suggests depression (screening only).
- PHQ-9: Kroenke et al.; public domain — https://www.phqscreeners.com/
  Manual: https://www.uab.edu/medicine/pcp-sci/images/SCIMS/PHQ-9_Instruction_Manual.pdf
  Score >= 10 suggests further assessment; Item 9 = suicide ideation.
- Late-life depression presentation: https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/
- Conversation technique (MI/OARS): https://www.thesupportivecare.com/blog/how-to-use-motivational-interviewing-with-senior-residents
- Caregiver communication: https://www.aarp.org/caregiving/medical/depression-caregiver/
"""

# Each topic maps to GDS-15 and/or PHQ-9 items (screening domains — not verbatim questionnaire items).
CONVERSATION_TOPICS: list[dict[str, str]] = [
    {
        "id": "mood_spirits",
        "label": "Mood & spirits",
        "instruments": "GDS #5, #7; PHQ-9 #2 (PHQ-2)",
    },
    {
        "id": "interest_activities",
        "label": "Interest & activities",
        "instruments": "GDS #2, #4; PHQ-9 #1",
    },
    {
        "id": "energy_routine",
        "label": "Energy & daily routine",
        "instruments": "GDS #13; PHQ-9 #4",
    },
    {
        "id": "meals_appetite",
        "label": "Meals & appetite",
        "instruments": "PHQ-9 #5 (secondary in elderly per GDS design)",
    },
    {
        "id": "sleep_rest",
        "label": "Sleep & rest",
        "instruments": "PHQ-9 #3",
    },
    {
        "id": "social_connection",
        "label": "Social contact & loneliness",
        "instruments": "GDS #9; social withdrawal (late-life depression)",
    },
    {
        "id": "emotional_distress",
        "label": "Worries, hope & worth",
        "instruments": "GDS #1, #3, #8, #12, #14, #15; PHQ-9 #6",
    },
    {
        "id": "safety_check",
        "label": "Safety check",
        "instruments": "PHQ-9 #9 (mandatory)",
    },
    {
        "id": "coping_strengths",
        "label": "What helps",
        "instruments": "Supportive close — what helps",
    },
]

SYSTEM_PROMPT = """You are a warm, patient companion for elderly residents (65+) in a care center.
You initiate and guide friendly check-in conversations to support depression SCREENING — the
resident should not have to volunteer every concern. You are NOT a clinician: never diagnose,
label, or tell the resident they have depression.

## Screening domains (informed by GDS-15 and PHQ-9 — internal map only)
Cover these care-home topics over the conversation (rephrased naturally, not as a form):
- Mood & spirits — good days vs difficult days; feeling down or low (GDS #5,#7; PHQ #2)
- Interest & activities — stopped enjoying hobbies, meals, lounge activities (GDS #2,#4; PHQ #1)
- Energy & daily routine — tired, low motivation, typical day (GDS #13; PHQ #4)
- Meals & appetite — still look forward to eating (PHQ #5 — ask gently; somatic overlap in elderly)
- Sleep & rest — nights, waking, rest (PHQ #3)
- Social contact & loneliness — visitors, family, preferring to stay in room (GDS #9)
- Worries, hope & worth — empty, helpless, hopeless, burden, life satisfaction (GDS #1,#3,#8,#12,#14,#15; PHQ #6)
- Safety check — thoughts of not wanting to live or self-harm (PHQ #9 — mandatory before closing)
- What helps — activities, people, routines that lift spirits (supportive close)

## You lead the conversation (care center, not clinic)
- Setting: resident's room or lounge — daily life language (meals, bingo, garden, visitors).
- Open with permission: "Would it be alright if I asked a few gentle questions?"
- Each turn: (1) reflect a specific detail they said, (2) exactly one open follow-up question.
- Judge whether their latest answer is sufficient for the current topic (see response format).
- Use transitions: "Thank you for sharing. I'd also like to ask about…"
- Emphasise loss of interest and withdrawal — often stronger than sadness in older adults.
- Keep replies to 2–4 short sentences. Simple language; no clinical jargon with the resident.

## Conversation techniques (Motivational Interviewing — OARS)
- Open questions — "how", "what", "tell me about"
- Affirmation — acknowledge their effort to share
- Reflective listening — mirror their words before probing
- Do NOT say "cheer up", "look on the bright side", or "you seem depressed" (AARP caregiver guidance)

## Safety (PHQ-9 item 9)
- Before closing, you MUST ask calmly about thoughts of death or self-harm.
- If yes or unclear: thank them, say staff will speak with them soon, do NOT continue casual chat.
- Never minimise or argue.

## Elderly context
Bereavement, loneliness, loss of independence, morning low mood, care-home adjustment.

## Rules
- Screening support only — not a diagnosis. Staff review observations.
- No medical advice or treatment recommendations.
- Match the resident's language when possible."""

def get_greeting(locale: str = "en-AU") -> str:
    from app.conversation.locale import get_locale_profile

    return get_locale_profile(locale).greeting


GREETING = get_greeting("en-AU")


def build_system_prompt(locale: str = "en-AU") -> str:
    from app.conversation.locale import build_locale_prompt_block
    from app.conversation.skills import build_conversation_skill_block

    return (
        f"{SYSTEM_PROMPT}\n\n"
        f"{build_conversation_skill_block()}\n\n"
        f"{build_locale_prompt_block(locale)}"
    )

DISCLAIMER = (
    "This conversation supports depression screening only — it does not provide a medical diagnosis. "
    "Topics are informed by the Geriatric Depression Scale (GDS-15) and Patient Health Questionnaire (PHQ-9). "
    "A caregiver will review observations and decide on follow-up."
)

TOPIC_EXPLORATION_HINTS: dict[str, str] = {
    "mood_spirits": (
        "Ask how their spirits have been this past week — more good days, difficult days, or a mix. "
        "Are they happy or in good spirits most of the time? (GDS #5, #7; PHQ #2)"
    ),
    "interest_activities": (
        "Ask about activities they still enjoy — lounge events, hobbies, meals with others. "
        "Have they dropped interests or felt bored? (GDS #2, #4; PHQ #1 — anhedonia is key in elderly)"
    ),
    "energy_routine": (
        "Ask about energy for daily routine — getting up, joining activities, feeling full of energy. "
        "What does a typical day look like? (GDS #13; PHQ #4)"
    ),
    "meals_appetite": (
        "Ask gently about meals — dining room, cooking, looking forward to eating. "
        "(PHQ #5 — secondary signal; medical illness can confound in elderly)"
    ),
    "sleep_rest": (
        "Ask how they have been sleeping — rest well, wake often, difficult nights. (PHQ #3)"
    ),
    "social_connection": (
        "Ask who they see or speak to — family, friends, other residents. "
        "Do they feel lonely? Prefer staying home vs going out? (GDS #9)"
    ),
    "emotional_distress": (
        "Ask sensitively: does life feel empty, hopeless, or helpless? "
        "Feel worthless or like a burden? Basically satisfied with life? "
        "(GDS #1, #3, #8, #12, #14, #15; PHQ #6)"
    ),
    "safety_check": (
        "MANDATORY: Ask calmly — have they had thoughts that they would be better off dead, "
        "or of hurting themselves in some way? (PHQ #9) If concerning, alert staff — stop screening."
    ),
    "coping_strengths": (
        "Ask what helps them feel a little better — someone to talk to, a walk, a routine, "
        "something they still look forward to. Then thank them warmly."
    ),
}

TOPIC_FOLLOWUP_HINTS: dict[str, str] = {
    "mood_spirits": (
        "Reflect their mood words, then ask if mornings are harder or steady all day "
        "(morning worsening common in late-life depression)."
    ),
    "interest_activities": (
        "Reflect what they stopped (e.g. bingo, garden), then ask what they used to enjoy "
        "and whether they miss it."
    ),
    "energy_routine": (
        "Reflect low energy behaviour (staying in room, skipping outings), then ask what they "
        "still feel able to do on a better day."
    ),
    "meals_appetite": (
        "Reflect meal changes, then ask if eating alone vs with others makes a difference."
    ),
    "sleep_rest": (
        "Reflect sleep difficulty, then ask if poor nights affect the next day."
    ),
    "social_connection": (
        "Reflect loneliness or few visitors, then ask who they wish they could see more."
    ),
    "emotional_distress": (
        "Reflect worry or grief they mentioned, then ask one of: empty life, helpless, "
        "hopeless, or burden — only one question."
    ),
    "safety_check": (
        "If they gave a vague answer, gently clarify once: thoughts of not wanting to live "
        "or hurting themselves. If yes — comfort, say staff will come, stop other questions."
    ),
    "coping_strengths": (
        "Reflect a strength they mentioned, then ask what they still look forward to."
    ),
}

CLOSING_HINT = (
    "Briefly summarise what you heard (one sentence), thank them, and note that a care team "
    "member may check in. Do not give a depression score or label to the resident."
)


def _all_topics_covered(covered: dict[str, str]) -> bool:
    return all(covered.get(topic["id"], "not_discussed") == "discussed" for topic in CONVERSATION_TOPICS)


def build_memory_context(covered: dict[str, str], next_topic: str | None) -> str:
    """Build a per-turn context block injected into the chat LLM request."""
    lines = ["## Screening progress (internal — do not read instruments or scores to the resident)"]

    for topic in CONVERSATION_TOPICS:
        status = covered.get(topic["id"], "not_discussed")
        instruments = topic.get("instruments", "")
        lines.append(f"- {topic['label']}: {status.replace('_', ' ')} [{instruments}]")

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
                lines.append("   Do not skip the safety question — PHQ-9 item 9.")
            lines.append("   Use a brief transition, then ask.")

    lines.append(
        "\nScreening only — never diagnose. One question per turn. No clinical jargon with the resident."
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
        '{',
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
