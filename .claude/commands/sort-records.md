Sort the inbox: read every file waiting in `./claim-files/inbox/`, work out what each one is, give it a dated name and move it to the folder where it belongs. Use when the user says they added, dropped, downloaded or scanned records, or asks you to sort, organize or name them.

The veteran does not date, name or sort anything. They put files in the inbox and you do the rest. Do not ask them to approve each name. Sort everything you can read, and ask only about the files you could not place.

"Sort" here means moving a record into its folder on this computer. It has nothing to do with filing a claim with VA, which only the veteran does.

This moves files and changes their names. It never deletes a record, never replaces one, never changes what is inside one and never moves anything out of `./claim-files/`. Every move is written to `./claim-files/sort_log.csv`, and one command puts a run back.

Start every command below with `source .venv/bin/activate && ` (on Windows see "Working with files" in AGENTS.md). Many tools open a new shell for each command, so activating once is not enough.

Sorting does not need the case profile. If `CASE_PROFILE.md` is still blank, sort anyway and say so in one line at the end.

## Steps

1. See what is waiting:
```
python scripts/sort_records.py list
```
   - If `./claim-workspace/inbox_waiting.md` exists, read it first. A file listed there is waiting on the veteran's answer. Do not read that file again. Repeat its question in one line in your report. Read it again only when the veteran has answered or says they replaced it.
   - If the user said the files are somewhere else on this computer (Downloads, Desktop): look only in the folder they named, and copy only the files they named or described. If it is not clear which files they mean, list the candidates by name and ask. Never copy a whole Downloads or Desktop folder. Leave the originals where they are. If a file with the same name is already in the inbox, copy under a new name (`Document_2.pdf`). Never replace a file in the inbox.
   - A `.zip`: if the folder `./claim-files/inbox/<its name without .zip>/` already exists, or `sort_log.csv` has rows whose `from` starts with `<its name without .zip>/` (with the slash), it was unpacked before. Do not unpack it again. Otherwise unpack it into a new folder `./claim-files/inbox/<its name without .zip>/` with your own tools, never over files already there, then run `list` again. Leave the `.zip` itself in the inbox.
   - If nothing is waiting, say so and tell them where the inbox is.

2. Read each file far enough to answer four questions: what date is on the document, who produced it, what it is, and which folder it belongs in. Do not open a file `list` marks **ALREADY HERE**, **SAME FILE** or **EMPTY FILE** (see step 4).
   - `pdf` marked **has text**: `python scripts/sort_records.py text "<name as list printed it>"` prints the first three pages. Add `--pages 4-6`, `--pages last` or `--pages 1,last` for more. These words can come from a scanner's own text recognition and be wrong. If they look garbled, or a form's boxes come out empty, look at the pages themselves, or add `--ocr` to have this computer read the page again.
   - `pdf` marked **scan** or **part scan**, and every `image`: there are two ways to read them. If the AI model line of `CASE_PROFILE.md` says "on this computer", use the second: a whole PDF or photo opened with your own reader can fill most of what a small model holds.
     - Open the pages with your own file reader and read them yourself, if you can look at images.
     - Run the same `text` command on the file. When OCR is set up on this computer (`python scripts/ocr.py check`), it prints the words and marks the page "read by OCR". OCR reads typed pages well. It reads handwriting and tick boxes poorly and gives no sign when it is unsure: if the words are few or garbled, or the date is not plainly there, leave the file in the inbox and ask.
     - If you can do neither, leave those files in the inbox and say so.
     - If your reader cannot open one format (`.heic` from a phone, `.tif`), make a copy you can read in `./claim-workspace/tmp/`, read that, delete the copy and sort the original.
   - `document`: `python scripts/doc_read.py "claim-files/inbox/<file>"` reads `.docx`, `.xlsx`, `.csv`, `.txt` and `.md`. For other kinds, and for files `list` marks `other`, try your own file reader. If you cannot open one, leave it in the inbox and say what kind of file it is.
   - `recording` and `captions`: if you cannot play a recording, do not guess what is in it. Take the date and the subject from the captions or transcript that came with it, or from the user. If you have neither, leave it in the inbox and ask.
   - Read only what you need: the first pages, and for a long file the last page too. Do not read a whole file to name it.

3. Decide five things for each file.

   **Date** is the date the care or the event happened, as the document shows it: the date of the visit or test, the date a letter or form was signed, the date orders were issued, the separation date on a DD 214, the date of the session for a transcript.
   - It is never the date the file was printed, downloaded, faxed, scanned or exported, never the file's own timestamp and never today's date. A page printed from a patient portal often shows a "printed on" date on every page.
   - It is never the form's own edition date in a corner or footer (`DD FORM 214, AUG 2009`), a date of birth, an expiry date or a next-appointment date.
   - A date in the file's old name is not evidence. `Scan_20240315.pdf` is usually the day it was scanned. Read the document, even when the file already has a dated name.
   - More than one real date on the page: use the date the care or event happened over the date it was reported, signed off or mailed. For a lab, that is the date the sample was collected.
   - One file that covers many dates, such as a full records export: write a range, `YYYYMMDD-YYYYMMDD`. Use the range the export states for itself if it states one. Otherwise use the earliest and latest dates on the pages you read, and check the first pages and the last pages because some exports run newest first. If you did not read every page, end the basis with "range from the pages read, not every page".
   - A month and year but no day: use the whole month as a range, `20240301-20240331`, and write "month and year only" in the basis. Never fill in a day the document does not show.
   - Read US records as month/day/year, and a military date such as `15 MAR 2024` or `20240315` as written. A two-digit year is fine when the rest of the page settles the century (`03/15/24` on a 2024 clinic note). Leave the file in the inbox and ask only when a date can still be read two ways after that: a handwritten 3 or 8, a two-digit year the page does not settle, or a record from outside the US where day and month could be in either order. Do not pick one.
   - No date on the document: leave the file in the inbox and ask. Never guess a date.
   - A date the veteran gives you counts, and so does what they tell you about who produced a page or what it is. Use it and start the basis with `veteran:`.

   **Source** is who produced the document, in a few lowercase words joined by hyphens: the clinic or hospital, `va`, the branch, the records system. Examples: `riverside-clinic`, `va`, `mhs-genesis`, `army`. Never a person's name, here or in **what**. For a practice named after its doctor, use the kind of practice (`family-practice`, `orthopedics`). For something a person wrote, use who they are to the veteran (`spouse`, `fellow-soldier`, `employer`), and `veteran` for the veteran's own notes. For a recorded session or its transcript, use `session`.

   **What** is a few plain lowercase words joined by hyphens: `visit-notes`, `hearing-test`, `mri-left-knee`, `dd214`, `orders`, `evaluation`, `decision-letter`, `transcript`. Give a recording and its transcript or captions the same date, source and what.

   **Folder** is one of these. Use a folder only if it already exists.

   | The file is | Folder |
   |---|---|
   | A medical record from the military or from VA, including a VA exam report | `medical_records/military` |
   | A medical record, opinion letter or completed form from any other provider | `medical_records/civilian` |
   | A service record: DD 214, orders, evaluations, awards, training, pay statements, personnel file | `military_records` |
   | A letter, notice or decision from VA about the claim | `va_claim/va_letters` |
   | A transcript, recording or notes from the veteran's own sessions, and the veteran's own written notes | `va_claim/interviews` |
   | A written statement about the veteran from someone else | `va_claim/statements_from_others` |
   | A photo of an injury, a medication label or a place, once the veteran has said what it shows and when | `va_claim/photos` |
   | A published report about an exposure or a place | `reference/exposure_reports` |
   | Anything else | Leave it in the inbox and ask |

   **Basis** is where you found the date, in a few words, so the veteran can check it: `page 1, "Date of service: 03/15/2024"`. Quote only the words that show the date. Leave out phone numbers, times and other long numbers: the script refuses a basis that holds anything shaped like an ID number.

   Rule 4 applies to file names and to the basis: no Social Security number, DoD ID, claim or file number, clearance level, or mission or program name.

   Two special cases:
   - Several image files that are plainly pages of one document (same heading, page numbers, taken one after another): give every page the same date, source and what, and end the what with the page (`visit-notes-p1`, `visit-notes-p2`). For a page with no date of its own, the basis names the page that shows it. If you are not sure they belong together, leave the later pages in the inbox and ask.
   - One file that holds separate documents: do not split it. If they belong in one folder, sort it under a range from the earliest to the latest date, with a what that names them (`dd214-and-orders`), and say so in the report. If they belong in different folders, leave it in the inbox and ask.

4. Leave these in the inbox. Do not put them in the plan.
   - A file you cannot read: locked, damaged, too faint, or too large for your reader. For a locked file do not ask for the password. Ask the veteran to open it and save an unlocked copy into the inbox. Do not unlock, convert or split anything inside `claim-files/`.
   - A file with no date you can be sure of, or one where you cannot tell what it is.
   - A file that is not a record, such as a photo with no document in it and nothing said about it.
   - A file `list` marks **ALREADY HERE** or **SAME FILE**. It is a second copy. Of two identical files in the inbox, sort the one without the mark.
   - A file `list` marks **EMPTY FILE**. The download failed.
   - A file with a national security classification marking: `CONFIDENTIAL`, `SECRET` or `TOP SECRET` as a banner at the top and bottom of the page, or a marking such as `SECRET//NOFORN`. Also a file that describes an operation, a system or a program and is not the veteran's own record. Stop reading it and tell the user (Rule 4). Two things do not stop the sort. The word "confidential" on a medical record, a fax cover sheet or a letter is a privacy notice, not a classification. A Privacy Act notice, "For Official Use Only" or "CUI" on the veteran's own orders, evaluations or medical forms protects the veteran's own details: sort the record and name the marking in your report.

5. Write the plan to `./claim-workspace/tmp/sort_plan.json`, one row per file, then apply it:
```json
[
  {"from": "Document (3).pdf", "folder": "medical_records/civilian", "date": "20240315",
   "source": "riverside-clinic", "what": "visit-notes", "basis": "page 1, \"Date of service: 03/15/2024\""}
]
```
```
python scripts/sort_records.py apply claim-workspace/tmp/sort_plan.json
```
   - Copy each `from` exactly as `list` printed it. If `apply` says a name is not a file in the inbox, copy the name from `list --json`: some names hold characters that look like a space but are not.
   - The script builds the name `date_source_what` and keeps the file's own extension. If the name is taken it adds `_2`. Say so in the report when that happens: it may be a second scan of a record that is already there.
   - If it answers "Nothing was moved", correct the rows it names from the documents and run the whole plan again. If it answers `STOPPED`, the files it printed as `MOVED` are sorted and are a run of their own: take their rows out of the plan, deal with what stopped it, and apply the rest. A row whose file is no longer in the inbox because an earlier `apply` moved it (its name is in the `from` column of `sort_log.csv`) is not an error to correct: take the row out. A file answered with `SKIPPED` is a second copy: report it under Second copies. Never change a date just so it passes. If the date you read is refused, read the document again, and if it still reads the same, take the row out and leave the file in the inbox.
   - With a large inbox, add rows to the plan file as you read, so nothing is lost if you are interrupted, and apply once at the end. One `apply` is one run, and one run is what `undo` puts back. If your tool has sub-agents you may give them files to read. They return plan rows only, and only you run `apply`.
   - Do not move or rename anything in `claim-files/` any other way.

6. Tell the user what happened.
   - The first time (`apply` printed `run 1`, or nothing could be sorted and there is no `sort_log.csv` yet), start the report with one or two sentences: to sort the files you read the first pages of each one. If the AI model line of `CASE_PROFILE.md` says "on this computer", say those pages were read by the model on this computer. Otherwise say what you read went to the company that runs you, including any ID number printed on those pages. This is a notice, not a question: the sort is already done, and they chose to put the files in the inbox.
   - **Sorted:** a table with the old name, the new name, the folder, and where the date came from. Mark every date that was handwritten, read from a poor scan, read by OCR, or chosen from several dates on the page, so they know which ones to check first.
   - **Still in the inbox:** each file, the reason, and the one question whose answer would let you sort it. For a zip you unpacked, say which of its contents are sorted and that the zip itself is safe for them to delete.
   - **Second copies:** say they are safe for the user to delete. Do not delete them yourself.
   - Ask them to look over the dates, because everything written later cites these records by name and you can misread a page or pick the wrong date on it. Say that "undo the last sort" puts every file from this sort back.
   - Do not repeat an ID number, a diagnosis or other details from the records in this report. File names, dates and folders are enough. If an old file name itself holds an ID number, shorten that name in the table.

7. Finish up.
   - Delete `sort_plan.json`.
   - Write every file still in the inbox to `./claim-workspace/inbox_waiting.md`: its name, the reason and the question. Replace the old list. If nothing is left, delete that file.
   - If a transcript or recording was sorted, ask whether everyone on the call agreed to be recorded before you work it up.
   - If the Storage line in `CASE_PROFILE.md` says Google Drive: nothing went to Drive. Any file this sort moved that was already on Drive is still there under its old name, and the next `pull` would bring it back into the inbox as a second copy. Say so, and offer to clear the old names: run `push`, then the `--delete` step at the end of `push`, which shows the list first. Before you show that list, check it against `sort_log.csv`: an old name is `inbox/` plus a value in the `from` column. Any other file on the list is on Drive and not on this computer, and it may be the only copy. Name it, say so, and do not run `--delete` until the veteran has brought it down with `pull` or said it can go.
   - Offer the next step: check the new records against the claim (role `va-evidence-auditor`), or ask what is still missing.

## When the veteran answers about a file still in the inbox

Write a plan row for it and apply it, as in step 5, then report and finish as in steps 6 and 7, so the file comes off `inbox_waiting.md`. This is a run of its own: "undo the last sort" now puts back only this file. A date, a source or what a page is, when the veteran gives it to you, counts: start the basis with `veteran:`.

## Undo

```
python scripts/sort_records.py undo
```
Puts every file from the last run back in the inbox under its old name. A file that was changed or moved since is left where it is and reported. Run `undo` once for one sort. Running it again puts back the sort before that.

- `undo --run <number>` puts back one earlier run and leaves later ones alone. Each `apply` prints its run number, and the `run` column of `sort_log.csv` shows which files each run moved. If the veteran asks to undo a sort that was not the last one, find its number there. If you cannot tell which sort they mean, ask.
- Undoing a run also undoes any correction made to its records since: each file goes back to the inbox under the name it arrived with. Say so.
- Files that came back are waiting to be sorted, not waiting on an answer. Do not add them to `inbox_waiting.md`, and do not sort them again until the veteran asks. Ask what was wrong with the sort, so the next one does not repeat it.

## Correct one record

When the user says a date, a name or a folder is wrong on a record that is already sorted, look at the page again first.
- If you misread it, correct it:
```
python scripts/sort_records.py correct "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf" --date 20230315 --source riverside-clinic --what visit-notes --basis "page 1, \"Date of service: 03/15/2023\""
```
- If the page does show the date you used and the veteran says the real date was different, tell them what the page says. The name follows the page unless they ask for their date. "It was the 14th, fix it" is asking for their date. Use it and write both in the basis: `veteran: visit was the 14th; page 1 says 03/15/2024`. Under Rule 0 the difference is stated, never smoothed over.

All four of `--date`, `--source`, `--what` and `--basis` are needed every time. Add `--folder <folder>` to move the record as well. The path is the one inside `claim-files/`. `correct` works on a record this skill sorted. For a record that was put in its folder by hand or by `pull` and never sorted, add `--adopt`. It does not work on a file still in the inbox. Never use it, with or without `--adopt`, on a working document (`Conditions.docx`, `Disability_Tracker.xlsx`, the interview guide, the rating reference, an analysis, an audit, a statement or the master report): other skills find those by name. It is not a run: to reverse it, correct it again. The old name is kept in the log. If an analysis or a statement already cites the old name, search `claim-files/va_claim/` for it and say where, so the citation can be fixed.
