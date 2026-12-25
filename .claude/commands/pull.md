Bring new files from the claim folder on Google Drive into `./claim-files/`. Use when the user asks for new files or has just finished a recorded session.

This never deletes or overwrites a local file.

1. See what is new:
```
source .venv/bin/activate && gdrive sync ./claim-files --direction down --dry-run
```
2. If the command fails, stop and show the error. Otherwise tell the user what would arrive, then run it without `--dry-run`.
3. Google Docs and Sheets are skipped by the step above. Meeting notes and transcripts are usually Google Docs. List them with `gdrive ls -r`. Google Docs, Sheets and Slides show `-` in the Size column and a name ending in .docx, .xlsx or .pptx. Fetch each one that has no local copy into its matching folder, using the path exactly as listed:
```
source .venv/bin/activate && gdrive download "<path on Drive>" "./claim-files/<folder>"
```
4. If a file here is older than the one on Drive, do not replace it on your own. Ask, then add `--overwrite`.
5. List what arrived.
