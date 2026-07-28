# Runtime conversation skills

Skills in this folder are loaded into the **live LLM system prompt** (not Cursor IDE skills).

| Skill folder | Purpose |
|--------------|---------|
| `sheila-conversation/` | Universal Sheila care-home dialogue technique (all locales) |
| `culture-en-AU/` | Australian voice and phrasing |
| `culture-en-SG/` | Singapore voice and phrasing |
| `culture-en-GB/` | UK voice and phrasing |

## Prompt stack (per turn)

1. Base system prompt (`prompts.py`)
2. Sheila conversation skill (`sheila-conversation/SKILL.md`)
3. Culture skill for session locale (`culture-{code}/SKILL.md`)

`locale.py` only registers locale codes and labels for the API — **no duplicate voice text**.

## Culture folder layout

```
culture-en-SG/
├── SKILL.md      → loaded into LLM system prompt (voice + phrasing)
├── greeting.txt  → first message shown to resident (session start API)
└── reference.md  → sources for staff/dev (not loaded at runtime)
```

## Adding a new country

1. Create `culture-{locale-code}/` with `SKILL.md` and `greeting.txt`
2. Add `{locale-code}` to `LOCALE_PROFILES` in `app/conversation/locale.py`
3. Restart the backend — skills are cached on first load
