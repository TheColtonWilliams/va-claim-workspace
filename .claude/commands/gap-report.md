Generate a prioritized evidence gap report across all claimed VA disability conditions.

## Instructions

1. Read `claim-workspace/CASE_PROFILE.md` for veteran context and the current conditions list.
2. Read ALL of these files:
   - `claim-files/va_claim/Disability_Tracker.xlsx` (via doc_read.py)
   - `claim-files/va_claim/Conditions.docx` (via doc_read.py)
   - `claim-files/reference/VA_Rating_Reference.md`
   - `claim-files/reference/Interview_Guide.docx` (via doc_read.py)
   - List all files in `claim-files/va_claim/interviews/` — check for transcripts and *_ANALYSIS.docx files
   - List all files in `claim-files/va_claim/personal_statements/` (if it exists)
   - List all files in `claim-files/va_claim/va_letters/`, `claim-files/va_claim/statements_from_others/` and `claim-files/va_claim/photos/` (if they exist), and read any VA decision letter

3. For EACH claimed condition, assess what's missing:

## Gap Categories

### A. Service Connection Evidence
- [ ] In-service event/injury/exposure documented
- [ ] Military medical records mention this condition
- [ ] Line of Duty determination (if National Guard/Reserve)
- [ ] Deployment orders covering the relevant period

### B. Current Medical Evidence
- [ ] Current diagnosis from a medical provider
- [ ] Recent medical records showing ongoing treatment
- [ ] Diagnostic test results, where the rating criteria call for them
- [ ] DBQ completed by a provider

### C. Nexus Evidence
- [ ] Doctor's nexus letter linking condition to service ("at least as likely as not")
- [ ] Clear causation chain documented (for secondary claims)
- [ ] PACT Act / presumptive eligibility confirmed (where applicable)

### D. Functional Impact Evidence
- [ ] Interview/testimony recorded covering this condition
- [ ] Specific daily life impact documented with frequencies and examples
- [ ] Work/occupational impact documented
- [ ] Relationship/social impact documented

### E. Supporting Statements
- [ ] Personal statement (VA Form 21-4138) drafted
- [ ] Buddy statements identified (who would write one)
- [ ] Spouse/family statements identified

### F. VA.gov Submission Ready
- [ ] 400-character brief description written
- [ ] Causation type determined (direct/secondary/presumptive)
- [ ] Supporting documents organized for upload

## Output

### Priority Action Matrix
Display a table sorted by how much the missing evidence matters to the decision, then by effort:

| Priority | Condition | Potential Rating | Biggest Gap | Specific Action | Effort |
|---|---|---|---|---|---|
| 1 | <condition> | <rating> | <missing evidence> | <who to ask for what> | LOW |

**Effort levels:** LOW (paperwork/phone call), MEDIUM (doctor visit or interview session), HIGH (specialist referral or new testing)

### Interview Sessions Still Needed
Map remaining gaps to interview sessions from the guide:
- Which sessions are done?
- Which sessions are partially done?
- Which sessions haven't started?
- For each remaining session: exactly which conditions and questions still need coverage

### Documents to Request
Specific documents to gather from external sources:
- Medical records from specific providers
- Military records (LODs, orders, STRs)
- Environmental exposure documentation
- Records for any prescribed device or equipment

### Nexus Letters Needed
For each condition needing a nexus letter:
- Which treating provider already knows this condition
- What to bring them: the timeline and the records, with file and page. The opinion and its wording are the provider's
- Whether a DBQ would substitute

### Buddy/Lay Statements Needed
- Which conditions benefit most from buddy statements
- Who in the veteran's life could write each one (leave placeholders — do not invent names)
- What each person saw first-hand that the file lacks (topics, never wording)

### Conditions to Flag (not remove)
- Conditions with very weak evidence — flag for extra work, never for removal (AGENTS.md Rule 1)
- Conditions that should be consolidated
- Conditions where the filing strategy should change (e.g., direct → secondary)

## Context
Read veteran details, service history, and the current filing scope from `claim-workspace/CASE_PROFILE.md`.
