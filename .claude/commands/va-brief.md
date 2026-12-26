Generate the 400-character VA.gov submission description for a condition, then run an independent source check on it.

The user will provide: $ARGUMENTS (condition name, or "all" for every condition)

**On a model on this computer** (the AI model line of `CASE_PROFILE.md` says so): one condition per run, never `all`. Count the characters with `python -c "import sys; print(len(open(sys.argv[1], encoding='utf-8').read().strip()))" <file>`, not by eye. Do not run the source check yourself: give the veteran the description beside the lines it came from, and write the status as "not independently checked".

## Instructions

1. Read `claim-workspace/CASE_PROFILE.md` for service dates and locations. Its exposures list and its "How it connects to service" column tell you where to look. They are not sources for a brief.
2. Read the conditions doc: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/va_claim/Conditions.docx"`
3. Read the VA Rating Reference: `claim-files/reference/VA_Rating_Reference.md`
4. Check for any existing analysis files in `claim-files/va_claim/interviews/*_ANALYSIS.docx`
5. If a personal statement exists in `claim-files/va_claim/personal_statements/`, read it for context.
6. Find the sources each brief will rest on: the session transcripts in `claim-files/va_claim/interviews/` that mention the condition, the veteran's written answers (any file of them under `claim-files/va_claim/`, and anything they typed in this conversation), and the records in `claim-files/medical_records/` and `claim-files/military_records/`. The analysis files, the personal statements and the Master Status Report are drafts built from those sources. Use them to find the source, never in place of it.

## For Each Condition

Determine the causation type:
- **Direct**: "My condition was caused by an injury or exposure during my military service."
- **Secondary**: "My condition was caused by another service-connected disability I already have."
- **Presumptive (PACT Act)**: Direct, but flag the presumptive basis.
- **Pre-existing aggravation**: "My condition existed before I served but got worse because of my military service."
- **Not determined**: no source gives an in-service event, exposure, onset or primary condition. Say so. Do not pick a type for the veteran.

The causation type is the VA.gov option the sources point to. The veteran picks it, not you. Under the brief, say what the type rests on: the in-service event, exposure or onset, and its source. If the veteran has not said in their own words what they believe caused the condition, say that and ask.

Then draft the 400-character brief description. The brief must:
1. State the specific in-service cause (event, injury, exposure, or primary condition) if a source gives one. If none does, state none. Do not write "caused by" unless a source says it
2. Include dates and locations where a source gives them. If a date, place or diagnosis comes from a record and not from the veteran's own words, name the record and use its words ("The sick call note of <date> records ..."). Do not put it inside the veteran's sentence or write it as something they remember
3. Say only what a record, a transcript or the veteran supports. Anything else stays out of the brief and goes under it as a question for the veteran
4. For secondary claims: name the primary service-connected condition
5. For National Guard / Reserve components: reference Line of Duty, active duty orders, or specific drill/training periods
6. For presumptive (PACT Act): mention the qualifying location and time period

## Quality Check

For each brief:
- Count every character of the text that will be pasted, spaces and punctuation included (must be ≤ 400). Count with a tool, not by eye. Do not start the brief with the condition name unless the veteran asks for it
- Verify it answers the VA.gov question as far as the sources allow
- Check that it states the causal link the sources support, and nothing stronger
- Flag if the connection is weak and say what evidence is missing

## Source Check (run before any brief is shown as final or saved)

A brief is pasted into VA.gov as written, so it gets the same independent check as a personal statement (AGENTS.md Rule 0). The writer does not check its own work.

1. Run the Source Check section of `.claude/commands/process-interview.md` on the briefs. Use a fresh agent or a new chat, never the writer. With no sub-agents, save the briefs to `claim-workspace/tmp/` under the heading "Unchecked draft" and ask the veteran to open a new chat, point it at that file and this section, and bring its answer back. Use that section's checker prompt word for word and change only these two parts:
   - **DRAFT TO CHECK**: each brief, with its condition name and causation type.
   - **SOURCES**: every session transcript in `claim-files/va_claim/interviews/`, the veteran's written answers (pasted word for word, or "none"), the records in `claim-files/medical_records/` and `claim-files/military_records/`, and `claim-workspace/CASE_PROFILE.md` for service dates and locations only. The analysis files, the personal statements and the Master Status Report are not sources.

   Add two things for it to look for: a date, place, event or cause that appears in the brief but in no source, and a hedge at the end of the veteran's sentence that the brief dropped ("or so", "give or take", "something like that"). Tell the checker to list each source folder itself and open every file in it. Do not add examples from this case or tell the checker what you expect it to find. You may put the workspace path and the command for reading a .docx above the prompt. Add nothing else.
2. For "all", check in batches of about five conditions, each with its own fresh checker, so every source gets opened.
3. Fix every failure the way that section says: restore the veteran's wording, add the missing qualifier, or cut the words. Never fix one by adding a claim. Copy restored words from the source itself, not from the checker's suggested correction.
4. Run a second fresh checker on the corrected briefs. Give it each brief with its causation type and status and the notes and questions written under it, and add this to its prompt: "The notes under a brief are not pasted into VA.gov, but check them too. A conflict that the notes already state, with both sources quoted correctly, on a brief marked CONFIRM FIRST, is not a new failure: say you confirmed it. A question for the veteran passes unless it misstates its source, offers an answer, or says which answer would help the claim." If it reports a failure in the text of a brief, fix it the same way, recount, and run one more fresh checker on that brief only, with the same things you gave the second. Stop after the third check: anything still open goes under the brief as a question and the brief is marked **CONFIRM FIRST**. If it reports a failure only in the notes, fix the notes from the source and say in that brief's status what changed. That needs no further check. If it reports no failure in the text of a brief, leave that text as it is: change it only when a checker reports a failure in it or the veteran asks.
5. A brief differs from a statement in these ways. They replace that section's rule about adding a bracket inside the text:
   - **No notes inside the brief.** It is pasted as written. Where a record, another session or another answer in the same session conflicts with it, keep the veteran's words, write the conflict under the brief with both sources, and mark the brief **CONFIRM FIRST**. Do not add a sentence about the conflicting record yourself, and do not write an explanation for it. Tell the veteran the brief does not mention that record and that whether it should is their decision.
   - **Cuts become questions.** Where words are cut because no source supports them, list the cut under the brief with a neutral question for the veteran. A neutral question does not offer an answer or say which answer would help the claim. If it quotes the veteran, it gives the whole answer, the question that came before it, and the timestamp. Ask an open question: "What, if anything, do you believe caused it?" Do not ask whether something in service caused it, and do not read a record's or a draft's wording back and ask if it is right. A cut is something taken out of a brief you wrote. Words in an analysis file or AI notes that you never put in a brief are not cuts: say once under the brief that they were left out and why.
   - **Never fill a gap to keep the causal link.** An in-service cause has a source when a record or the veteran's own words place the event, exposure or first symptoms in service. If it has none, the brief says only what is sourced, the missing link goes to the veteran as a question, and the brief is marked **CONFIRM FIRST**. If nothing sourced is left, write "No sourced brief yet" in place of the brief and list the questions. Either way the condition stays in the output and in the saved document (AGENTS.md Rule 1).
   - **Count again.** Recount the characters after every correction. If a restored qualifier pushes the brief past 400, cut one whole detail to make room and list it under the brief. Do not drop or reword a qualifier, do not trim words out of the veteran's sentences, do not move a sentence next to a record it is not about, and keep the veteran's sentences in the order they said them. A word that only answers the interviewer or opens the sentence ("Yeah,", "No,", "Well,") may be left out: list it under the brief. Never leave out a word that says how sure, how often, how bad or when ("I think", "maybe", "around", "some days").
   - **Missing pages.** If a record says "page 2 of 4" and the other pages are not on file, say so under the brief as a limit of the check and list the pages as missing evidence. A missing page is not an explanation.
6. **After the veteran answers.** Their answer is a source: save it in their own words with the date. Change the brief only as they say, recount, and run a fresh checker on the changed brief. Remove **CONFIRM FIRST** only after the veteran has seen the conflict or question with its sources and has said what the brief should say.

## Output

Display each condition with:
- Causation type (direct/secondary/presumptive/aggravation, or not determined)
- The 400-character brief, on its own lines, with no quotation marks or label around it
- Character count
- Strength rating. It describes the evidence on file and does not predict what VA will decide. STRONG: a record shows the in-service event, exposure or onset, a record shows the condition now, and no source conflicts. ADEQUATE: the in-service part or the condition now rests on the veteran's account alone, or a conflict is open. If two labels fit, use the lower one. WEAK: no source gives an in-service event, exposure, onset or primary condition
- If WEAK: what evidence is missing
- Source check: **PASSED**, **CORRECTED** (say what changed) or **CONFIRM FIRST** (the conflict or question, with its sources). A brief that was corrected and is also CONFIRM FIRST shows CONFIRM FIRST and still says what changed
- Missing pages and open questions, as written under the brief

Under the list, say how many source-check failures were found, how many were fixed by restoring the source's words, how many were cut for lack of a source, how many details were cut for length, and how many are left open as CONFIRM FIRST. Count failures in the notes apart from failures in brief text. List each cut. Report only checks that ran: if a check could not be run, write "second check not run" or "third check not run" in that brief's status and do not show it as PASSED. A recheck by the writer is not a source check. Remind the user that each brief is a draft: they read it and correct it before pasting it into VA.gov.

If $ARGUMENTS is "all", also save every brief to a single document, including the CONFIRM FIRST ones. Put the status on its own line above each brief and the notes and questions under it, so no brief can be copied without its mark:
`source .venv/bin/activate && python scripts/doc_write.py "./claim-files/va_claim/VA_Gov_Briefs.docx" -`

## Context
Read service dates and locations from `claim-workspace/CASE_PROFILE.md` before drafting any brief. An exposure, event or cause goes in a brief only if a transcript, a record or the veteran's written answer supports it.
