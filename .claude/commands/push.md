Send local changes from `./claim-files/` to the claim folder on Google Drive. Only when the user asks.

The local copy wins: a changed file replaces the one on Drive. Nothing on Drive is deleted.

If the Storage line in `CASE_PROFILE.md` says local only, is blank or still shows both choices, do not run any `gdrive` command. Tell the user their files live on this computer only and nothing was sent to Drive. If they answer that they have turned Drive on, write that on the Storage line and carry on.

If the line says Google Drive and `gdrive` answers "No Drive folder is set" or "rclone not found", stop and say Drive is not connected on this computer and nothing was sent.

In either of those cases, asking to send a file to Drive counts as bringing Drive up, so say once that turning it on is their choice and that the steps are under "Google Drive (optional)" in the README. Offer to walk them through those steps. They run `gdrive setup` and `gdrive init` themselves, because the sign-in and the choice of folder are theirs. Do not run either command for them.

1. Show what would change:
```
source .venv/bin/activate && gdrive sync ./claim-files --direction up --dry-run
```
2. If the command fails, stop and show the error. Otherwise give the user the list and wait for a yes.
3. Run it again without `--dry-run` and say what was sent.

Files the user deleted or renamed locally stay on Drive under the old name. To clear them, run the dry run with `--delete`, show the user every file that would go to Drive trash, and run it for real only after they agree to that list.
