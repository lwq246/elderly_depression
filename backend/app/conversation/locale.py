"""Locale registry — labels and validation only.

Voice, phrasing, and greetings live in `content/skills/culture-{locale}/`
(SKILL.md and greeting.txt). Loaded via `app.conversation.skills`.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class LocaleProfile:
    code: str
    label: str


LOCALE_PROFILES: dict[str, LocaleProfile] = {
    "en-AU": LocaleProfile(code="en-AU", label="Australia"),
    "en-SG": LocaleProfile(code="en-SG", label="Singapore"),
    "en-GB": LocaleProfile(code="en-GB", label="United Kingdom"),
}

DEFAULT_LOCALE = "en-AU"


def get_locale_profile(code: str) -> LocaleProfile:
    normalized = code.strip()
    if normalized in LOCALE_PROFILES:
        return LOCALE_PROFILES[normalized]
    return LOCALE_PROFILES[DEFAULT_LOCALE]


def list_locale_options() -> list[dict[str, str]]:
    return [{"code": profile.code, "label": profile.label} for profile in LOCALE_PROFILES.values()]
