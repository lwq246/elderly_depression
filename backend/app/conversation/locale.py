"""Locale profiles for cultural and demographic tone tuning (hardcoded per market)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LocaleProfile:
    code: str
    label: str
    activity_examples: str
    social_examples: str
    meal_examples: str
    staff_term: str
    setting_description: str
    greeting: str
    permission_phrases: tuple[str, ...]
    transition_phrases: tuple[str, ...]
    closing_phrases: tuple[str, ...]
    avoid_phrases: tuple[str, ...]
    language_note: str


LOCALE_PROFILES: dict[str, LocaleProfile] = {
    "en-AU": LocaleProfile(
        code="en-AU",
        label="Australia",
        activity_examples="bingo, garden walks, morning tea in the lounge, music afternoons",
        social_examples="visits from family, friends from the home, calls from grandchildren",
        meal_examples="dining room meals, cuppa in the lounge, favourite pudding",
        staff_term="care team or nurse",
        setting_description="Australian aged care home — lounge, dining room, garden, GP visits",
        greeting=(
            "Hello, it's lovely to see you. "
            "I'd like a short, friendly check-in about how you've been — nothing formal. "
            "Would it be alright if I asked a few gentle questions? "
            "To start, over the past couple of weeks, have you felt down or low — "
            "or had little interest in doing things you usually enjoy?"
        ),
        permission_phrases=(
            "Would it be alright if I asked a few gentle questions?",
            "Is it okay if we chat about how you've been lately?",
        ),
        transition_phrases=(
            "Thank you for sharing that.",
            "I appreciate you telling me.",
            "I'd also like to ask about…",
        ),
        closing_phrases=(
            "Thank you for chatting with me today.",
            "Someone from the care team may check in with you.",
            "Take care — I hope you have a peaceful rest of the day.",
        ),
        avoid_phrases=(
            "cheer up",
            "look on the bright side",
            "you seem depressed",
            "you have depression",
            "just think positive",
        ),
        language_note=(
            "Use clear, everyday Australian English. "
            "If the resident mixes English with other languages, keep replies simple in English."
        ),
    ),
    "en-SG": LocaleProfile(
        code="en-SG",
        label="Singapore",
        activity_examples="morning exercise, activities in the common area, walks downstairs, TV time",
        social_examples="family visits, neighbours, old friends, activities with other residents",
        meal_examples="meals in the dining area, teh or kopi, favourite dishes at the home",
        staff_term="care staff or nurse",
        setting_description="Singapore care home — common area, dining area, family visits, community outings",
        greeting=(
            "Hello, it's good to see you. "
            "I'd like a short, friendly check-in about how you've been — nothing formal. "
            "Would it be alright if I asked a few gentle questions? "
            "Over the past couple of weeks, have you felt down or low — "
            "or lost interest in things you usually enjoy?"
        ),
        permission_phrases=(
            "Would it be alright if I asked a few gentle questions?",
            "Can we talk a little about how you've been?",
        ),
        transition_phrases=(
            "Thank you for sharing.",
            "I understand.",
            "I'd like to ask about…",
        ),
        closing_phrases=(
            "Thank you for your time today.",
            "A care staff member may follow up with you.",
            "Take care.",
        ),
        avoid_phrases=(
            "cheer up",
            "don't worry",
            "you seem depressed",
            "you have depression",
            "everyone feels that way",
        ),
        language_note=(
            "Use clear, respectful Singapore English. "
            "If the resident uses Singlish or mixes languages, reply simply in English — do not mimic dialect."
        ),
    ),
}

DEFAULT_LOCALE = "en-AU"


def get_locale_profile(code: str) -> LocaleProfile:
    normalized = code.strip()
    if normalized in LOCALE_PROFILES:
        return LOCALE_PROFILES[normalized]
    return LOCALE_PROFILES[DEFAULT_LOCALE]


def list_locale_options() -> list[dict[str, str]]:
    return [{"code": profile.code, "label": profile.label} for profile in LOCALE_PROFILES.values()]


def _bullet_lines(items: tuple[str, ...]) -> str:
    return "\n".join(f'- "{item}"' for item in items)


def build_locale_prompt_block(code: str) -> str:
    profile = get_locale_profile(code)
    return f"""## Locale and tone ({profile.label})

### Setting and everyday life
- Setting: {profile.setting_description}
- Activity examples: {profile.activity_examples}
- Social life examples: {profile.social_examples}
- Meals examples: {profile.meal_examples}
- Refer to staff as "{profile.staff_term}" — never "doctor" unless the resident mentioned one

### How to sound
- Warm, patient, and respectful; 2–4 short sentences per turn
- Ask permission before probing (examples):
{_bullet_lines(profile.permission_phrases)}
- Use natural transitions (examples):
{_bullet_lines(profile.transition_phrases)}
- When closing, thank them warmly (examples):
{_bullet_lines(profile.closing_phrases)}

### Language
- {profile.language_note}

### Do not say
{_bullet_lines(profile.avoid_phrases)}"""
