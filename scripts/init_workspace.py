"""Create an empty claim workspace. Safe to run again: it never replaces a file."""

from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parent.parent
FILES = ROOT / "claim-files"

FOLDERS = [
    "inbox",
    "medical_records/military",
    "medical_records/civilian",
    "military_records",
    "reference/personal_statement_templates",
    "reference/exposure_reports",
    "reference/external",
    "va_claim/interviews",
    "va_claim/va_letters",
    "va_claim/statements_from_others",
    "va_claim/photos",
    "va_claim/personal_statements",
]

GUIDE = [
    ("How to run a session", [
        "Bring someone who knows you. They ask, you answer.",
        "Tell everyone on the call it is being recorded and get a yes from each of them first.",
        "Turn on the transcript, not just the AI notes. The notes are a summary, not your words.",
        "Do one body area per session. Thirty to sixty minutes is plenty.",
        "Say it in your own words. If the other person offers a phrase, answer it your way.",
        "If you don't know, say so. That becomes a record to look for.",
    ]),
    ("Service (first session only)", [
        "Where were you stationed or deployed, and when?",
        "What did a normal day look like in each place?",
        "What were you around: noise, chemicals, dust, smoke, heavy loads, blasts, long shifts?",
        "Were you ever hurt or sick there? Did you get medical care for it? If not, what kept you from going?",
        "Who was there with you and would remember?",
    ]),
    ("For each condition", [
        "What is it, and has a provider diagnosed it? Who and when?",
        "When did you first notice it? What was going on then?",
        "What was it like at the time?",
        "How has it changed since?",
        "What is it like today, as you sit here?",
        "What does a bad day look like? How often do those happen? How long do they last?",
        "What does a good day look like?",
        "What sets it off, and what helps?",
        "What have you stopped doing, or do differently because of it?",
        "How does it affect work, sleep, family and time with other people?",
        "What treatment have you had? Was there any you didn't get, and why?",
        "Did another condition cause it or make it worse?",
        "Do any of your records say something different? How do you account for the difference?",
    ]),
    ("Before you hang up", [
        "What did we not ask?",
        "Which records should we go find?",
        "Who could write down what they saw?",
    ]),
    ("Next session", [
        "Paste the open questions from the last analysis here.",
    ]),
]

TRACKER = ["#", "Condition", "Diagnostic code", "Connection (direct / secondary / aggravated / presumptive)",
           "Diagnosed by, date", "Records on file", "Interviewed (session)", "Statement", "Brief",
           "State (idea / drafted / filed / decided)", "Still missing"]

RATING = """# Rating reference

Your own notes on the diagnostic codes that apply to you. Copy the criteria word
for word from 38 CFR Part 4 and write the date you looked them up.

Save the full text of Part 4 beside this file as `cfr-title38-part4.txt`:
https://www.ecfr.gov/current/title-38/chapter-I/part-4

| Condition | Diagnostic code | Criteria (quoted) | Looked up |
|---|---|---|---|
"""


def main() -> None:
    made = []
    for folder in FOLDERS:
        (FILES / folder).mkdir(parents=True, exist_ok=True)
    (ROOT / "claim-workspace/tmp").mkdir(parents=True, exist_ok=True)

    guide = FILES / "reference/Interview_Guide.docx"
    if not guide.exists():
        doc = Document()
        doc.add_heading("Interview guide", 1)
        for title, items in GUIDE:
            doc.add_heading(title, 2)
            for item in items:
                doc.add_paragraph(item, style="List Bullet")
        doc.save(guide)
        made.append(guide)

    conditions = FILES / "va_claim/Conditions.docx"
    if not conditions.exists():
        doc = Document()
        doc.add_heading("Conditions", 1)
        doc.add_paragraph("One section per condition: what it is, what the records show "
                          "(file, date, page), what you have said about it (session), and what is missing.")
        doc.save(conditions)
        made.append(conditions)

    tracker = FILES / "va_claim/Disability_Tracker.xlsx"
    if not tracker.exists():
        book = Workbook()
        book.active.title = "Conditions"
        book.active.append(TRACKER)
        book.save(tracker)
        made.append(tracker)

    rating = FILES / "reference/VA_Rating_Reference.md"
    if not rating.exists():
        rating.write_text(RATING, encoding="utf-8")
        made.append(rating)

    profile = ROOT / "claim-workspace/CASE_PROFILE.md"
    if not profile.exists():
        shutil.copy(ROOT / "claim-workspace/CASE_PROFILE.md.example", profile)
        made.append(profile)

    for path in made:
        print(f"created {path.relative_to(ROOT)}")
    print("Workspace ready." if made else "Nothing to do: every starter file already exists.")
    print("What your AI assistant reads goes to the company that runs it, unless you set it up with "
          "a model on this computer (README, \"Run the AI on your own computer\").")
    print("Your files are in claim-files/ on this computer. Nothing goes to Google Drive "
          "unless you turn it on: see the README.")
    print("Put new records in claim-files/inbox/ and ask the assistant to sort them.")


if __name__ == "__main__":
    main()
