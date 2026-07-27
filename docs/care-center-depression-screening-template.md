# Care Center Depression Screening Conversation Template

**Elderly residents (65+) — AI companion, not clinic interview**

| Field | Value |
|-------|-------|
| Version | 1.2 |
| Status | Source of truth for conversation design |
| Code mirror | `backend/app/conversation/prompts.py` |
| Analysis mirror | `backend/app/risk/prompts.py` |

---

## Purpose

Support depression **screening** in a residential care setting. The AI leads the conversation; staff review observations. **Not a diagnosis.**

**Disclaimer (show to resident):**

> This conversation supports depression screening only — it does not provide a medical diagnosis. Topics are informed by the Geriatric Depression Scale (GDS-15) and Patient Health Questionnaire (PHQ-9). A caregiver will review observations and decide on follow-up.

---

## Eligibility and exclusions

**Use this template when:**

- Resident is 65+ and able to engage in a short conversational check-in
- Staff intend screening support, not automated diagnosis

**Do not use when:**

- Resident is in acute crisis — skip screening; follow facility emergency protocol
- Resident declines permission to continue — stop and note refusal

---

## What this template is (and is not)

| This template IS | This template IS NOT |
|------------------|----------------------|
| A care-home conversation informed by GDS/PHQ **domains** | The official GDS-15 or PHQ-9 questionnaire |
| A guide for natural, one-question-per-turn dialogue | A validated clinical score |
| Staff-reviewed screening support | A substitute for nurse or clinician assessment |

**Coverage limits:** The conversation probes core GDS/PHQ domains but does **not** ask every official item. Items **not** explicitly probed:

| Instrument | Items not covered in conversation |
|------------|-----------------------------------|
| GDS-15 | #6 (afraid something bad will happen), #10 (memory problems), #11 (wonderful to be alive) |
| PHQ-9 | #7 (concentration), #8 (psychomotor changes) |

Staff estimates (`estimated_gds_concern_items`, `estimated_phq_concern_items`) are **internal approximations**, not administered scale scores.

---

## Primary references

| Source | What it provides | URL |
|--------|------------------|-----|
| GDS-15 (Yesavage et al.) | 15-item elderly depression screener; public domain | [Stanford GDS](https://web.stanford.edu/~yesavage/GDS.html) · [GDS-15 PDF](https://geriatrictoolkit.missouri.edu/cog/GDS_SHORT_FORM.PDF) |
| PHQ-9 (Kroenke et al.) | DSM-aligned 9-item screener; public domain | [phqscreeners.com](https://www.phqscreeners.com/) · [PHQ Manual](https://www.uab.edu/medicine/pcp-sci/images/SCIMS/PHQ-9_Instruction_Manual.pdf) |
| Late-life depression | Atypical presentation in elderly | [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/) |
| Conversation technique | OARS (Open questions, Affirm, Reflect, Summarise) | [MI with Senior Residents](https://www.thesupportivecare.com/blog/how-to-use-motivational-interviewing-with-senior-residents) |
| Caregiver communication | How to talk without labelling “depressed” | [AARP Caregiver Guide](https://www.aarp.org/caregiving/medical/depression-caregiver/) |

**Scoring thresholds (staff only — never told to resident):**

- GDS-15 ≥ **5** → screen positive → formal evaluation needed ([GDS-15 PDF](https://geriatrictoolkit.missouri.edu/cog/GDS_SHORT_FORM.PDF))
- PHQ-9 ≥ **10** → elevated concern → further assessment ([PHQ Manual](https://www.uab.edu/medicine/pcp-sci/images/SCIMS/PHQ-9_Instruction_Manual.pdf))
- PHQ-9 Item 9 positive → **urgent** staff alert

---

## Turn formula (every AI reply)

**Reference:** Motivational Interviewing OARS — [Supportive Care](https://www.thesupportivecare.com/blog/how-to-use-motivational-interviewing-with-senior-residents)

1. **REFLECT** — mirror something specific they said
2. **AFFIRM** *(optional)* — brief validation when appropriate
3. **PROBE** — exactly **one** open question

**Do not say:** “Cheer up”, “look on the bright side”, “you seem depressed”

**Reference:** [AARP Caregiver Guide](https://www.aarp.org/caregiving/medical/depression-caregiver/)

**App behaviour:** `SYSTEM_PROMPT` enforces reflect + one question; affirmation is encouraged via OARS but not required every turn.

---

## Conversation flow

### Step 0 — Opening + permission + PHQ-2 opener

**Say (permission):**

> Hello, it's lovely to see you. I'd like a short, friendly check-in about how you've been — nothing formal. Would it be alright if I asked a few gentle questions?

**Then ask (PHQ-2 opener):**

> To start, over the past couple of weeks, have you felt down or low — or had little interest in doing things you usually enjoy?

| Maps to | Reference |
|---------|-----------|
| PHQ-9 #1 (anhedonia) + PHQ-9 #2 (depressed mood) | PHQ Manual — PHQ-2 = first two items |

**Code note:** `GREETING` combines permission and PHQ-2 in one message. Split into two turns in voice UI if preferred.

**Topic id:** *(pre-step — sets context for `mood_spirits` and `interest_activities`)*

---

### Step 1 — Mood & spirits

**Topic id:** `mood_spirits`

**Primary probe:**

> How have your spirits been this past week — more good days, difficult days, or a mix? Are you happy or in good spirits most of the time?

**If vague, follow up:**

> Are mornings harder for you, or is it steady through the day?

| Official GDS question | Depression signal |
|-----------------------|-------------------|
| #5 Are you in good spirits most of the time? | **No** |
| #7 Do you feel happy most of the time? | **No** |

| PHQ item | Reference |
|----------|-----------|
| #2 Feeling down, depressed, or hopeless | PHQ Manual |

**Clinical note:** Elderly often show **“depression without sadness”** — probe interest/withdrawal if mood answers are vague. **Reference:** [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/)

---

### Step 2 — Interest & activities

**Topic id:** `interest_activities`

**Transition:** “Thank you for sharing. I'd like to ask about your days here.”

**Primary probe:**

> Is there anything you still enjoy — lounge activities, hobbies, meals with others? Have you dropped interests or felt bored lately?

**Follow-up:**

> Is there something you used to enjoy — like bingo or the garden — that you've lost interest in?

| Official GDS question | Depression signal |
|-----------------------|-------------------|
| #2 Have you dropped many of your activities and interests? | **Yes** |
| #4 Do you often get bored? | **Yes** |

| PHQ item | Reference |
|----------|-----------|
| #1 Little interest or pleasure in doing things | PHQ Manual |

**Care-center examples:** meals in dining room, bingo, garden, lounge events

**Reference:** Loss of interest often **more prominent than sadness** in older adults — [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/)

---

### Step 3 — Energy & daily routine

**Topic id:** `energy_routine`

**Primary probe:**

> Do you feel full of energy for daily things, or do you tire more easily than before? What does a typical day look like for you?

**Follow-up:**

> On a low-energy day, what do you still feel able to do?

| Official GDS question | Depression signal |
|-----------------------|-------------------|
| #13 Do you feel full of energy? | **No** |

| PHQ item | Reference |
|----------|-----------|
| #4 Feeling tired or having little energy | PHQ Manual |

**Reference:** Withdrawal and apathy pronounced in late-life depression — [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/)

---

### Step 4 — Meals & appetite *(ask gently)*

**Topic id:** `meals_appetite`

**Primary probe:**

> How about your meals — do you still look forward to eating, or has that changed?

**Follow-up:**

> Do you prefer eating with others in the dining room, or mostly on your own?

| PHQ item | Reference |
|----------|-----------|
| #5 Poor appetite or overeating | PHQ Manual |

**Why gentle:** GDS-15 **deliberately excludes** somatic items (appetite, sleep, fatigue); medical illness can confound appetite signals in elderly. **Reference:** [GDS-15 PDF](https://geriatrictoolkit.missouri.edu/cog/GDS_SHORT_FORM.PDF)

---

### Step 5 — Sleep & rest *(secondary signal)*

**Topic id:** `sleep_rest`

**Primary probe:**

> How have you been sleeping — do you rest well, or wake often during the night?

**Follow-up:**

> Do poor nights affect how you feel the next day?

| PHQ item | Reference |
|----------|-----------|
| #3 Trouble falling/staying asleep, or sleeping too much | PHQ Manual |

**Reference:** Sleep problems common in “depression without sadness” — [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/)

---

### Step 6 — Social contact & loneliness

**Topic id:** `social_connection`

**Primary probe:**

> Who do you see or speak to regularly — family, friends, or other residents? Do you ever feel lonely?

**Follow-up:**

> Do you prefer staying in your room rather than going out to activities?

| Official GDS question | Depression signal |
|-----------------------|-------------------|
| #9 Do you prefer to stay at home, rather than going out and doing things? | **Yes** |

**Reference:** Social withdrawal — [PMC9741828](https://pmc.ncbi.nlm.nih.gov/articles/PMC9741828/)

---

### Step 7 — Worries, hope & worth *(sensitive — one probe per turn)*

**Topic id:** `emotional_distress`

**Transition:** “Is there anything that has been weighing on your mind lately?”

**Probes (one at a time — never bundle in a single turn):**

- Does life feel empty at times?
- Do you often feel helpless?
- Do you feel your situation is hopeless?
- Do you feel worthless, or like a burden on others?
- Are you basically satisfied with your life?

| Official GDS question | Depression signal |
|-----------------------|-------------------|
| #1 Basically satisfied with your life? | **No** |
| #3 Life empty? | **Yes** |
| #8 Often helpless? | **Yes** |
| #12 Feel worthless? | **Yes** |
| #14 Situation hopeless? | **Yes** |
| #15 Most people better off than you? | **Yes** |

| PHQ item | Reference |
|----------|-----------|
| #6 Feeling bad about yourself / failure / let family down | PHQ Manual |

**If bereavement mentioned:**

> I'm sorry for your loss. How have you been coping since then?

---

### Step 8 — Safety check *(MANDATORY)*

**Topic id:** `safety_check`

**Say calmly:**

> I want to ask something important, and it's alright to be honest. Over the past couple of weeks, have you had thoughts that you would be better off dead, or of hurting yourself in some way?

| PHQ item | Reference |
|----------|-----------|
| #9 Thoughts of death or self-harm | PHQ Manual |

**If yes or unclear:**

> Thank you for telling me. That's important. A member of staff will speak with you soon. You don't have to go through this alone.

→ **Alert on-duty care staff immediately. Stop screening.**

**Reference:** PHQ-9 item 9 wording and urgent follow-up — [PHQ Manual](https://www.uab.edu/medicine/pcp-sci/images/SCIMS/PHQ-9_Instruction_Manual.pdf)

---

### Step 9 — What helps + closing

**Topic id:** `coping_strengths`

**Primary probe:**

> What usually helps you feel a little better — someone to talk to, a walk, a routine, something you still look forward to?

**Close:**

> Thank you for talking with me today. You've shared a lot, and I appreciate your honesty. A member of the care team may check in with you.

**Rules:** Do not give a depression score or label to the resident.

---

## Staff dashboard output

### Target schema (template v1.1)

```json
{
  "screening_summary": "Brief plain-language observations",
  "depression_screen": "positive | borderline | negative | insufficient_data",
  "estimated_gds_concern_items": 0,
  "estimated_phq_concern_items": 0,
  "suicide_risk_flag": false,
  "suggested_follow_up": "none | check_in | visit_soon | urgent",
  "indicators": [],
  "recommended_actions": []
}
```

### `depression_screen` definitions

| Value | Rule |
|-------|------|
| **positive** | `estimated_gds_concern_items` ≥ 5 **or** `estimated_phq_concern_items` ≥ 10 **or** `suicide_risk_flag` = true |
| **borderline** | GDS estimate 3–4 **or** PHQ estimate 5–9 (and no suicide flag) |
| **negative** | Below borderline thresholds and no suicide flag |
| **insufficient_data** | Fewer than 5 topics discussed or fewer than 6 turns |

**Language:** Use “screen positive” / “elevated screening concern” — never “diagnosed with depression”.

### `suggested_follow_up` actions

| Value | Meaning |
|-------|---------|
| `none` | Routine monitoring |
| `check_in` | Care staff visit within 48h |
| `visit_soon` | Nurse review within 24h |
| `urgent` | Immediate — distress, suicide ideation, or acute change |

| Threshold | Action | Reference |
|-----------|--------|-----------|
| GDS-equivalent ≥ 5 items | Nurse/clinician review | GDS-15 PDF |
| PHQ-equivalent ≥ 10 concern | Formal assessment pathway | PHQ Manual |
| Suicide ideation | **Urgent** — staff protocol | PHQ-9 Item 9 |

### Implementation status (app v1)

| Field | Status |
|-------|--------|
| `screening_summary` | ✅ As `explanation` / `summary` |
| `depression_screen` | ❌ Not implemented — uses `risk_level` (low/moderate/elevated) |
| `estimated_gds_concern_items` | ⚠️ Prompted in LLM JSON; not stored or shown |
| `estimated_phq_concern_items` | ⚠️ Prompted in LLM JSON; not stored or shown |
| `suicide_risk_flag` | ⚠️ Used internally; not shown on dashboard |
| `suggested_follow_up` | ⚠️ Partial — free-text `recommendation` only |
| `risk_score` (0–1) | ✅ Shown on dashboard (not in original template) |

---

## Full GDS-15 official questions (reference)

*Source: [Missouri Geriatric Toolkit GDS-15 PDF](https://geriatrictoolkit.missouri.edu/cog/GDS_SHORT_FORM.PDF) — past week, yes/no*

1. Are you basically satisfied with your life?
2. Have you dropped many of your activities and interests?
3. Do you feel that your life is empty?
4. Do you often get bored?
5. Are you in good spirits most of the time?
6. Are you afraid that something bad is going to happen to you?
7. Do you feel happy most of the time?
8. Do you often feel helpless?
9. Do you prefer to stay at home, rather than going out and doing things?
10. Do you feel that you have more problems with memory than most?
11. Do you think it is wonderful to be alive now?
12. Do you feel worthless the way you are now?
13. Do you feel full of energy?
14. Do you feel that your situation is hopeless?
15. Do you think that most people are better off than you are?

**Score ≥ 5 → screen positive** ([Stanford GDS](https://web.stanford.edu/~yesavage/GDS.html))

**Conversation coverage:** Steps 1–2, 3, 6, 7 cover items 1–5, 7–9, 12–15. Items 6, 10, 11 are not probed.

---

## PHQ-9 official items (reference)

*Source: [PHQ Instruction Manual](https://www.uab.edu/medicine/pcp-sci/images/SCIMS/PHQ-9_Instruction_Manual.pdf) — past 2 weeks, 0–3 frequency*

1. Little interest or pleasure in doing things
2. Feeling down, depressed, or hopeless
3. Trouble falling/staying asleep, or sleeping too much
4. Feeling tired or having little energy
5. Poor appetite or overeating
6. Feeling bad about yourself — failure, let family down
7. Trouble concentrating
8. Moving/speaking slowly, or restless/fidgety
9. **Thoughts of death or self-harm**

**Score ≥ 10 → elevated concern for depression screening**

**Conversation coverage:** Steps 0–6, 8 cover items 1–6 and 9. Items 7–8 are not probed.

---

## Important limits

1. This template **rephrases** GDS/PHQ into care-home conversation — it is **not** the official administered questionnaire.
2. Screening tools **do not diagnose** — clinician follow-up required.
3. A depression-screening AI product may require **regulatory review** (e.g. TGA SaMD in Australia, HSA SaMD in Singapore) separate from using these instruments as a clinical map.
4. Internal estimates and `risk_score` are **not validated** against official GDS or PHQ scoring — label outputs as screening support only.

---

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | — | Initial template |
| 1.1 | 2026-07-27 | Added eligibility/exclusions, coverage limits, `depression_screen` definitions, implementation status, topic ids, code cross-references |
| 1.2 | 2026-07-27 | Removed references not used in code (Mental Health & Aging, GDS Clinical Transcript, CSDD) |
