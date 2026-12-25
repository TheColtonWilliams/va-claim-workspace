Edit a document in `./claim-files/`.

The user will provide instructions as: $ARGUMENTS

1. Identify which file(s) the user wants to edit from `./claim-files/`. Search recursively, match partial names case-insensitively. If ambiguous, ask.
2. Read the current content: `source .venv/bin/activate && python scripts/doc_read.py <file_path>`
3. Apply the user's requested changes to the content.
4. Write the updated content back:
   - For .xlsx, do not use doc_write.py: change the cells with openpyxl, or ask the veteran to edit it.
   - For .docx, save the new content to a temp file in `claim-workspace/tmp/` (delete it afterwards), then: `source .venv/bin/activate && python scripts/doc_write.py <file_path> <temp_file>`
5. Read the file back to confirm the changes: `source .venv/bin/activate && python scripts/doc_read.py <file_path>`
6. Show the user a summary of what was changed.

IMPORTANT: The file stays in `./claim-files/` — do NOT push to remote automatically. The user will `/push` when ready.
