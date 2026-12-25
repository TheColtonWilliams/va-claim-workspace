Send local changes from `./claim-files/` to the claim folder on Google Drive. Only when the user asks.

The local copy wins: a changed file replaces the one on Drive. Nothing on Drive is deleted.

1. Show what would change:
```
source .venv/bin/activate && gdrive sync ./claim-files --direction up --dry-run
```
2. If the command fails, stop and show the error. Otherwise give the user the list and wait for a yes.
3. Run it again without `--dry-run` and say what was sent.

Files the user deleted or renamed locally stay on Drive under the old name. To clear them, run the dry run with `--delete`, show the user every file that would go to Drive trash, and run it for real only after they agree to that list.
