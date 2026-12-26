List all documents in `./claim-files/` and provide a brief summary of each.

1. First, list all files recursively in `./claim-files/`
2. For each .docx and .xlsx file, read its content using the script:
   ```
   source .venv/bin/activate && python scripts/doc_read.py <file_path>
   ```
3. Present a table with: filename, type, and a 1-sentence summary of what the document contains.
4. For .pdf files, note them as PDF (read with your own file reader, or `python scripts/doc_read.py <file> --pages 1-3`).
5. Group files by subdirectory.
