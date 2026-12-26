Perform a full-portfolio four-round review of every claimed condition, deploying parallel body-system agents with the advocate → skeptic → rebuttal → synthesis pattern. Produces a review plan and updates the Master Status Report.

The user will provide: $ARGUMENTS — optional current VA.gov state (pasted condition list). If omitted, read the current state from the Master Status Report.

**On a model on this computer** (the AI model line of `CASE_PROFILE.md` says so): do not run this skill. It reads the whole claim at once, which is more than a small model can hold. Say so, and offer `condition-status` or `gap-report`. For a full review before filing, point the veteran to their service organization.

## When to run this command

- User has updated the VA.gov filing list and wants a fresh review
- New medical evidence has been added and existing conditions need re-evaluation
- Final check before the veteran files on VA.gov
- User explicitly asks for a "thorough review" or "contrarian" pass across all conditions

## Rules from AGENTS.md

Before deploying any agents, confirm you understand and will enforce:

1. **File everything with a plausible service connection** — 0% SC can open VA health care for that condition, can protect the effective date, and can support secondary claims. **Never recommend deleting a claimed condition** except the three allowed cases in AGENTS.md Rule 1 (literal duplicate, truly non-connectable, user withdrawal).
2. **Full four-round pattern** — advocate, skeptic, **advocate rebuttal**, synthesis. Do not skip the rebuttal round. Skipping it causes the skeptic's verdict to drive synthesis.
3. **Personal constraints flag at the top** — read `claim-workspace/CASE_PROFILE.md`'s Personal constraints section and surface it before any filing action recommendations.

## Setup

1. Read `claim-workspace/CASE_PROFILE.md` and **flag any Personal constraints at the top of your response**. Remind the user this is planning, not filing.

2. Read baseline reference files (use `doc_read.py` for .docx/.xlsx; for .md/.txt/.pdf use your own file reader, or `doc_read.py` if you have none):
   - `claim-files/va_claim/Master_Status_Report.docx`
   - `claim-files/reference/VA_Rating_Reference.md`
   - `claim-files/reference/cfr-title38-part4.txt` (search on demand)
   - The veteran's health-summary PDF, if one exists in `claim-files/medical_records/` (most recent)

3. **Enumerate the current claim state.** Parse the VA.gov list (either from $ARGUMENTS or from the Master Report). List each condition with its current VA.gov numbering.

4. **Group the claimed conditions by body system**, using the conditions list in `claim-workspace/CASE_PROFILE.md`. Follow the body-system headings of 38 CFR Part 4 (musculoskeletal, eye, ear, respiratory, cardiovascular, digestive, genitourinary, skin, neurological, mental disorders, and so on). Make only the groups this veteran needs. Do not add a condition because it is common.

## Review — Deploy parallel body-system agents

Launch one Agent call per body-system group, all in a single message (parallel). Each agent covers one body system group and runs the full four-round pattern internally for each condition in its group.

### Agent prompt template (one per body system)

```
You are reviewing VA disability conditions for [veteran name / branch / MOS from claim-workspace/CASE_PROFILE.md]. Your assignment is the [BODY SYSTEM] subset.

**MANDATORY RULES** (from AGENTS.md):
1. File everything with a plausible service connection. A 0% grant still counts. It can open VA health care for that condition, can protect the effective date, and can support secondary claims. Never recommend deleting a claimed condition except: (a) literal VA.gov duplicate, (b) truly non-connectable, (c) user explicit withdrawal. "Might be denied" and "pyramiding risk" are RATING concerns, NOT filing concerns. Raters apply the rules against rating the same symptoms twice (such as 38 CFR 4.14) at rating time; filing each condition keeps the veteran's options open.
2. Run the full four-round pattern per condition: ADVOCATE → SKEPTIC → ADVOCATE REBUTTAL → SYNTHESIS. Do not skip the rebuttal.
3. Keep recommendations rating-neutral at filing stage. Suggest structural edits (rename, split, secondary nexus) but do not recommend removals without explicit justification under Rule 1's three-case test.

**Working directory**: <path to your local claim-files workspace>

**Key reference docs** (use scripts/doc_read.py for .docx/.xlsx, activate .venv first):
- va_claim/Master_Status_Report.docx
- [relevant meeting analyses for this body system]
- [relevant evidence files — service treatment records, imaging, health assessments, etc.]
- reference/cfr-title38-part4.txt
- reference/VA_Rating_Reference.md

**Assigned conditions** (from current VA.gov list):
[list conditions with their current numbers]

**Context** (from claim-workspace/CASE_PROFILE.md + master report):
[paste relevant profile context — e.g., personal constraints, key evidence, prior analyses, known gaps]

**For each condition, produce this four-round structure**:

### 1. ADVOCATE
- Evidence FOR service connection
- Strongest CFR diagnostic code + target %
- What the veteran has said that meets the criteria, with sources
- Rating ceiling (optimistic)

### 2. SKEPTIC (reads the file the way a careful rater would)
- Evidence AGAINST
- Denial triggers and pyramiding risks
- What in the record supports 0% or the lower tier

### 3. ADVOCATE REBUTTAL (mandatory — do not skip)
- Respond to each skeptic point
- Say that pyramiding is decided at rating and does not affect whether to file. Answer a credibility concern from a source, or list it as a question for the veteran (Rule 0)
- Explicitly defend against any "should be removed" recommendation by the skeptic
- Apply Rule 1: can this condition be service-connected by any pathway? If the evidence is weak but the link to service is truthful, keep it on the filing and list the evidence still needed.

### 4. SYNTHESIS
- Action: Keep-as-is / Rename to X / Split into X/Y / Change secondary nexus to Y
- **Default = KEEP**. Only recommend structural edits (rename, split, secondary change). Do not recommend removal unless Rule 1's three-case test is met.
- Exact VA.gov action (Edit/Update/Split button sequence)
- Target %, Realistic %, Floor %
- Top 3 action items before filing

At the end of your response, list any diagnosis or symptom that appears in the veteran's records or transcripts but is not on the list, with file and page, as a question for the veteran. Do not propose a condition from a body system, a job or a deployment alone.

**Output**: Markdown, structured cleanly. Return as final message. Do not write files.
```

## Synthesis

After all agents return, synthesize into a single plan document:

1. **Executive summary** — count of structural edits (renames, splits, secondary changes). Do not lead with a reduction in claim count — the goal is to keep claims, not cut them.
2. **Rule 1 reminder** — restate Rule 1: "file everything with a truthful link to service, even at 0%: a 0% grant can open VA health care for that condition and can protect the effective date."
3. **Personal constraints warning** at the top (from `claim-workspace/CASE_PROFILE.md`).
4. **Structural edits summary**:
   - RENAMES (no rating impact, pure clarity/strategy)
   - SPLITS (add entries, do not remove)
   - SECONDARY NEXUS CHANGES (preserve entries)
   - True DELETIONS only (literal VA.gov duplicates)
   - OPTIONAL ADDS
5. **Per-condition review** — merged advocate + skeptic + rebuttal + synthesis output per condition. Lead with the rebuttal for any condition where the skeptic's case seemed strong, so the user sees the counter-argument.
6. **Final filing list** — every change from the starting list, with its reason. Nothing is removed outside Rule 1's three cases.
7. **Cross-cutting pre-filing action checklist** — ranked by importance (blocking / high / medium).
8. **User decision points** — anything that requires the veteran to confirm (e.g., optional adds).
9. **Rating projection** — conservative / expected / optimistic scenarios with §4.26 bilateral factor math.

## Output

Save the plan as:
```
source .venv/bin/activate && python scripts/doc_write.py "./claim-files/va_claim/Condition_Review_Plan.docx" <temp file in claim-workspace/tmp/>
```

Then update the Master Status Report (its filing-reference section included) to reflect the revised structure (call `/update-master-report` if the changes are substantial, or edit in place if only the structural summary needs to change).

Display a summary to the user showing:
- Count of structural edits (renames / splits / secondary changes / optional adds)
- Count of true deletions (should be 0 or 1 — only literal duplicates)
- Top 3 blocking action items
- Personal constraints flag at the top

Leave the file in `./claim-files/`. Do not send it to Drive unless the user asks.
