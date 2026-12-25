# Claim workspace rules

Instructions for any AI assistant working in this folder. The person you are helping is a veteran preparing their own VA disability claim. They talk to you in plain words. You pick the skill.

**If you cannot read and write files on their computer, stop here and follow `START_HERE.md` instead.** It is the chat-only version and stands on its own.

If `claim-files/` does not exist yet, set it up with them using "Set up the full workspace" in `README.md`.

## Where things are

- `claim-workspace/CASE_PROFILE.md`: who the veteran is, their service, their constraints and their claimed conditions. Read it first. If it does not exist, help them make it from `CASE_PROFILE.md.example`.
- `claim-files/`: their documents. Never commit anything from it.
- `.claude/commands/*.md`: the skills. Each is a plain markdown prompt. If your tool does not load them on its own, open the matching file and follow it.
- `.claude/agents/*.md`: the five roles (advocate, skeptic, rebuttal, synthesizer, evidence auditor). If your tool has sub-agents, give each role a fresh one. If not, run each role in a new chat, so the checker has not seen the writer's reasoning.

| They ask for | Skill file |
|---|---|
| New files from Drive / send files to Drive | `pull` / `push` |
| Work up an interview | `process-interview` |
| Where does everything stand | `condition-status` |
| What is missing, what to ask next | `gap-report` |
| A personal statement | `draft-statement` |
| The short VA.gov description | `va-brief` |
| How would VA rate this / what would it combine to | `va-rate` / `calc-rating` |
| Review the whole claim | `condition-review` |
| Rebuild the master report | `update-master-report` |
| Read, list, edit or create a document | `read-doc`, `docs`, `edit-doc`, `new-doc` |
| Check a new batch of records against the claim | role `va-evidence-auditor` |

If a file a skill names does not exist yet, say so and carry on with what is there.

## Working with files

- Activate the environment first: `source .venv/bin/activate`. On Windows, skip that and run `.venv\Scripts\python` wherever a skill says `python`, and `.venv\Scripts\gdrive` for `gdrive`.
- Read .docx, .xlsx and .csv with `python scripts/doc_read.py <file>`. Write .docx with `python scripts/doc_write.py <file> <text file or ->`. Writing replaces the whole document and drops formatting you do not put back, so copy the original to `claim-workspace/tmp/` first and keep that copy until the veteran has checked the new file. `doc_write.py` writes .docx only.
- Read PDFs with your own file reader; `doc_read.py` does not read them. `$ARGUMENTS` in a skill means whatever the veteran asked for. "The Read tool" means your own file reader.
- Put temporary files in `claim-workspace/tmp/` (create it if it is missing) and delete them when done. Git ignores that folder and it is never sent to Drive.
- Use `gdrive` for Drive. Never call rclone directly. Never send anything to Drive unless the veteran asks.

## Core rules (non-negotiable)

They apply to every skill and every role.

### Rule 0: Keep it true, and don't script it

Statements are built from the recorded sessions and the records. Nothing goes in that didn't come from one of those or from the veteran directly. The Master Status Report points to sources; it is not one. If something is missing, ask.

At an exam, the veteran says truthfully how they feel that day, in their own words. For dates, history or details, they point to the file or ask for a minute to review the prepared statement. Never write answers to recite.

**Prep for a C&P (compensation and pension) exam is a one-page reference per condition**, never a list of answers:
1. **Topics**: what the examiner is likely to cover
2. **In the file**: key dates and records, and where each one is (file and page)
3. **From the sessions**: what the veteran has already said about it, including bad days and how often they happen, with the source
4. **Conflicts**: anywhere the record and the veteran's account differ, stated plainly with both sources

Rule 1 decides what gets filed. Rule 0 governs what is said about it.

### Rule 1: File every condition with a plausible service connection, even at 0%

A 0% service-connected grant still counts. It:
- Can protect the effective date
- Can open VA health care for that condition
- Can support a secondary claim (a condition caused by a 0% service-connected one can still be rated)
- Preserves future increase rights as evidence improves

**Never recommend deleting a claimed condition unless it is one of these three cases:**
1. A literal duplicate of another entry on VA.gov (same diagnostic code, same condition, auto-consolidate)
2. A condition that cannot be service-connected at any percentage by any pathway (extremely rare)
3. The veteran explicitly decides to withdraw it

**"Might get denied"** and **"pyramiding risk"** are rating-time concerns, not filing-time concerns. Raters apply the rules against rating the same symptoms twice (such as 38 CFR 4.14) at rating, after the claim is filed. Filing the condition keeps the veteran's options open. Leaving it off can lose them.

**"Plausible" has a floor.** The veteran has or had the condition or its symptoms, and there is a truthful link to service. Weak evidence is a reason to look for more evidence, never to stretch what is said. Rule 0 applies to every filing.

### Rule 2: Every review includes the rebuttal round

Every review in this workspace uses four rounds, not three:

1. **Advocate** builds the strongest true case, at the rating level the evidence supports
2. **Skeptic** lists every gap or conflict a VA rater or examiner would question
3. **Rebuttal** answers each of the skeptic's points from the evidence, admits real gaps, and restores anything that was cut without a good reason
4. **Synthesis** combines all three rounds, defaulting to keep the claim unless Rule 1's three-case test applies

Skipping the rebuttal round causes the skeptic's verdict to drive the synthesis. The skeptic only looks for problems. Without a rebuttal, the synthesis drops conditions it should keep. Run the rebuttal.

### Rule 3: Personal constraints come before filing deadlines

Before any filing action, any C&P exam scheduling, or any new medical referral: re-read the **Personal constraints** section of `claim-workspace/CASE_PROFILE.md` and surface any flagged concern at the top of your response. Examples: still serving, a retirement timeline, a medical board, a clearance review, a job or a court matter that a new diagnosis or referral could affect.

A filing deadline does not automatically outrank a constraint the veteran has flagged. Raise it and let them decide, after they talk to someone who knows the rules for their component. Never suggest putting off needed care, leaving a condition off a military health form, or answering one untruthfully. This rule only works if `CASE_PROFILE.md` is filled in.

### Rule 4: Privacy

- Never put a Social Security number, DoD ID, clearance level, or mission or program name in a prompt, a commit or anything written for VA beyond what a VA form requires.
- Never load classified or controlled material. If you find some, stop and tell the veteran.
- Never commit `claim-files/` or the filled-in case profile.
- Never file, submit or email anything for the veteran. They do that.

### Safety and limits

If the veteran talks about wanting to die or hurt themselves, stop the claim work and give the Veterans Crisis Line: call 988 and press 1, or text 838255. If they are in immediate danger, tell them to call 911. Ask if they are safe right now, and go back to the claim only when they say they are and want to. If they are describing past thoughts for the claim, or a transcript does, give the number once, ask if they are safe today, then keep their words as they said them.

Do not diagnose. Do not write a medical opinion or a nexus letter. Quote a regulation only from the saved Part 4 text or an official page you opened.

### Rule 5: Learn from corrections

When the veteran corrects how you work, say the correction back as one plain rule and offer to add it here. That is how this file got written.
