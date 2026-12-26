Bring new files from the claim folder on Google Drive into `./claim-files/`. Use only in a workspace that uses Drive, when the user asks what is new on Drive. For a file that is already on this computer, see "Working with files" in AGENTS.md.

This never deletes or overwrites a local file.

If the Storage line in `CASE_PROFILE.md` says local only, is blank or still shows both choices, do not run any `gdrive` command. Tell the user their files live on this computer only, so there is nothing to bring down, and that new records go into `./claim-files/inbox/` for you to sort (skill `sort-records`). If they answer that they have turned Drive on, write that on the Storage line and carry on.

If the line says Google Drive and `gdrive` answers "No Drive folder is set" or "rclone not found", stop and say Drive is not connected on this computer.

In either of those cases, asking what is on Drive counts as bringing Drive up, so say once that turning it on is their choice and that the steps are under "Google Drive (optional)" in the README. Offer to walk them through those steps. They run `gdrive setup` and `gdrive init` themselves, because the sign-in and the choice of folder are theirs. Do not run either command for them.

1. See what is new:
```
source .venv/bin/activate && gdrive sync ./claim-files --direction down --dry-run
```
2. If the command fails, stop and show the error. Otherwise tell the user what would arrive, then run it without `--dry-run`.
3. Google Docs and Sheets are skipped by the step above. Meeting notes and transcripts are usually Google Docs. List them with `gdrive ls -r`. Google Docs, Sheets and Slides show `-` in the Size column and a name ending in .docx, .xlsx or .pptx. Fetch each one that has no local copy into its matching folder, using the path exactly as listed. One in Drive's `inbox/` folder that was sorted before has a local copy under its new name: if its name is in the `from` column of `./claim-files/sort_log.csv` on a row with status `sorted`, skip it. Clearing old names with `--delete` never removes a Google Doc from Drive, so without this check it would come down again on every pull:
```
source .venv/bin/activate && gdrive download "<path on Drive>" "./claim-files/<folder>"
```
4. If a file here is older than the one on Drive, do not replace it on your own. Ask, then add `--overwrite`.
5. List what arrived. If anything arrived in `./claim-files/inbox/`, sort it with the `sort-records` skill.
