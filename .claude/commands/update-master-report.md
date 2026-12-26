Rebuild the Master Status Report from all source evidence, meeting notes, analyses, and CFR criteria.

This skill regenerates the entire Master Status Report from scratch using ground-truth sources. It does not append — it replaces the report with a clean, current, comprehensive version.

**On a model on this computer** (the AI model line of `CASE_PROFILE.md` says so): do not run this skill. It reads every analysis and record and writes a report larger than a small model can hold. Say so, and offer `condition-status` or `gap-report`.

## Step 1: Read ALL Source Material

Copy every source-check status forward exactly as it was written. "Not independently checked" stays "not independently checked": never write it as PASSED.

Read every source below. Use `source .venv/bin/activate && python scripts/doc_read.py <path>` for .docx/.xlsx/.csv files and your own file reader for .pdf/.md/.txt files (or `doc_read.py` if you have none).

### Case Profile
- `claim-workspace/CASE_PROFILE.md` — veteran name, branch, MOS, service history, personal constraints, current conditions list

### Legal Reference
- `claim-files/reference/VA_Rating_Reference.md` — diagnostic codes and rating criteria quick reference
- `claim-files/reference/cfr-title38-part4.txt` — full CFR text (search for specific diagnostic codes as needed during analysis)

### Current Working Documents
- `claim-files/va_claim/Conditions.docx` — master conditions inventory
- `claim-files/va_claim/Disability_Tracker.xlsx` — tracker spreadsheet
- `claim-files/reference/Interview_Guide.docx` — interview structure and session plan

### All Meeting Analyses
Read every `*_ANALYSIS.docx` file in `claim-files/va_claim/interviews/`. These contain the advocate and skeptic findings for each condition.

### All Evidence Audits
Read every `*_EVIDENCE_AUDIT.docx` file in `claim-files/va_claim/interviews/` and `claim-files/medical_records/`. These cross-reference testimony against actual medical records.

### Medical Documentation
- Read any comprehensive health-summary PDF in `claim-files/medical_records/` (most recent)
- List all files in `claim-files/medical_records/military/` for reference (don't read all — note what's available)
- Note what's in `claim-files/reference/exposure_reports/` (public reports relevant to where the veteran served)
- List `claim-files/va_claim/va_letters/`, `claim-files/va_claim/statements_from_others/` and `claim-files/va_claim/photos/`, and read the ones that bear on a claimed condition. Always read a VA decision letter.

### Personal Statement Templates
List files in `claim-files/reference/personal_statement_templates/` — note which conditions have templates available.

### External Reference (optional)
Check `claim-files/reference/external/` for any guidance documents from other veterans, VSOs, or accredited representatives you've collected.

## Step 2: Build the Report

Using ALL the evidence gathered above, rebuild the Master Status Report with these sections. Every claim must be grounded in actual documents you just read — do not carry forward stale information from memory.

### HEADER
```
VA DISABILITY CLAIM — MASTER STATUS REPORT
[Veteran name] | [Branch/Component] | [MOS/Rate]
Report Generated: [today's date]
Form 21-526EZ Deadline: [from CASE_PROFILE.md, if any]
```

### EXECUTIVE SUMMARY
- Total conditions claimed (count from Conditions doc)
- How many meetings analyzed (count *_ANALYSIS.docx files)
- How many evidence audits done (count *_EVIDENCE_AUDIT.docx files)
- Structured interview session progress (map meetings to the sessions in the Interview Guide)
- Personal statements drafted (check for va_claim/personal_statements/ directory)
- VA.gov briefs written (check `va_claim/VA_Gov_Briefs.docx` first, then the analyses)
- Combined rating estimates (conservative/expected/optimistic — use VA math from the analyses)
- Document inventory (count all analysis, audit, and evidence files)

### VA.GOV FILING REFERENCE — For Each Condition on the Filing

This section is the part of the report the veteran acts on. It mirrors the VA.gov Form 21-526EZ Step 2 (Conditions) workflow and must be ordered to match the veteran's current VA.gov Conditions list. Pull the current filing order from the most recent paste in the conversation history or from the veteran's VA.gov application. If the order is unknown, ask the user to paste their current conditions list before generating this section.

For EACH condition in the filing order, emit one block with exactly these elements:

1. **Heading**: `N. <exact VA.gov condition name> — Select (A|B|C|D) <label>`
   - `(A) Direct` — "My condition was caused by an injury or exposure during my military service"
   - `(B) Secondary` — "My condition was caused by another service-connected disability I already have"
   - `(C) Aggravated` — "My condition existed before I served in the military, but it got worse because of my military service"
   - `(D) VA care` — "My condition was caused by an injury or event that happened when I was receiving VA care"

2. **For (B) Secondary only**: State which primary service-connected disability to select from the VA.gov dropdown when prompted.

3. **Flag lines (when applicable)**:
   - `**NOTE**`: conditions likely to be rated together
   - `**WARNING**`: high denial risk requiring the user's attention before submission
   - `**MISSING**`: something the description must include and does not
   - `**DECISION NEEDED**`: conditions requiring a user choice before filing
   - `**KEY EVIDENCE**`: non-obvious records already in the file that should be used

4. **The 400-character brief description** — for the VA.gov "Please briefly describe" box. Must:
   - Be under 400 characters (hard limit; VA.gov truncates)
   - Include specific dates, providers, facilities, and document names where available
   - Use rating-criteria wording only where the source supports it
   - Cite the strongest record tying it to service, with its date
   - Be as strong as the source and no stronger. Keep the veteran's qualifiers and workarounds

5. **Character count**: `(character count: N)` — show the exact count so the user can verify it fits

6. **Alternatives (when applicable)**: If the condition has multiple viable nexus theories, show an `**ALTERNATIVE — file additionally as (B) Secondary**` block with a second 400-char brief. Only include when a second theory meaningfully strengthens the claim.

### CROSS-CUTTING ISSUES
Identify issues that affect MULTIPLE conditions. Pull these from:
- Evidence audit findings that appear across multiple audits
- Patterns in the analyses
- Any IMMEDIATE actions flagged in recent analyses
- Anti-combination and pyramiding rules from CFR that affect the claim strategy

### INTERVIEW SESSION STATUS
Map each meeting to the sessions in `Interview_Guide.docx`.

For each session: status (DONE/PARTIALLY DONE/NOT STARTED), which meeting(s) covered it, key findings, and remaining gaps from the analyses.

### CONDITION DETAILS (Tiered)
For EACH condition, organize into tiers based on evidence strength:
- **Tier 1: Strong evidence** — strong evidence, low denial risk
- **Tier 2: Good evidence** — good evidence, some gaps
- **Tier 3: Needs Work Before Filing** — evidence gaps must be filled
- **Tier 4: High Risk** — high denial risk. Still filed (AGENTS.md Rule 1); say plainly what is missing

For each condition include:
1. **Diagnostic Code** | **Target Rating** | **Realistic Rating** | **Denial Risk**
2. **Status**: READY / NEAR READY / GAPS / BLOCKED
3. **Evidence FOR**: From analyses, audits, and medical records — cite specific documents
4. **Evidence AGAINST**: From skeptic analyses and evidence audits — cite specific contradictions
5. **Documentation status**: Diagnosed (Y/N) | In Records (Y/N) | Interviewed (Y/N with meeting #) | Personal Statement (status) | VA.gov Brief (status)
6. **CFR Rating Criteria**: The specific criteria from the CFR for the target rating level
7. **Action Items**: Prioritized, specific, actionable — pulled from analyses
8. **C&P Exam Reference** (AGENTS.md Rule 0): Likely topics, key dates and records with file and page, what the veteran has already said with its source, and any conflicts between the two. If an older analysis contains suggested or "optimal" answers, do not carry them over
9. **Secondary Connections**: How this condition links to others
10. **Pyramiding/Anti-Combination Notes**: Any rating combination restrictions from CFR

### IN THE RECORDS BUT NOT ON THE LIST
List each diagnosis or symptom a record or transcript names that is not on the claim, with file and page, as a question for the veteran. Per AGENTS.md Rule 1, nothing is removed here except under the three Rule 1 exceptions.

### STRATEGIC NOTES
- Cascading injury chains identified in analyses
- Conditions that could each be secondary to the other
- Anti-combination rules that apply
- Presumptive vs direct service connection strategies

### MASTER ACTION ITEMS — PRIORITY ORDER
Consolidate ALL action items from ALL analyses into a single prioritized list:
- **IMMEDIATE** (this week)
- **SOON** (next 2-4 weeks)
- **INTERVIEW SESSIONS** (schedule remaining sessions)
- **BEFORE C&P EXAMS**

### DECISIONS NEEDED FROM THE USER
List all open decisions identified in analyses.

### REFERENCE: DOCUMENT INVENTORY
List all analysis, audit, and evidence files with paths.

## Step 3: Write the Report

Save as:
```
source .venv/bin/activate && python scripts/doc_write.py "claim-files/va_claim/Master_Status_Report.docx" -
```

Pipe the complete report content through stdin.

## Step 4: Display Summary

Show the user:
1. What changed since the last report (new meetings, new evidence, updated conditions)
2. Top 5 most urgent action items
3. Any new cross-cutting issues discovered
4. Current combined rating estimate
5. Flag any conditions where the VA.gov filing reference is missing because the filing order is unknown

## Rebuild rules

This report is rebuilt repeatedly as new evidence develops. Every rebuild must:

- **Replace, not append** — never carry forward stale content. Read all source files fresh each time.
- **Preserve the VA.gov filing order** — if the user has previously pasted their VA.gov Conditions list, use that exact order. If not, ask them to paste it before generating the filing reference.
- **Auto-populate the VA.gov filing reference** for every condition on the filing. Copy each 400-char brief from `claim-files/va_claim/VA_Gov_Briefs.docx` when the `va-brief` skill has saved one, with its source-check status (PASSED, CORRECTED or CONFIRM FIRST) on the line above it. Otherwise copy it from the analyses and label it "not source-checked by va-brief". If neither has a brief, say so and point to the `va-brief` skill. Do not draft one here.
- **Integrate newly analyzed conditions** into both the tiered Condition Details section AND the VA.gov filing reference. Never leave a condition in the "not analyzed" state — if a condition is on the filing but has no analysis, research it inline or flag it as a blocking action item.
- **Update condition counts** in the Executive Summary to reflect the current state.
- **Correct stale information** from prior reports (e.g., if a "not analyzed" flag existed but the condition is now analyzed, remove the flag and move the condition into the appropriate tier).

Leave the file in `./claim-files/`. Do not send it to Drive unless the user asks.
