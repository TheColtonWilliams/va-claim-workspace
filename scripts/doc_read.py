#!/usr/bin/env python3
"""Read a document as plain text, on this computer.

    doc_read.py FILE                         .docx, .xlsx, .csv, .txt, .md: the whole text
    doc_read.py FILE.pdf [--pages 1-3]       the words on those pages (default: the first three)
    doc_read.py PHOTO.jpg                    the words in a photo or scan, read by OCR
    doc_read.py FILE --find "knee"           only the lines that hold the word, with lines around them
    doc_read.py FILE --lines 200-400         only those lines

A scanned PDF page and a photo are read by OCR (scripts/ocr.py) when it is set up. OCR
misreads, so check any date or number against the page itself.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OCR_NOTE = "read by OCR on this computer: check dates and numbers against the page"
MOST_MATCHES = 40
MOST_OCR_PAGES = 20          # scanned pages read in one run: each takes several seconds


class Unreadable(Exception):
    """The file could not be read at all. The message says why."""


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


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:                       # an older Windows file: show it, do not refuse it
        return path.read_text(encoding="cp1252", errors="replace")


def read_csv_file(path: Path) -> str:
    return "\n".join(" | ".join(row) for row in csv.reader(read_text(path).splitlines()))


TEXT_READERS = {".docx": read_docx, ".xlsx": read_xlsx, ".csv": read_csv_file, ".txt": read_text,
                ".md": read_text, ".vtt": read_text, ".srt": read_text}
IMAGES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".gif", ".webp"}


def helpers():
    """The sorter and the OCR helper that live beside this script."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import ocr
    import sort_records
    return sort_records, ocr


def read_pdf(path: Path, pages: str = "1-3", use_ocr: bool = True) -> tuple[str, list[int]]:
    """The words on the pages asked for, and the numbers of the pages that could not be read."""
    sorter, ocr = helpers()
    reader, problem = sorter.open_pdf(path)
    if problem:
        raise Unreadable(f"{path.name}: {problem}")
    total = len(reader.pages)
    wanted = sorter.parse_pages(pages, total)
    can_ocr = use_ocr and ocr.available(for_pdf=True)
    out, unread, by_ocr = [], [], 0
    for number in wanted:
        text = sorter.page_text(reader, number - 1)
        if len(re.sub(r"\s", "", text)) >= 20:
            out += [f"=== page {number} of {total} ===", text]
        elif can_ocr and by_ocr < MOST_OCR_PAGES:
            by_ocr += 1
            if by_ocr == 4:
                print("Reading scanned pages by OCR. Each page takes several seconds.", file=sys.stderr, flush=True)
            try:
                words = ocr.pdf_page_text(path, number)
            except ocr.OcrError as error:
                words = ""
                out += [f"=== page {number} of {total} ===",
                        f"[OCR could not read this page ({error}). Look at the page itself.]"]
            else:
                out += [f"=== page {number} of {total} ({OCR_NOTE}) ===",
                        words or "[OCR found no words on this page. Look at the page itself.]"]
            if not words:
                unread.append(number)
        else:
            unread.append(number)
            out += [f"=== page {number} of {total} ===",
                    f"[Not read: this run already read {MOST_OCR_PAGES} scanned pages. Read this one with "
                    f"--pages {number}]" if can_ocr else
                    text or "[No text on this page. It is a scan: look at the page itself.]"]
    if not wanted:
        out.append(f"[{path.name} has {total} pages. None of the pages you asked for exist.]")
    elif max(wanted) < total:
        out.append(f"[{total - max(wanted)} more page(s) after page {max(wanted)}: add --pages "
                   f"{max(wanted) + 1}-{min(total, max(wanted) + 3)}]")
    if unread and use_ocr and not can_ocr:
        out.append("[To read scanned pages on this computer, set up OCR: python scripts/ocr.py check]")
    return "\n".join(out), unread


def read_image(path: Path, use_ocr: bool = True) -> str:
    _, ocr = helpers()
    if not use_ocr:
        raise Unreadable(f"{path.name} is a picture. It can only be read by OCR, and you asked for no OCR.")
    if not ocr.available():
        raise Unreadable(f"{path.name} is a picture. It can only be read by OCR, which is not set up on this "
                         f"computer: python scripts/ocr.py check")
    try:
        words = ocr.image_text(path)
    except ocr.OcrError as error:
        raise Unreadable(f"{path.name}: {error}.") from None
    return f"=== {path.name} ({OCR_NOTE}) ===\n" + (words or "[OCR found no words in this picture.]")


def read_whole(path: Path, pages: str = "1-3", use_ocr: bool = True) -> tuple[str, list[int]]:
    """The text, and for a PDF the pages that could not be read. Raises Unreadable."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return read_pdf(path, pages, use_ocr)
    if suffix in IMAGES:
        return read_image(path, use_ocr), []
    reader = TEXT_READERS.get(suffix)
    if reader is None:
        kinds = ", ".join([*TEXT_READERS, ".pdf", "and pictures"])
        return f"[Unsupported format: {suffix}. Supported: {kinds}]", []
    try:
        return reader(path), []
    except Exception as error:                       # a damaged or empty Word or Excel file
        raise Unreadable(f"{path.name} could not be read ({type(error).__name__}: {error}). It may be damaged "
                         f"or empty.") from None


def read_file(path: Path, pages: str = "1-3", use_ocr: bool = True) -> str:
    """The text of a file, or a bracketed line saying why it could not be read."""
    try:
        return read_whole(path, pages, use_ocr)[0]
    except Unreadable as error:
        return f"[{error}]"


def find_lines(text: str, word: str, context: int) -> str:
    """Only the lines that hold the word, each with its line number and the lines around it."""
    lines = text.split("\n")
    needle = word.lower()
    hits = [number for number, line in enumerate(lines) if needle in line.lower()]
    if not hits:
        return f"['{word}' was not found. {len(lines)} lines were searched.]"
    keep = sorted({n for hit in hits[:MOST_MATCHES] for n in range(max(0, hit - context),
                                                                   min(len(lines), hit + context + 1))})
    out, last = [], None
    for number in keep:
        if last is not None and number != last + 1:
            out.append("...")
        out.append(f"{number + 1}: {lines[number]}")
        last = number
    out.append(f"['{word}' is on {len(hits)} line(s) of {len(lines)}."
               + (f" Only the first {MOST_MATCHES} are shown." if len(hits) > MOST_MATCHES else "") + "]")
    return "\n".join(out)


def pick_lines(text: str, spec: str) -> str:
    lines = text.split("\n")
    match = re.fullmatch(r"([0-9]{1,7})-([0-9]{1,7})", spec.replace(" ", ""))
    if not match or int(match.group(1)) < 1 or int(match.group(2)) < int(match.group(1)):
        return f"[Cannot read the line range '{spec}': use a form like 200-400]"
    first, last = int(match.group(1)), min(int(match.group(2)), len(lines))
    if first > len(lines):
        return f"[The text has {len(lines)} line(s). There is no line {first}.]"
    out = [f"{number}: {lines[number - 1]}" for number in range(first, last + 1)]
    out.append(f"[lines {first}-{last} of {len(lines)}]")
    return "\n".join(out)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Read a document as plain text.")
    parser.add_argument("file")
    parser.add_argument("--pages", default=None, help="for a PDF: 1-3, 7, last, all (default 1-3)")
    parser.add_argument("--find", help="print only the lines that hold this word or phrase")
    parser.add_argument("--context", type=int, default=3, help="lines to show around each match (default 3)")
    parser.add_argument("--lines", help="print only these lines, for example 200-400")
    parser.add_argument("--no-ocr", action="store_true", help="never use OCR")
    args = parser.parse_args(argv)
    path = Path(args.file)
    if not path.is_file():
        print(f"File not found: {path}", file=sys.stderr)
        return 1
    # A search or a line range covers the whole document, so both count the same lines.
    pages = args.pages or ("all" if args.find or args.lines else "1-3")
    try:
        text, unread = read_whole(path, pages, not args.no_ocr)
    except (Unreadable, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    if args.find:
        text = find_lines(text, args.find, max(0, args.context))
        if unread:
            shown = ", ".join(str(n) for n in unread[:30]) + (" and more" if len(unread) > 30 else "")
            text += (f"\n[NOT SEARCHED: {len(unread)} page(s) had no words this script could read "
                     f"(pages {shown}). The word may be on one of them.]")
    elif args.lines:
        text = pick_lines(text, args.lines)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
