# VA claim workspace

A template for building an honest VA disability claim by talking it through with
an AI assistant, one round at a time.

This is a method first and a set of files second. It came out of one veteran
working one real claim. Each round showed what was missing, and each correction
became a rule. None of that veteran's records or conditions are in here. You
start empty and grow your own.

Prefer pictures? The [illustrated field guide](https://claude.ai/artifact/Tu5gTgiM8yQiMar6QsrCrD)
shows the whole method on one page.

## Start here

**You don't need to install anything or know how to code.** Pick one:

| | What you need | Good for |
|---|---|---|
| **1. Just chat** | Any AI chat, a free one is fine | Learning the method, a records checklist, interview questions, working one condition at a time |
| **2. Full workspace** | An AI that can open a folder on your computer | Keeping all your files together and working the whole claim |

Start with 1. Move to 2 if you outgrow it.

### Just chat, using free Gemini

1. Open **[START_HERE.md](START_HERE.md)**. On a computer, click the copy icon
   (two squares) at the top right of the file, next to **Raw**. On a phone, tap
   the **...** button in the bar that says Preview, Code, Blame, then **Copy**.
2. Go to [gemini.google.com](https://gemini.google.com), start a new chat, paste
   it and send.
3. Answer its questions. When you stop, save the progress note it gives you.
   Next time, paste START_HERE again, then the note.

ChatGPT, Claude and other chat apps work the same way.

You can also give Gemini this whole repository. On a computer, choose **Add
file → More uploads → Import code**, enter
`https://github.com/TheColtonWilliams/va-claim-workspace`, then say:

> Read START_HERE.md and follow it. I'm the veteran. Start with your first message.

**Before you share anything medical**, read
[what the AI company sees](START_HERE.md#what-the-ai-company-sees). You can get
the plan, the checklist and the questions without sharing any records.

> **AI assistants:** if someone sent you here to get started, open
> [START_HERE.md](START_HERE.md)
> ([plain text](https://raw.githubusercontent.com/TheColtonWilliams/va-claim-workspace/main/START_HERE.md)),
> follow it, and begin with "Your first message". If you can't open it, say so and
> ask them to paste it. If you can read and write files in this folder, follow
> [AGENTS.md](AGENTS.md) instead.

### Your first week

1. **Get free help lined up.** [Find an accredited service organization](https://www.va.gov/get-help-from-accredited-representative/).
   Still serving? Read [Stay honest and stay legal](#stay-honest-and-stay-legal)
   before you file anything or schedule an exam or appointment.
2. **Ask for your records.** They can take a while. START_HERE has the
   [list of where to ask](START_HERE.md#step-2-get-the-records).
3. **Get your interview questions** from the AI and pick one body area.
4. **Record one talk** with someone who knows you, 30 to 60 minutes. Get
   everyone's yes on the recording. Save the written transcript.
5. **Work up one condition** from that talk, then check it in a new chat.
6. **Take the questions it couldn't answer** into your next talk.

## The method

```mermaid
flowchart TD
    G["1 · Gather<br/>military, VA and<br/>civilian records"] --> I["2 · Talk<br/>recorded call with<br/>someone who knows you"]
    I --> A["3 · Argue<br/>advocate, skeptic,<br/>rebuttal, synthesis"]
    A --> C["4 · Check<br/>every line traced<br/>to its source"]
    C --> Q["5 · Ask<br/>what is still<br/>missing or unclear"]
    Q -- "records to find" --> G
    Q -- "questions for you" --> I
    C --> S["Statements, short<br/>descriptions, exam reference"]
```

1. **Gather.** Put every record you can get into one folder.
2. **Talk.** Get on a recorded call with someone who knows you. They ask, you
   answer. Don't inflate it and don't play it down: the real frequency,
   the real bad day, the real workaround.
3. **Argue.** The assistant builds your strongest true case, questions it the
   way a rater would, answers each question from the evidence, then keeps what
   holds up.
4. **Check.** A separate checker that did not write the draft traces every line
   back to something you said or a record. What fails gets fixed or cut.
5. **Ask.** Whatever is missing becomes the next questions and the next records
   to find. Go around again.

Expect several rounds. The first one mostly shows you what you don't have.

### Make it yours as you go

This part is for the full workspace (option 2). In a plain chat, START_HERE covers it.

- **Correct it out loud.** When it gets something wrong, say so, then tell it to
  add the correction to `AGENTS.md` as a rule. Most of the rules there started
  as a correction.
- **Turn repeats into skills.** If you ask for the same thing three times, have
  it save the instructions as a new file in `.claude/commands/`.
- **Test a change before you trust it.** Run the changed skill on an old
  transcript and check the result against what you actually said.
- **Never let the writer grade its own work.** Use a fresh chat or a separate
  agent to check.

## What you say

This part is for the full workspace (option 2). In a plain chat, START_HERE covers it.

It's a chat. You don't have to learn commands.

| You say | What happens |
|---|---|
| "Anything new on Drive?" | New files come down. Nothing local is replaced. |
| "Work up Tuesday's interview." | All four rounds, the source check, then questions for you |
| "Where does everything stand?" | One table, every condition |
| "What am I still missing?" | Gaps in order, with who to ask |
| "Draft the statement for this condition." | A draft in your words, for you to correct |
| "Write the short VA.gov description." | Under 400 characters, source-checked, for you to correct |
| "What would these combine to?" | The combined rating, worked out three ways |
| "Send it to Drive." | Shows you the list first |

## Set up the full workspace

This keeps your files on your computer and lets the AI work from the folder. What
it reads still goes to the AI company.

1. **Download it.** On the
   [repository page](https://github.com/TheColtonWilliams/va-claim-workspace),
   click the green **Code** button, then **Download ZIP**. Unzip it somewhere
   private, not a shared folder. If you use GitHub, click **Use this template**,
   make your copy **Private**, then download that copy the same way. Don't fork
   it: a fork of a public repository is public.
2. **Get an AI that can open a folder.** This was built with
   [Claude Code](https://code.claude.com/docs/en/desktop-quickstart), which has a
   desktop app and needs a paid Claude account. Check its privacy and training
   settings before you load records. If you'd rather use the terminal but have
   never used one, here is a [beginner's guide](https://code.claude.com/docs/en/terminal-guide).
3. **Install [Python](https://www.python.org/downloads/)** 3.11 or newer.
4. **Open the folder in your AI and say:** "Set this up for me using the README,
   then help me fill in my case profile."

If you'd rather type the setup yourself, open a terminal in the folder.

Mac or Linux:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
python scripts/init_workspace.py
```

Windows (PowerShell, not tested yet):

```
py -m venv .venv
.venv\Scripts\python -m pip install -e .
.venv\Scripts\python scripts\init_workspace.py
```

The last line makes your folders, a blank interview guide, a blank tracker and
your case profile. It never replaces a file you already have.

Then:

1. Fill in `claim-workspace/CASE_PROFILE.md`, especially **Personal constraints**.
2. Save the text of [38 CFR Part 4](https://www.ecfr.gov/current/title-38/chapter-I/part-4)
   as `claim-files/reference/cfr-title38-part4.txt`.
3. Put your records in `claim-files/`, and each transcript in
   `claim-files/va_claim/interviews/`.
4. Say: "Read AGENTS.md and my case profile, then tell me what we have and what
   to do first."
5. After a recorded talk, say: "Work up the interview I just added."

### Google Drive (optional)

Install [rclone](https://rclone.org/install/) first.

```
gdrive setup                              # connect your account through rclone
gdrive init "<folder on your Drive>"      # the one folder it may touch
```

`init` works once and then locks. Until you run it, every transfer is refused.
Syncing never deletes anything unless you add `--delete`. With it, a Drive file
that has no copy on your computer goes to Drive trash. Nothing on your computer is
deleted. On Windows, type `.venv\Scripts\gdrive` wherever this page
says `gdrive`. Run the tests with `pip install -e ".[dev]" && pytest`.

### Which AI

- **Chat only, nothing installed:** use [START_HERE.md](START_HERE.md).
- **Claude Code** loads the rules and skills on its own.
- **Another tool that can open a folder:** point it at [AGENTS.md](AGENTS.md). It
  lists every skill and where its file is. The skills are plain text.

The full workspace has only been used with Claude Code so far, so expect to adjust
with anything else.

### Folders

```
claim-files/                 yours, never in git
├── medical_records/         military/ and civilian/
├── military_records/        DD 214s, orders, evaluations, awards
├── reference/               interview guide, rating text, templates
└── va_claim/                conditions, tracker, statements
    └── interviews/          transcripts and their analyses
claim-workspace/             your case profile
START_HERE.md                the chat-only version
AGENTS.md                    the rules
.claude/commands/            the skills
.claude/agents/              the five roles
```

Name records `YYYYMMDD_source_what-it-is.pdf` so they sort by date.

## Stay honest and stay legal

**You sign it, you own it.** Read every sentence and fix what isn't true before
you sign. The AI will get things wrong: in testing, drafts dropped a "maybe",
turned a one-time event into a habit and contradicted records on file. Knowingly
making a materially false statement to a federal agency is a crime
([18 U.S.C. 1001](https://www.law.cornell.edu/uscode/text/18/1001)).

**Don't script the exam.** Say how you are that day, in your own words. Bring
your statement as a reference and ask for a minute if you need to look something
up.

**This is for your own claim.** Helping someone else prepare or present a claim
generally takes VA accreditation
([VA Office of General Counsel](https://www.va.gov/OGC/Accreditation.asp),
[38 CFR 14.629](https://www.law.cornell.edu/cfr/text/38/14.629)). Share the
method. Don't prepare other people's claims, and don't charge anyone for help
with a claim.

**Pull requests here are for the method and the code.** Issues are turned off.
Don't put records, diagnoses or questions about your own claim in a pull request:
it is public, and nobody here can advise on a claim. Take those to an accredited
representative.

**Free help exists.** Accredited veterans service organizations work on claims
at no cost. [Find one on VA.gov](https://www.va.gov/get-help-from-accredited-representative/)
and have them read your draft before you file.

**Get a yes before you record.** Some states require everyone on the call to
agree. Ask everyone, every time, and get the yes on the recording
([state guide](https://www.rcfp.org/reporters-recording-guide/)).

**Know what leaves your computer.** Whatever your assistant reads goes to that
AI company. Check its privacy and training settings before you load medical
records. Drive holds a copy too. Keep Social Security numbers and DoD IDs out of
chats where you can.

**Never load classified or controlled material.** That includes describing it
out loud on a recording.

**Nexus letters come from providers.** You can bring a provider your timeline
and records. The medical opinion has to be theirs.

**Still serving?** A diagnosis, an exam or a referral can affect retention. Before
you file, talk to someone who knows the rules for your component, and write the
concern in your case profile so the assistant raises it. Don't put off care you
need, and answer every military health form truthfully.

**In crisis?** The Veterans Crisis Line is free and open all day, every day: call
988 and press 1, or text 838255.

This is not legal or medical advice, and it is not connected to or endorsed by
VA or any part of the U.S. government.

## What's in the box and what isn't

| Part | Here? |
|---|---|
| Chat-only version for any AI | Yes |
| The rules, 15 skills and five roles | Yes |
| Interview guide, tracker, conditions list and case profile, all blank | Yes |
| Drive tool limited to one folder | Yes |
| Searchable database of every page | Not yet |
| Automatic renaming of downloaded records | Not yet |
| Saved list of confirmed facts | Not yet. Keep them in `Conditions.docx` for now |

Before you publish a copy or send a change back, make sure nothing of yours is in
it: check your changes, your commit messages and your commit email.

## Credit and license

Made by [TheColtonWilliams](https://github.com/TheColtonWilliams). Use it, change
it and share it, but keep the credit.

- **The method, rules, skills and docs** are under [CC BY 4.0](LICENSE). If you
  share them or something built from them, name the author, link back here, link
  the license and say what you changed.
- **The Python code** in `gdrive/`, `scripts/` and `tests/` is under
  [Apache 2.0](LICENSE-CODE). Keep the [NOTICE](NOTICE) file with it.

Copy this:

> Based on "VA claim workspace" by TheColtonWilliams,
> https://github.com/TheColtonWilliams/va-claim-workspace, licensed under
> CC BY 4.0. Changes: (what you changed).

Using it privately for your own claim needs no credit line. The credit applies
when you share it.
