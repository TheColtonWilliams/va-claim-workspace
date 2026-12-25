#!/usr/bin/env python3
"""Read document content as plain text. Supports .docx, .xlsx, .csv, .txt."""

import csv
import io
import sys
from pathlib import Path


def read_docx(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    lines = []
    for para in doc.paragraphs:
        lines.append(para.text)
    # Also read tables
    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            lines.append(" | ".join(cells))
    return "\n".join(lines)


def read_xlsx(path: Path) -> str:
    from openpyxl import load_workbook
    wb = load_workbook(str(path), data_only=True)
    output = []
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        output.append(f"=== Sheet: {sheet_name} ===")
        for row in ws.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            output.append(" | ".join(cells))
    return "\n".join(output)


def read_csv_file(path: Path) -> str:
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        lines = []
        for row in reader:
            lines.append(" | ".join(row))
    return "\n".join(lines)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def read_file(path: Path) -> str:
    suffix = path.suffix.lower()
    readers = {
        ".docx": read_docx,
        ".xlsx": read_xlsx,
        ".csv": read_csv_file,
        ".txt": read_text,
        ".md": read_text,
    }
    reader = readers.get(suffix)
    if reader is None:
        return f"[Unsupported format: {suffix}. Supported: {', '.join(readers.keys())}]"
    return reader(path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: doc_read.py <file_path>", file=sys.stderr)
        sys.exit(1)
    p = Path(sys.argv[1])
    if not p.exists():
        print(f"File not found: {p}", file=sys.stderr)
        sys.exit(1)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(read_file(p))
