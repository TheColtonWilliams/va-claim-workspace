# VA claim workspace

A project folder for building an honest VA disability claim with an AI
assistant, one round at a time.

You open this folder as a project in an AI tool that can read and create files
on your computer. The rules, the skills and your records all sit in the folder,
so the assistant picks up where you left off. Your files can stay on your
computer only, or also sync to one Google Drive folder. You choose.

This is a method first and a set of files second. It came out of one veteran
working one real claim. Each round showed what was missing, and each correction
became a rule. None of that veteran's records or conditions are in here. You
start empty and grow your own.

Prefer pictures? The [illustrated field guide](https://thecoltonwilliams.github.io/va-claim-workspace/)
shows the whole method on one page. The page itself is in this folder at
`docs/index.html`, and it opens in any browser.

## Start here

**You don't need to know how to code.** You talk to the assistant in plain words
and it does the file work.

### 1. Get an AI that works in a project folder

You need an assistant that can open a folder on your computer, read the
instructions in it and create files there. The folder carries an instruction
file for each of the common ones:

| Tool | What it reads on its own |
|---|---|
| [Claude Code](https://code.claude.com/docs/en/desktop-quickstart) (desktop app or terminal) | `CLAUDE.md`, the skills and the roles |
| Claude Cowork (in the Claude desktop app) | `CLAUDE.md` |
| Codex, GitHub Copilot and [other tools that read `AGENTS.md`](https://agents.md/) | `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |

The three files hold the same rules: `AGENTS.md` is the real one and the other
two point to it. With any other tool, tell it to read `AGENTS.md` first. The skills
are plain text files, and `AGENTS.md` lists each one and where it is.

This was built with Claude Code and has only been used with it so far, so expect
to adjust with anything else. Claude Code needs a paid Claude plan. If you'd
rather use the terminal but have never used one, here is a
[beginner's guide](https://code.claude.com/docs/en/terminal-guide). Whatever you
pick, check its privacy and training settings before you load records.

A project on a chat website is not the same thing. It holds files you upload,
but it can't open a folder on your computer or run the setup. If that is what
you have, or you have no tool like this, use the
[chat-only version](#no-project-tool-use-chat-only) further down.

### 2. Download the folder

On the [repository page](https://github.com/TheColtonWilliams/va-claim-workspace),
click the green **Code** button, then **Download ZIP**, and unzip it. If you use
GitHub, click **Use this template**, make your copy **Private**, then download
that copy the same way. Don't fork it: a fork of a public repository is public.

Put the folder somewhere private. A shared folder is the wrong place. So is a
folder your computer copies to a cloud service on its own. Desktop and Documents
may be set up that way (OneDrive on Windows, iCloud on a Mac), so check before
you use them. Your home folder, the one named after your login, is usually a
good spot.

### 3. Open it as a project and let the assistant set it up

Install [Python](https://www.python.org/downloads/) 3.11 or newer. The setup and
the document tools need it. You won't use it yourself.

Then open the folder in your AI tool. That means starting a session with this
folder chosen as the one it works in: look for **Open folder**. Pick the folder
that has `README.md` directly inside it. Unzipping sometimes puts it one level
down.

Then say:

> Set this up for me using the README, then help me fill in my case profile.

Your tool may ask before it runs each setup command. They are the ones listed
under [Set up the project](#set-up-the-project). It makes your folders, a blank
interview guide, a blank tracker and your case profile, then asks where you want
your files to live.

### 4. Decide where your files live

| | On this computer only | Also on Google Drive |
|---|---|---|
| **Setup** | None. This is how it starts. | Install rclone and type two commands in a terminal ([below](#google-drive-optional)) |
| **Your records are in** | `claim-files/` in this folder | `claim-files/`, plus the one Drive folder you pick |
| **Good for** | Keeping your records out of cloud storage | Calls recorded on Google Meet, a second device, a copy off this computer |
| **Backup** | Yours to make. Copy this whole project folder to an encrypted external drive, and again after each big change. | Drive holds a second copy of what you send |

Start with this computer only if you aren't sure. You can add Drive later. Tell
the assistant which one you picked and it writes it in your case profile.

Either way, what the assistant reads goes to the company that runs it. Keeping
files on your computer keeps them out of cloud storage. It does not keep them
from the AI company. See [Know what leaves your computer](#stay-honest-and-stay-legal).

### No project tool? Use chat only

Any AI chat works, a free one included. It is good for learning the method, a
records checklist, interview questions and working one condition at a time. Move
to the project folder if you outgrow it.

1. Open **[START_HERE.md](START_HERE.md)**. On a computer, click the copy icon
   (two squares) at the top right of the file, next to **Raw**. On a phone, tap
   the **...** button in the bar that says Preview, Code, Blame, then **Copy**.
2. Go to [gemini.google.com](https://gemini.google.com), start a new chat, paste
   it and send.
3. Answer its questions. When you stop, save the progress note it gives you.
   Next time, paste START_HERE again, then the note.

ChatGPT, Claude and other chat apps work the same way. If your chat app has
projects or saved instructions, paste START_HERE there once so every chat in
that project starts with it.

You can also give Gemini this whole repository. On a computer, choose **Add
file → More uploads → Import code**, enter
`https://github.com/TheColtonWilliams/va-claim-workspace`, then say:

> Read START_HERE.md and follow it. I'm the veteran. Start with your first message.

**Before you share anything medical**, read
[what the AI company sees](START_HERE.md#what-the-ai-company-sees). You can get
the plan, the checklist and the questions without sharing any records.

> **AI assistants:** if you can read and write files in this folder, follow
> [AGENTS.md](AGENTS.md). If you can't, open [START_HERE.md](START_HERE.md)
> ([plain text](https://raw.githubusercontent.com/TheColtonWilliams/va-claim-workspace/main/START_HERE.md)),
> follow it, and begin with "Your first message". If you can't open it, say so
> and ask them to paste it.

### Your first week

1. **Get free help lined up.** [Find an accredited service organization](https://www.va.gov/get-help-from-accredited-representative/).
   Still serving? Read [Stay honest and stay legal](#stay-honest-and-stay-legal)
   before you file anything or schedule an exam or appointment.
2. **Ask for your records.** They can take a while. START_HERE has the
   [list of where to ask](START_HERE.md#step-2-get-the-records). As they
   arrive, drop them in `claim-files/inbox/` just as they are and say "sort
   my inbox". You don't rename or organize anything.
3. **Get your interview questions** from the AI and pick one body area.
4. **Record one talk** with someone who knows you, 30 to 60 minutes. Get
   everyone's yes on the recording. Save the written transcript.
5. **Work up one condition** from that talk, then have it checked by a fresh
   assistant that did not write the draft.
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

This part is for the project folder. In a plain chat, START_HERE covers it.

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

This part is for the project folder. In a plain chat, START_HERE covers it.

It's a chat. You don't have to learn commands.

| You say | What happens |
|---|---|
| "I dropped my records in the inbox." | It reads each file, scans included, gives it a dated name and puts it in the right folder. It tells you which ones it could not place. |
| "Work up Tuesday's interview." | All four rounds, the source check, then questions for you |
| "Where does everything stand?" | One table, every condition |
| "What am I still missing?" | Gaps in order, with who to ask |
| "Draft the statement for this condition." | A draft in your words, for you to correct |
| "Write the short VA.gov description." | Under 400 characters, source-checked, for you to correct |
| "What would these combine to?" | The combined rating, worked out three ways |
| "Anything new on Drive?" (Drive only) | New files come down. Nothing on your computer is replaced. |
| "Send it to Drive." (Drive only) | Shows you the list first |

## Set up the project

The assistant runs these commands for you in step 3 of [Start here](#start-here).
To type them yourself, open a terminal in the folder.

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

The last line makes the starter files. It never replaces a file you already have.

After setup, whether you or the assistant ran it:

1. Fill in `claim-workspace/CASE_PROFILE.md`, especially **Personal constraints**.
2. Save the text of [38 CFR Part 4](https://www.ecfr.gov/current/title-38/chapter-I/part-4)
   as `claim-files/reference/cfr-title38-part4.txt`.
3. Put your records and transcripts in `claim-files/inbox/`, just as they
   are, and say "sort my inbox".
4. Say: "Read AGENTS.md and my case profile, then tell me what we have and what
   to do first."
5. After a recorded talk, drop the transcript in the inbox and say: "Sort my
   inbox, then work up the interview I just added."

### Google Drive (optional)

Skip this to keep your files on your computer only. No file goes to Drive until
you do both steps below. The assistant asks where your files should live once,
at setup, and won't bring Drive up again unless you do.

Install [rclone](https://rclone.org/install/) first. Then open a terminal in the
folder and type these yourself. The assistant can tell you how to open one, but
it won't run them for you: the sign-in and the choice of folder are yours. On
Mac or Linux, type `source .venv/bin/activate` first.

```
gdrive setup                              # connect your account through rclone
gdrive init "<folder on your Drive>"      # the one folder it may touch
```

`setup` opens rclone's own questions and a Google sign-in page. `init` works once
and then locks. Until you run it, every transfer is refused.
Syncing never deletes anything unless you add `--delete`. With it, a Drive file
that has no copy on your computer goes to Drive trash. Nothing on your computer is
deleted. On Windows, type `.venv\Scripts\gdrive` wherever this page
says `gdrive`. Run the tests with `pip install -e ".[dev]" && pytest`.

Then tell the assistant you use Drive, so it writes that in your case profile.

### Folders

```
claim-files/                 yours, never in git
├── inbox/                   drop new records here, any name, any order
├── medical_records/         military/ and civilian/
├── military_records/        DD 214s, orders, evaluations, awards
├── reference/               interview guide, rating text, templates
│   └── exposure_reports/    published reports about an exposure or a place
├── va_claim/                conditions, tracker, statements
│   ├── interviews/          transcripts and their analyses
│   ├── va_letters/          letters and decisions from VA
│   ├── statements_from_others/
│   ├── personal_statements/ drafts of your own statements
│   └── photos/
└── sort_log.csv             every file the assistant moved, old name and new
claim-workspace/             your case profile
START_HERE.md                the chat-only version
AGENTS.md                    the rules
CLAUDE.md, GEMINI.md         pointers to AGENTS.md
.claude/commands/            the skills
.claude/agents/              the five roles
docs/index.html              the illustrated field guide
```

You don't name or sort records. Drop them in `claim-files/inbox/` and ask the
assistant to sort them. It reads each file, including scanned pages, names it
`YYYYMMDD_source_what-it-is.pdf` from the date on the document, and moves it
to its folder, so everything sorts in order. It does this for every file it
can read without asking you about each one, and leaves anything it can't date
in the inbox with a question. It never deletes or replaces a record, and "undo
the last sort" puts a batch back. Look over the dates it reports: an AI can
misread a scan or pick the wrong date on a page, and everything written later
cites these records by name. Sorting reads the first pages of every file, so
what it reads goes to the AI company like anything else the assistant opens.
That includes an ID number printed on a first page, as on a DD 214.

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
AI company, even when your files stay on your computer. Check its privacy and
training settings before you load medical records. If you turn on Drive, it
holds a copy too. Your AI tool also keeps its own history of each session,
outside this folder, so use a computer login that is yours alone. Keep Social Security numbers and DoD IDs out of chats where
you can. This has not been tried with an AI model that runs entirely on your own
computer.

**Never load classified or controlled material.** That includes describing it
out loud on a recording. A privacy notice on your own record, such as a Privacy
Act statement or "For Official Use Only" on your own orders, is there to protect
your details and is not what this rule is about.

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
| Project folder with the rules, 16 skills and five roles | Yes |
| Chat-only version for any AI | Yes |
| Illustrated one-page field guide | Yes |
| Interview guide, tracker, conditions list and case profile, all blank | Yes |
| Works with your files on your computer only | Yes |
| Optional Drive sync limited to one folder | Yes |
| Searchable database of every page | Not yet |
| Sorting and naming of records you drop in the inbox, scans included | Yes |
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
