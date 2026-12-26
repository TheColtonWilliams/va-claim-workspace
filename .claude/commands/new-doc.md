Create a new document in `./claim-files/`.

The user will provide instructions as: $ARGUMENTS

1. Determine the filename and subdirectory from the user's instructions. Default to the root of `./claim-files/` unless specified.
2. Generate the document content based on the user's instructions.
3. Save the content to a temp .txt file in `claim-workspace/tmp/` (delete it afterwards), then create the .docx:
   ```
   source .venv/bin/activate && python scripts/doc_write.py "./claim-files/<filename>.docx" <temp_file>
   ```
4. Read it back to confirm: `source .venv/bin/activate && python scripts/doc_read.py "./claim-files/<filename>.docx"`
5. Show the user what was created.

Leave the file in `./claim-files/`. Do not send it to Drive unless the user asks.
