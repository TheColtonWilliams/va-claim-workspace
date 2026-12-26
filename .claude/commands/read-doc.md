Read a document from `./claim-files/` and display its full content.

The user will provide a filename or partial match as: $ARGUMENTS

1. Find the matching file in `./claim-files/` (search recursively, match partial names case-insensitively)
2. If multiple matches, list them and ask the user to pick
3. Read the file content:
   - For .docx/.xlsx/.csv: `source .venv/bin/activate && python scripts/doc_read.py <file_path>`
   - For .pdf: use your own file reader, or `python scripts/doc_read.py <file> --pages 1-3` (it reads scanned pages by OCR when that is set up)
   - For .txt/.md: use your own file reader, or `python scripts/doc_read.py <file>`
4. Display the full content
