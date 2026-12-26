# VA claim workspace

A project folder for building an honest VA disability claim with an AI
assistant, one round at a time.

You open this folder as a project in an AI tool that can read and create files
on your computer. The rules, the skills and your records all sit in the folder,
so the assistant picks up where you left off. Your files can stay on your
computer only, or also sync to one Google Drive folder. The assistant can be a
cloud service or an AI model that runs on your own computer. You choose both.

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
| A tool that uses an AI model on your own computer ([setup below](#run-the-ai-on-your-own-computer-optional)) | `AGENTS.md` in most. If yours does not, tell it to read `AGENTS.md` first |

The three files hold the same rules: `AGENTS.md` is the real one and the other
two point to it. With any other tool, tell it to read `AGENTS.md` first. The skills
are plain text files, and `AGENTS.md` lists each one and where it is.

This was built with Claude Code and has been used almost only with it, so expect
to adjust with anything else. Claude Code needs a paid Claude plan. If you'd
rather use the terminal but have never used one, here is a
[beginner's guide](https://code.claude.com/docs/en/terminal-guide). Whatever you
pick, check its privacy and training settings before you load records. If you
want nothing sent to an AI company, see
[Run the AI on your own computer](#run-the-ai-on-your-own-computer-optional).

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

Where your files live and where the AI runs are two separate choices. Most
assistants are cloud services: what they read goes to the company that runs
them, even when your files stay on your computer. Only an AI model that runs on
your own computer keeps what it reads there. See
[Know what leaves your computer](#stay-honest-and-stay-legal).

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
   back to something you said or a record. What fails gets fixed or cut. With an
   AI model on your own computer, you are that checker: it lays each line
   beside its source for you to read.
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

### Run the AI on your own computer (optional)

Skip this if you use a cloud assistant such as Claude Code.

You can run the assistant on an AI model that lives on your own computer. What
it reads then stays on your computer and is not sent to an AI company, as long
as your tool is set to that model and its web tools are off (step 6). It is
slower and it makes more mistakes, and with a small model it is only safe for
part of the work.

Type the commands below in a terminal in the project folder. On Mac or Linux,
type `source .venv/bin/activate` first. On Windows, type `.venv\Scripts\python`
wherever a command starts with `python`.

**What was tested.** One small model (`qwen3.5:9b`, 9 billion parameters,
about 7 GB) through Ollama, with Claude Code pointed at it, on a computer with
no graphics card, using made-up records. Tested 2026-12-26.

- **Sorting records worked.** From an inbox of four files it named, dated and
  placed three correctly, one of them a scan read by text recognition, and left
  the page with no date in the inbox with a question. It took 22 minutes.
- **Working up an interview did not.** In two runs of the first round (13 and
  19 minutes) it gave a rating percentage from memory, named diagnostic codes
  that were wrong, and wrote regulation text that does not exist. Its draft
  statement dropped the veteran's "I think" and "maybe". In the first run it
  also wrote things in the case profile that nobody had told it. Added rules
  stopped that and made it quote the transcript word for word. They did not
  stop the made-up criteria.

So use a model this size for sorting records, and not for drafting or for
ratings. Looking things up in your files was not tested: check what it tells
you against the file. Larger models have not been tested with this project. If you try
one, check every line it drafts against the transcript yourself, and never
take a rating or a regulation from it.

What to expect on any local model:

- **It is slower.** One step takes minutes. A computer with no graphics card
  runs it, one small task at a time.
- **A larger model needs a strong computer.** Plan on a Mac
  with an Apple chip and 32 GB of memory or more, or a PC with a graphics card
  that has 24 GB of its own memory.
- **The source check becomes yours.** A local model does not grade its own
  work. It lays each sentence beside its source and you read them.
- **Three long skills are not for it.** The full review of every condition, the
  rebuild of the master report and the short descriptions for every condition at
  once each read more than a small model can hold. Take a full review to your
  service organization. The status table and the gap list are shorter. They
  were not tested.

**1. Set up reading of scans.** Scanned pages and photos are read by a free
text-recognition program, Tesseract, that runs on your computer. It reads typed
pages well and handwriting poorly. Set it up even if your model can look at
pictures: a small model looking at a picture can make up a date that looks right.

| | Install |
|---|---|
| Mac | `brew install tesseract poppler` (needs [Homebrew](https://brew.sh)) |
| Linux | `sudo apt install tesseract-ocr poppler-utils` |
| Windows | `winget install -e --id tesseract-ocr.tesseract`, then `.venv\Scripts\python -m pip install pypdfium2` |

Then run `python scripts/ocr.py check`. It says what is still missing.

**2. Install the model runner.** [Ollama](https://ollama.com/download) is free
and runs the model. Install it from that page. Do not sign in to an Ollama
account: a model on your own computer does not need one.

**3. Turn its cloud features off and give the model room.** Ollama also offers
models that run on its own servers, under names that end in `cloud`. Turn those
off, and raise how much the model can hold at once (its context length). The
starting amount can be as low as 4,000 tokens, which cannot hold this project's
rules, and what does not fit is dropped without a warning.

Mac, in Terminal:

```
mkdir -p ~/.ollama && echo '{"disable_ollama_cloud": true}' > ~/.ollama/server.json
```

Windows, in PowerShell:

```
New-Item -ItemType Directory -Force "$HOME\.ollama" | Out-Null; Set-Content "$HOME\.ollama\server.json" '{"disable_ollama_cloud": true}'
```

Either command replaces that file, so if you already have one, add the setting
to it by hand instead. Then open Settings in the Ollama app, move the context
length slider to 64k, quit Ollama and open it again.

Linux, where Ollama runs as a system service:

```
sudo systemctl edit ollama
```

Add these lines, save, then run `sudo systemctl restart ollama`:

```
[Service]
Environment="OLLAMA_CONTEXT_LENGTH=64000"
Environment="OLLAMA_NO_CLOUD=1"
```

If you start Ollama yourself from a terminal instead, this does both:

```
OLLAMA_CONTEXT_LENGTH=64000 OLLAMA_NO_CLOUD=1 ollama serve
```

The terminal form is the one that was run in the test. The Mac, Windows and
service steps follow Ollama's instructions and were not run here. The check in
step 5 tells you whether both settings took effect.

**4. Download a model.** Pick one that lists `tools` on
[Ollama's model page](https://ollama.com/search?c=tools) and fits your
computer. Never pick a name that ends in `cloud`.

```
ollama pull qwen3.5:9b
```

That one is about 7 GB and is the one that was tested. A larger model may
follow the rules better. None has been tested with this project.

**5. Check it.** In the project folder:

```
python scripts/check_local.py --model qwen3.5:9b
```

It talks only to the model on your computer. It tells you whether the model is
really local, how much it can hold, how fast it is and what to fix. When it says
Ready, its last line starts with `on this computer`. Give that line to the
assistant for the **AI model** line of your case profile, and change it back to
`cloud service` before you ever open the project with a cloud assistant. That line is how the assistant knows where it runs:
without it, the assistant assumes it is a cloud service and says so.

**6. Open the project with a tool that uses that model.** Any project tool that
can use Ollama should work. Only Claude Code was tested, pointed at the model
by hand. Ollama has a command that does this for you, with no Claude account.
That command was not tested here.

Before you start, know what the check in step 5 cannot see. It cannot see
which model your tool is set to use, so always name your own model, and never
pick one marked cloud from a list. The tool itself may send usage reports or
check for updates: turn those off (the first word of the commands below does
that for Claude Code). A web search or a web page fetch sends your words out,
so leave those tools off.

Mac or Linux:

```
CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 ollama launch claude --model qwen3.5:9b
```

Windows, in PowerShell:

```
$env:CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1; ollama launch claude --model qwen3.5:9b
```

Anthropic does not support Claude Code with other companies' models, so this
may change. [OpenCode](https://opencode.ai) and [Goose](https://goose-docs.ai)
also work with Ollama and read `AGENTS.md`. They were not tested here.

**7. Check that it read the rules.** Ask it first: "What rules are you
following in this project?" If the answer does not come from `AGENTS.md`, tell
it to read `AGENTS.md` before anything else. Then start small: "I dropped my
records in the inbox."

If you use Google
Drive, Google holds a copy of your files whichever model you use.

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
cites these records by name. If your assistant cannot look at images, scanned
pages are read by a text-recognition program on your computer
([setup](#run-the-ai-on-your-own-computer-optional)), and the assistant marks
every date it got that way. Sorting reads the first pages of every file. With a
cloud assistant, what it reads goes to the AI company like anything else the
assistant opens, and that includes an ID number printed on a first page, as on
a DD 214.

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

**Know what leaves your computer.** With a cloud assistant, whatever it reads
goes to that AI company, even when your files stay on your computer. Check its
privacy and training settings before you load medical records. With
[a model on your own computer](#run-the-ai-on-your-own-computer-optional), what
it reads stays there, as long as the tool is set to that model and its web
tools are off. If you turn on Drive, it holds a copy too. Your AI tool also keeps its own history of each session,
outside this folder, so use a computer login that is yours alone. Keep Social Security numbers and DoD IDs out of chats where
you can. A model on your own computer has had one small test, described in
[Run the AI on your own computer](#run-the-ai-on-your-own-computer-optional).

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
| Runs with an AI model on your own computer | For sorting records. Not for drafting with a small model. See [Run the AI on your own computer](#run-the-ai-on-your-own-computer-optional) |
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
