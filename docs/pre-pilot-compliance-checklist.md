# Pre-Pilot Compliance Checklist — Elderly Care Center Evaluation

**Product:** AI-led conversational wellbeing / depression screening support (staff-reviewed)  
**Markets:** Australia, Singapore  
**Company HQ:** Malaysia  
**Document purpose:** Internal planning + discussion with care-home partners and legal counsel  
**Status:** Draft — not legal advice. Confirm all items with qualified AU/SG regulatory and privacy lawyers before first resident use.

---

## How to use this checklist

- Complete **Section A (universal)** for any pilot.
- Complete **Section B (Australia)** or **Section C (Singapore)** depending on pilot site.
- Do **not** start resident sessions until every **Must-have** row is ticked or explicitly waived in writing by counsel.
- Frame the pilot as **limited evaluation / quality improvement**, not commercial supply of an approved medical product.

---

## Section A — Universal (both AU and SG)

| # | Item | Must-have | Owner | Done | Notes |
|---|------|-----------|-------|------|-------|
| A1 | **Pilot scope document** — 15–30 residents, fixed duration (e.g. 4–8 weeks), stop criteria | ✓ | Product | ☐ | Include success/failure exit rules |
| A2 | **Facility partnership** — signed MOU or pilot agreement with care home | ✓ | Business / Legal | ☐ | Roles, liability, data ownership, termination |
| A3 | **Resident consent** — plain language; opt-in; can withdraw anytime | ✓ | Facility + Legal | ☐ | Substitute decision-maker where required |
| A4 | **Staff consent/training** — nurses/care staff briefed on limitations | ✓ | Facility | ☐ | AI does not diagnose; staff must review all outputs |
| A5 | **Product positioning on record** — “screening support for staff review; not a diagnosis” | ✓ | Product + Legal | ☐ | UI, scripts, and staff materials must match |
| A6 | **Human-in-the-loop SOP** — no clinical action from AI alone | ✓ | Clinical lead | ☐ | Nurse/manager reviews every report before follow-up |
| A7 | **Urgent risk escalation SOP** — suicide/self-harm pathway | ✓ | Facility + Product | ☐ | Who is alerted, response time, documentation |
| A8 | **Data inventory** — what is collected (voice, transcript, scores, logs) | ✓ | Engineering | ☐ | Map every field stored or transmitted |
| A9 | **Data residency plan** — where data is stored and processed | ✓ | Engineering + Legal | ☐ | Prefer AU region (AU pilot) / SG region (SG pilot) |
| A10 | **Cross-border transfer assessment** — if data leaves pilot country (e.g. to Malaysia) | ✓ | Legal | ☐ | Contracts, safeguards, documented legal basis |
| A11 | **Security baseline** — encryption, access control, audit logs, retention/deletion | ✓ | Engineering | ☐ | Minimum viable for health-related data |
| A12 | **Incident response plan** — data breach, harmful AI output, missed urgent signal | ✓ | Product + Legal | ☐ | 24–72h notification process defined |
| A13 | **Insurance review** — PI/cyber coverage for pilot | ✓ | Legal / Finance | ☐ | |
| A14 | **No false regulatory claims** — do not say “TGA approved” / “HSA registered” | ✓ | Marketing + Product | ☐ | Unless formally true |
| A15 | **Evaluation metrics defined** — safety, usability, evidence grounding, completion | ✓ | Product | ☐ | See metrics table below |
| A16 | **Internal QA complete** — synthetic + staff role-play before residents | ✓ | Product | ☐ | Blocked phrases, JSON errors, suicide protocol tested |

---

## Section B — Australia-specific

| # | Item | Must-have | Owner | Done | Notes |
|---|------|-----------|-------|------|-------|
| B1 | **Regulatory path confirmed** — depression screening (SaMD) vs wellbeing exclusion | ✓ | Legal / Regulatory | ☐ | Current product behaviour aligns with depression screening path |
| B2 | **TGA supply position** — legal basis for investigational / evaluation use | ✓ | Regulatory counsel | ☐ | ARTG, exemption, clinical trial framework, or other documented basis |
| B3 | **Privacy Act / APPs review** — sensitive health information handling | ✓ | Privacy counsel | ☐ | Collection notice, purpose limitation, access/correction |
| B4 | **APP 8 cross-border disclosure** — if overseas recipients (e.g. MY HQ, foreign LLM API) | ✓ | Privacy counsel | ☐ | Reasonable steps + accountability (s 16C) |
| B5 | **Australian hosting preference** — Azure Australia East or equivalent for pilot data | Recommended | Engineering | ☐ | Reduces APP 8 exposure |
| B6 | **Aged care facility alignment** — Strengthened Quality Standards (e.g. Standard 3) | ✓ | Facility | ☐ | Facility documents how pilot supports care communication |
| B7 | **Ethics / governance** — HREC or facility QA committee if treated as research | ✓ | Facility + Legal | ☐ | Confirm whether pilot is research vs QI |
| B8 | **Participant materials in accessible English** — elderly-friendly consent & disclaimers | ✓ | Product | ☐ | |
| B9 | **OAIC/NDB breach readiness** — Notifiable Data Breaches scheme | ✓ | Legal | ☐ | If APP entity threshold applies |

**Key AU references (for counsel):** Therapeutic Goods Act 1989 (s 41BD, 41BA, 41BC, 41MI); Privacy Act 1988 (APPs, especially APP 3, 6, 8, 11); Aged Care Quality Standards.

---

## Section C — Singapore-specific

| # | Item | Must-have | Owner | Done | Notes |
|---|------|-----------|-------|------|-------|
| C1 | **Regulatory path confirmed** — medical device vs wellness device exemption | ✓ | Regulatory counsel | ☐ | Depression screening likely HSA medical device path |
| C2 | **HSA position for pilot** — investigational / clinical evaluation / supply basis | ✓ | Regulatory counsel | ☐ | Do not commercialise as registered device without approval |
| C3 | **Wellness disclaimer** — only if truly on wellness path (mandatory statement if exempt) | If wellness | Legal + Product | ☐ | Must match actual intended purpose and UI |
| C4 | **PDPA compliance** — collection, purpose, consent, protection | ✓ | Privacy counsel | ☐ | |
| C5 | **PDPA s 26 transfer limitation** — overseas transfer to Malaysia or foreign APIs | ✓ | Privacy counsel | ☐ | Legally enforceable obligations on recipient |
| C6 | **Singapore hosting preference** — local region for pilot data | Recommended | Engineering | ☐ | |
| C7 | **Facility governance approval** — nursing home / care operator sign-off | ✓ | Facility | ☐ | |
| C8 | **Ethics / governance** — IRB or institutional review if research | ✓ | Facility + Legal | ☐ | |
| C9 | **CLS(MD) awareness** — cybersecurity labelling if connected medical device path | Later | Engineering | ☐ | Plan security even if label not yet applied |

**Key SG references (for counsel):** Health Products Act 2007; HSA GL-04 (SaMD); PDPA 2012 (s 26); Health Products (Exemptions) Order 2018 (wellness device, if applicable).

---

## Section D — Product & safety (technical)

| # | Item | Must-have | Owner | Done | Notes |
|---|------|-----------|-------|------|-------|
| D1 | Conversation cannot proceed without working LLM (no unsafe demo fallbacks) | ✓ | Engineering | ☐ | Current behaviour: 502 on LLM failure |
| D2 | Risk report includes evidence quotes; staff can verify against transcript | ✓ | Engineering | ☐ | GDS/PHQ estimates labelled as conversation-based |
| D3 | Suicide flag triggers visible urgent recommendation | ✓ | Product | ☐ | |
| D4 | Disclaimers shown to resident and on caregiver dashboard | ✓ | Product | ☐ | |
| D5 | Session data de-identified or deleted per retention policy after pilot | ✓ | Engineering + Legal | ☐ | Define retention period in writing |
| D6 | Model/provider documented — which LLM, which country processes prompts | ✓ | Engineering | ☐ | HF / OpenRouter / etc. |

---

## Section E — Pilot evaluation metrics (minimum)

Record for each session where possible:

| Metric | Target (pilot) | How measured |
|--------|----------------|--------------|
| Conversation completion | ≥ 70% reach analysis-ready | System logs |
| Staff report usability | Mean ≥ 4/5 | Short staff survey |
| Evidence grounding | ≥ 90% risk items have valid transcript quote | Manual audit sample |
| Policy violations | 0 diagnosis/treatment advice in outputs | Automated + manual review |
| Urgent safety misses | 0 confirmed misses of explicit suicidal ideation | Clinical review |
| False urgent flags | Track count; review each case | Staff feedback |
| Harmful / confusing tone | Track count; review each case | Staff + resident feedback |

**Recommended audit sample:** Review 100% of urgent-flag cases + random 20% of all sessions.

---

## Section F — Sign-off (before first resident)

| Role | Name | Signature | Date |
|------|------|-----------|------|
| Care facility director / clinical lead | | | |
| Product owner | | | |
| Engineering lead | | | |
| AU regulatory counsel (if AU site) | | | |
| SG regulatory counsel (if SG site) | | | |
| Privacy counsel | | | |

---

## Section G — Plain-language summary for care-home partner

**What this pilot is**

- A short, friendly AI check-in conversation with residents.
- A **staff-reviewed screening summary** — not a medical diagnosis.
- A **limited evaluation** to test safety, usability, and usefulness.

**What this pilot is not**

- Not a replacement for nurses, GPs, or psychologists.
- Not an approved TGA/HSA medical device (unless separately registered).
- Not a reason to change medication or care plans without staff review.

**Resident rights**

- Participation is voluntary.
- Residents can stop at any time.
- Personal information is handled under the pilot privacy notice.

---

## Section H — Open questions for legal counsel

1. Is this pilot **research** (HREC/IRB required) or **quality improvement** (lighter governance)?
2. What is the correct **TGA/HSA pathway** for investigational use without ARTG/HSA registration?
3. Can LLM inference via **foreign API** (US/EU) be used, or must inference stay in AU/SG?
4. Does Malaysia HQ processing trigger **APP 8 / PDPA transfer** obligations for all pilot data?
5. What **pilot agreement clauses** are needed for liability, indemnity, and data breach?
6. If we remain on the **depression screening** path, what additional evidence is required before commercial supply?

---

*Version 0.1 — draft for internal use. Update after legal review.*
