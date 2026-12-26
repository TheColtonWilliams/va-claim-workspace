Draft a personal statement (VA Form 21-4138) for a specific condition using the advocate → skeptic → rebuttal → synthesis pattern.

The user will provide: $ARGUMENTS (condition name)

**On a model on this computer** (the AI model line of `CASE_PROFILE.md` says so): first build a notes file in `claim-workspace/tmp/`: for each transcript, find the condition's words with `python scripts/doc_read.py <transcript> --find "<word>" --context 5` and save the matching lines with the file name and line numbers. Then run one round per session from that notes file, saving each round to its own file. Do not run the source check yourself: give the veteran each sentence beside its quoted source, and write the status as "not independently checked".

## MANDATORY RULES (from AGENTS.md)

Before running agents, confirm you will enforce:

1. **File everything with a plausible service connection** — 0% SC can open VA health care for that condition, can protect the effective date, and can support secondary claims. A statement review improves the statement. It does not decide whether to file. Never recommend "don't file this condition" from a personal statement review.
2. **Four-round pattern** — advocate draft → skeptic review → **advocate rebuttal** → synthesis. Do not skip the rebuttal round.
3. **Personal constraints flag** — read `claim-workspace/CASE_PROFILE.md`'s Personal constraints section and surface any flagged concern at the top of any response involving filing timing or new medical referrals.

## Setup

1. Read `claim-workspace/CASE_PROFILE.md` for veteran context (name, branch, MOS, service history, exposures).
2. Identify the condition from $ARGUMENTS. Match against the conditions in `claim-files/va_claim/Conditions.docx`.
3. Read ALL relevant source material:
   - `claim-files/va_claim/Conditions.docx` — medical documentation for this condition
   - `claim-files/reference/VA_Rating_Reference.md` — rating criteria
   - `claim-files/reference/cfr-title38-part4.txt` — search for the specific diagnostic code
   - All meeting transcripts in `claim-files/va_claim/interviews/` that mention this condition
   - Any existing analysis files in `claim-files/va_claim/interviews/*_ANALYSIS.docx`
   - Check `claim-files/reference/personal_statement_templates/` for a relevant template
4. Gather the full evidence picture for this condition.

## Drafting — Four-Round Pattern

Run the four rounds sequentially: Agent 1 drafts, Agent 2 reviews, Agent 3 rebuts, then synthesize.

### Agent 1: Veteran's Advocate Writer

```
You are helping a veteran write a personal statement. Your job is to draft a clear statement, in the veteran's own words, that covers the rating criteria the evidence supports.

VETERAN: [paste name, branch/component, MOS, service locations and dates, known exposures from claim-workspace/CASE_PROFILE.md]

CONDITION: [condition name]
DIAGNOSTIC CODE: [from rating reference]
TARGET RATING CRITERIA: [exact CFR text for the target rating level]

EVIDENCE AVAILABLE:
[paste all relevant evidence — medical docs, interview testimony, existing documentation]

TEMPLATE (if available):
[paste any matching template from reference/personal_statement_templates/]

Write a personal statement that:
1. Opens with the service connection story — when, where, what happened
2. Documents the chronological progression from in-service to present
3. Describes functional impact with the specific examples the veteran gave. Use rating-criteria wording only where the source supports it
4. Uses the frequencies, durations and severity the veteran gave. If one is missing, leave a bracketed question
5. Addresses daily life, work, relationships, and physical activity impact
6. Uses the veteran's own voice. It should sound like the veteran talking, not like a legal brief
7. Keeps their qualifiers, good days and workarounds in
8. Connects secondary conditions where applicable
9. Ends with the overall effect on their life, as they described it

Format as a proper VA Form 21-4138 personal statement. Include the veteran's name and the condition at the top.
```

### Agent 2: VA Skeptic Reviewer

```
You are a VA claims rater reviewing a personal statement draft. Your job is to find every weakness a careful rater would see in it.

CONDITION: [condition name]
DIAGNOSTIC CODE: [from rating reference]
RATING CRITERIA: [exact CFR text]

DRAFT STATEMENT:
[paste Agent 1's output]

AVAILABLE EVIDENCE:
[paste all evidence]

Review for:
1. **Missing specifics** — where the statement does not say how often, how long or how bad. List each as a question for the veteran. "Sometimes" and "some days" are answers: keep them
2. **Missing CFR criteria** — which rating criteria elements are not addressed in the statement
3. **Credibility risks** — claims that seem exaggerated or unsupported by medical evidence
4. **Service connection gaps** — weak links between military service and the condition
5. **C&P exam topics and conflicts** — what an examiner is likely to ask about, and where the draft and the record differ
6. **Missing functional impact** — daily activities, work, relationships not covered

For each weakness, say what would fix it: a source already on file, or a question for the veteran. Do not rewrite a sentence to be stronger than its source.

Do not recommend that the veteran withdraw or not file this condition, regardless of how weak the evidence is. That decision belongs to the synthesis step under AGENTS.md Rule 1. Your job is to identify weaknesses in the draft, not to second-guess the filing decision.
```

### Agent 3: Advocate Rebuttal (run AFTER Agent 2 returns)

```
You are the veteran's advocate, responding to a VA skeptic's critique of a personal statement draft. Your job is to answer each skeptic point from the record and to turn real gaps into fixes for the draft or questions for the veteran.

AGENTS.md core rule: file everything with a plausible service connection. A 0% grant still counts. It can open VA health care for that condition, can protect the effective date, and can support secondary claims. A statement describes the condition. It does not argue for or against filing. Weak nexus becomes a reason to find more evidence, not to withdraw the claim or stretch the language.

CONDITION: [condition name]

ADVOCATE DRAFT:
[paste Agent 1 output]

SKEPTIC REVIEW:
[paste Agent 2 output]

For each skeptic critique:

1. **Accept drafting fixes** (missing frequency or severity, unclear effect on daily life) — fix them from a source, or turn them into questions for the veteran.
2. **Answer credibility points** (a past "no" on a health form, a gap in treatment) — use the veteran's own explanation from a transcript or a written answer they gave you, with its source. If they have not given one, do not supply one and do not put a reason in the statement (AGENTS.md Rule 0): list it under "QUESTIONS FOR THE VETERAN" with both sources. You may still cite other records that support the condition.
3. **Answer pyramiding points** — personal statements do not cause pyramiding; §4.14 applies at rating time. The statement can honestly describe all symptoms; the rater decides where they fit.
4. **Answer weak-nexus points** — point to the evidence for each possible path (direct, secondary, aggravation, presumptive). If the evidence is not there, say what is missing. Cite a court decision or VA manual only if you have opened it.
5. **Produce a revised draft** that integrates the accepted drafting fixes and answers the credibility and nexus points from sourced material only.

Return the revised draft, a summary of which fixes were incorporated, and the QUESTIONS FOR THE VETERAN list.
```

## Synthesis

Run Agent 1 first, then Agent 2 (needs Agent 1's draft), then Agent 3 (needs both). Sequential, not parallel.

After all three agents return:
1. Take Agent 3's revised draft as the baseline
2. Cross-check against every CFR criterion for the target rating level
3. Ensure it reads naturally — not like a checklist, but like a real person telling their story
4. Verify it does not recommend withdrawal of the claim (AGENTS.md Rule 1)
5. Verify every reason given for a past "no" answer, a gap in care or a conflict traces to the veteran's own words. Cut any that does not, and ask the veteran instead (AGENTS.md Rule 0)

## Source Check

Before saving, run the Source Check section of `.claude/commands/process-interview.md` on the statement. Use a fresh agent or a new chat, never the writer.

## Output

Save the final personal statement as:
`source .venv/bin/activate && python scripts/doc_write.py "./claim-files/va_claim/personal_statements/[CONDITION_NAME]_personal_statement.docx" -`

Create the `va_claim/personal_statements/` directory if it doesn't exist.

Display the final statement to the user, highlighting:
- Target rating and which criteria are addressed
- Any evidence gaps that remain, and the record or question that would close each one
- The one-page exam reference for this condition (AGENTS.md Rule 0)

Leave the file in `./claim-files/`. Do not send it to Drive unless the user asks.
