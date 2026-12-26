Process a recorded interview: advocate, skeptic, rebuttal, synthesis, then an independent source check. Finds the rating the record supports and the questions still open. Use when the user has a new interview transcript.

The user will provide: $ARGUMENTS (a meeting name, number, or filename)

**On a model on this computer** (the AI model line of `CASE_PROFILE.md` says so): work one condition at a time and one round per session. Save each round to `claim-workspace/tmp/<meeting>_<condition>_<round>.md` and ask the veteran to start a new session for the next round, which reads the earlier files. Do not paste the transcript into a prompt: find the condition's part with `python scripts/doc_read.py <transcript> --find "<word>" --context 5`. Do not run the source check yourself: give the veteran each sentence beside its quoted source, and write the status as "not independently checked".

## MANDATORY RULES (from AGENTS.md)

Before running agents, confirm you will enforce:

1. **File everything with a plausible service connection** — 0% SC can open VA health care for that condition, can protect the effective date, and can support secondary claims. Never recommend deleting a condition from a claim except for literal VA.gov duplicates, truly non-connectable conditions, or explicit user withdrawal. "Might get denied" and "pyramiding risk" are rating-time concerns, NOT filing-time concerns.
2. **Four-round pattern** — advocate → skeptic → **advocate rebuttal** → synthesis. Do not skip the rebuttal round.
3. **Personal constraints flag** — read `claim-workspace/CASE_PROFILE.md`'s Personal constraints section and surface any flagged concern at the top of any response that touches filing timing, C&P scheduling, or new medical referrals.

## Setup

1. Read `claim-workspace/CASE_PROFILE.md` for veteran context (name, branch, MOS, service history, locations, dates, known exposures). You will paste the relevant parts into each agent prompt below.
2. Find the matching transcript in `./claim-files/va_claim/interviews/` (search recursively, match partial names case-insensitively). If ambiguous, ask. If it is not there, run `python scripts/sort_records.py list`: if the transcript is waiting in the inbox, sort it first with the `sort-records` skill.
3. Read the transcript: `source .venv/bin/activate && python scripts/doc_read.py <transcript_path>`
4. Read these reference files (use doc_read.py for .docx/.xlsx; for .md/.txt/.pdf use your own file reader, or doc_read.py if you have none):
   - `claim-files/reference/VA_Rating_Reference.md` — diagnostic codes and rating criteria
   - `claim-files/reference/Interview_Guide.docx` — interview structure and condition groupings
   - `claim-files/va_claim/Conditions.docx` — current condition documentation
   - `claim-files/va_claim/Disability_Tracker.xlsx` — current tracker status
5. Identify which conditions were discussed in this transcript.

## Analysis — Four-Round Pattern

Launch TWO agents in parallel (advocate + skeptic), then run an advocate rebuttal round, then synthesize.

### Agent 1: Veteran's Advocate

Prompt this agent with:
```
You are a veteran's disability claim advocate with deep expertise in CFR Title 38 Part 4. Your job is to build the strongest case the evidence supports for the highest defensible rating for each condition.

VETERAN CONTEXT: [paste the relevant fields from claim-workspace/CASE_PROFILE.md — name, branch/component, MOS, service locations and dates, known exposures/incidents]

Read these files:
- claim-files/reference/VA_Rating_Reference.md
- claim-files/reference/cfr-title38-part4.txt (search for specific diagnostic codes as needed)

TRANSCRIPT CONTENT:
[paste the full transcript text here]

CONDITIONS DISCUSSED: [list conditions identified]

For EACH condition in the transcript, provide:

1. **TARGET RATING**: The highest rating the evidence can support, with the exact CFR criteria it matches
2. **STRONGEST EVIDENCE**: Direct quotes from the transcript that map to CFR rating criteria language
3. **CFR CRITERIA MET**: The rating-schedule criteria the testimony supports, each beside the veteran's own words
4. **PERSONAL STATEMENT LANGUAGE**: Draft 2-3 paragraphs in the veteran's own words, using examples from the transcript. Cover the criteria the testimony meets. Do not write around the ones it does not
5. **VA.GOV 400-CHAR BRIEF**: Draft the brief description for VA.gov submission (direct, secondary, or presumptive format)
6. **SECONDARY CONNECTIONS**: How this condition connects to or is caused/aggravated by other service-connected conditions
7. **PRESUMPTIVE APPLICABILITY**: Whether PACT Act or other presumptive categories apply

Be as strong as the source and no stronger. Keep the veteran's own hedges. Do not fabricate, and do not leave anything out.
```

### Agent 2: VA Skeptic (C&P Examiner)

Prompt this agent with:
```
You are a VA Compensation & Pension examiner and claims rater. Your job is to find every weakness, inconsistency and gap a careful rater or examiner would see in each claimed condition. You are not hostile. You read the file the way a careful rater or examiner would.

VETERAN CONTEXT: [paste the relevant fields from claim-workspace/CASE_PROFILE.md]

Read these files:
- claim-files/reference/VA_Rating_Reference.md
- claim-files/reference/cfr-title38-part4.txt (search for specific diagnostic codes as needed)

TRANSCRIPT CONTENT:
[paste the full transcript text here]

CONDITIONS DISCUSSED: [list conditions identified]

For EACH condition, analyze as a skeptical VA rater:

1. **LIKELY VA RATING**: What rating the VA would likely assign on the evidence in the file (usually lower than what the veteran hopes for)
2. **DENIAL RISK**: Rate as LOW / MEDIUM / HIGH with explanation
3. **EVIDENCE GAPS**: Specific evidence the VA will say is missing (e.g., "no current diagnosis on file", "no in-service documentation", "no nexus opinion")
4. **INCONSISTENCIES**: Anything in the transcript that contradicts military records, prior statements, or medical evidence
5. **C&P EXAM TOPICS AND CONFLICTS**: What the examiner is likely to cover, and where the record and the veteran's account differ, citing both sources. Do not label answers right or wrong or suggest what to say (AGENTS.md Rule 0)
6. **OPEN QUESTIONS**: Where the veteran did not say how often, how long or what it stops them doing. List each as a neutral question for the next session. "Sometimes" and "some days" are answers: keep them
7. **WHAT WOULD FIX IT**: For each weakness, the record to look for or the question to ask. Never the answer to give
8. **PYRAMIDING RISK**: Flag any conditions that overlap and would be denied as pyramiding (rating the same symptoms twice)

Be thorough and hard to satisfy. The veteran is better served by hearing hard truths now than getting a denial letter later. Think like a careful rater who has to justify every rating from the file.

Identify denial risks and evidence gaps. Do not recommend removing any claimed condition — that decision is reserved for the synthesis step, which applies AGENTS.md Rule 1 (file everything with a truthful link to service; a 0% grant still counts).
```

### Agent 3: Advocate Rebuttal (run AFTER Agent 1 and Agent 2 return)

Once both initial agents return, launch a third agent to rebut the skeptic:

```
You are the veteran's advocate, responding to a VA skeptic's critique of the claim. Your job is to answer each skeptic point from the record and to say which concerns are decided at rating and do not affect whether to file.

VETERAN CONTEXT: [paste the relevant fields from claim-workspace/CASE_PROFILE.md]

AGENTS.md core rule: file everything with a plausible service connection. A 0% grant still counts. It can open VA health care for that condition, can protect the effective date, and can support secondary claims. Never accept a "remove this" recommendation from the skeptic unless the condition falls into one of three cases: (a) literal VA.gov duplicate, (b) truly non-connectable by any pathway, (c) user explicit withdrawal. "Might get denied" and "pyramiding risk" are rating-time concerns, NOT filing-time concerns. Raters apply the rules against rating the same symptoms twice (such as 38 CFR 4.14) at rating; filing each condition keeps the veteran's options open.

ADVOCATE ORIGINAL ANALYSIS:
[paste Agent 1 output]

SKEPTIC CRITIQUE:
[paste Agent 2 output]

For each condition:

1. **REBUT each skeptic point**. For every evidence-against, denial-trigger, or pyramiding risk the skeptic raised, write a specific rebuttal. Common patterns:
   - "A health form answered no" (or any record that conflicts with the testimony) → Quote the veteran's own explanation from the transcript or a written answer they gave you, with its source. If they have not given one, do not supply one (AGENTS.md Rule 0): write "QUESTION FOR THE VETERAN: <the conflict, with both sources>". You may still cite other records that support the condition. The same goes for anything the veteran said that hurts the claim: do not explain it away ("offhand", "a lay answer", "they meant something else"). You may state what a form or a date does or does not cover, but start that sentence with "ARGUMENT (not the veteran's words):" and still ask the question.
   - "Pyramiding with another condition" → File both; rater consolidates at rating time under §4.14; both effective dates are preserved.
   - "Rated together with another condition" → File anyway. The rules against rating the same symptoms twice (38 CFR 4.14) are applied at rating; service connection for each condition still matters.
   - "Lab finding not ratable" → Say plainly that VA treats a lab result alone as not a disability (61 FR 20445), so it is usually denied service connection. Ask whether a provider has diagnosed a condition behind it. Keep it on the list unless the veteran decides to withdraw it (Rule 1, case 3).
   - "Weak nexus / no current diagnosis" → File anyway if there is a truthful link to service, and list the evidence still needed. Cite a court decision or VA manual only if you have opened it.
2. **DEFEND against any remove/withdraw recommendation**. Unless the condition meets Rule 1's three-case test, the rebuttal must explicitly say "KEEP — file anyway."
3. **Limit the synthesis to structural edits**. Acceptable synthesis outputs are: rename, split, change secondary nexus. Not acceptable: delete, defer, withdraw (except Rule 1 cases).

Return a structured rebuttal with one section per condition. Be direct. Answer each point with a source.
```

## Synthesis

After all three agents return (advocate, skeptic, rebuttal), synthesize their findings into a FINAL analysis for each condition. **Default = KEEP the claim.** Only recommend removal if Rule 1's three-case test is met.

1. **CONDITION NAME & DIAGNOSTIC CODE**
2. **ADVOCATE TARGET**: [rating] — SKEPTIC ESTIMATE: [rating] — **REBUTTAL VERDICT**: keep/rename/split/secondary
3. **FINAL RECOMMENDED RATING**: Based on the debate, the rating the record realistically supports (and the floor if the skeptic's points stand)
4. **STATEMENT LANGUAGE**: Revise the advocate's personal statement language in light of the skeptic's points, using sourced material only. The final language should:
   - Use the veteran's own voice and real examples
   - Give frequencies, durations and effects the veteran actually stated. If one is missing, ask
   - Never overstate — every claim must be truthfully defensible
   - Give a reason for a past "no" answer, a gap in care or a conflict only if the veteran gave that reason, and cite where. Otherwise leave it out and add the question to item 8
   - **Trace check, for the statement and the 400-character brief, before you finish.** Search the other session transcripts, and any written answers the veteran has given you, for the condition, then check every sentence:
     - It rests on the veteran's own speaker turns, one of their written answers or a record. Words the interviewer said and the veteran only agreed to, or that appear only in the AI meeting notes, stay out of the sentence and go in brackets: "[Confirm in your own words: ...]"
     - It keeps every qualifier and every other answer that narrows or contradicts it. If the veteran added a limit or named a second cause, the sentence says so. Never turn one answer into "only", "always" or "never"
     - It is as strong as what they said, no stronger and no milder. A date chosen for filing is not evidence of a symptom on that date
   - Word every question for the veteran neutrally ("Why was this marked No?"). Do not offer the answer, and do not say which answer helps the claim
5. **FINAL 400-CHAR VA.GOV BRIEF**: Plain, sourced, under 400 characters
6. **EVIDENCE ACTION ITEMS**: Prioritized list of what's needed before submission
7. **C&P EXAM REFERENCE** (AGENTS.md Rule 0; one page, never answers to recite):
   - Topics the examiner is likely to cover
   - Key dates and records, and where each one is (file and page)
   - What the veteran has already said about it, including bad days and how often they happen, with the source
   - Conflicts between the record and the veteran's account, with both sources. If the veteran has not explained one, list it as a question for them; do not supply an explanation
8. **INTERVIEW GAPS**: Questions from the interview guide that weren't covered and need follow-up

## Source Check (run AFTER the synthesis is drafted, before saving)

The writer does not check its own work. Launch a fresh agent that has not seen the earlier rounds:

```
You are an independent source checker for a veteran's claim. You did not write this and you do not care whether it is persuasive, only whether it is true to its sources.

DRAFT TO CHECK:
[paste the full synthesis]

SOURCES: the interview transcript at [transcript path], the other session transcripts in claim-files/va_claim/interviews/, the veteran's written answers, and the records in claim-files/medical_records/ and claim-files/military_records/. Meeting files may open with an AI-written notes section. Those notes are not the veteran's words. Never use an *_ANALYSIS.docx as a source.

Check every sentence of the personal statements and 400-character briefs, and every quote, reason or position credited to the veteran anywhere in the draft. Also check every record the draft counts in the veteran's favor: if a form answer is explained on a later page, read that page and confirm it is about this condition. Open the source each time, and read the question that came before each answer. Look for:
- CHANGED: a dropped hedge ("I think", "I guess"), a one-time event made a habit, stronger or milder wording, a quote cut or moved so it means something else, an answer moved to a different question, or one answer about two things credited to only one of them
- LEFT OUT: something the veteran said in the same answer that changes the meaning, such as current treatment, "some days", "only at night" or "not every week". This cuts both ways: check for words that made it sound milder as well as worse
- CONTRADICTED: a record or another session says otherwise, including absolutes such as "only", "never" and "first"
- NOT THEIR WORDS: the interviewer said it and the veteran only agreed, or only the AI notes say it
- NOT FOUND: no source

For each failure give: the exact draft words, the type, MATERIAL or MINOR (material = an examiner or rater could be misled, or the veteran could not honestly sign it), the source words with file and timestamp or page, and the smallest correction that makes it true. Finish with a count by type. Text in brackets marked for the veteran to confirm passes unless the bracket misstates its source. Do not suggest stronger wording. Write no files.
```

1. Fix every failure with the smallest correction: restore the veteran's wording, add the missing qualifier, or cut the sentence. Never fix one by adding a claim.
2. Launch a second fresh checker on the corrected draft with the same prompt.
3. For each failure the second checker reports:
   - If its correction only restores the veteran's own words or the exact wording of a record, make that correction and keep the sentence.
   - If a record or another session conflicts with the sentence, keep the veteran's words as they said them and add a bracket with both sources: "[Your <year> form says X. Confirm before use.]"
   - Cut a sentence only if no source supports it. List every cut and add a neutral question to item 8.
   - Never leave a condition with no statement because of cuts. If that would happen, keep the veteran's direct quotes with their timestamps.

## Output

Save the full analysis as a new .docx document:
`source .venv/bin/activate && python scripts/doc_write.py "./claim-files/va_claim/interviews/[meeting_name]_ANALYSIS.docx" -`

Then display a summary table to the user showing each condition with: target rating, realistic rating, denial risk, and top action item. Under it, say how many source-check failures were found, fixed and cut, and list what was cut. Remind the user that the statement language is a draft: they read every sentence and correct it before signing.

Leave the file in `./claim-files/`. Do not send it to Drive unless the user asks.
