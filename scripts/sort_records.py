#!/usr/bin/env python3
"""Sort the inbox: list what is waiting, read a file's text, move it under a dated name, undo.

The veteran drops everything into claim-files/inbox/. The assistant reads each file and
decides its date, who produced it, what it is and which folder it belongs in. This script
does the moving, and only the moving:

    sort_records.py list                      what is waiting, and what kind of file each is
    sort_records.py text FILE [--pages 1-3]   the words on those pages (scans by local OCR, if set up)
    sort_records.py apply PLAN.json           name and move every row of the plan
    sort_records.py undo [--run N]            put a run back where it was (default: the last one)
    sort_records.py correct FILE --date ...   correct the name or folder of a record already sorted

It never deletes a record, never replaces one, never changes what is inside one and never
moves anything outside claim-files/. Every move is written to claim-files/sort_log.csv
before it happens.
"""

from __future__ import annotations

import argparse
import csv
import errno
import hashlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INBOX = "inbox"
LOG = "sort_log.csv"
LOCK = ".sort_records.lock"
LOG_FIELDS = ["run", "when", "from", "to", "sha256", "date", "source", "what", "basis", "status", "was"]
NEEDED = ["run", "from", "to", "sha256", "status"]

KINDS = {
    "pdf": {".pdf"},
    "image": {".jpg", ".jpeg", ".png", ".heic", ".tif", ".tiff", ".gif", ".bmp", ".webp"},
    "document": {".docx", ".doc", ".xlsx", ".xls", ".csv", ".txt", ".rtf", ".odt", ".md"},
    "recording": {".m4a", ".mp3", ".wav", ".mp4", ".mov", ".webm"},
    "captions": {".vtt", ".srt"},
    "archive": {".zip"},
}
SKIP_NAMES = {".ds_store", "thumbs.db", "desktop.ini"}
DOUBLE_EXTENSIONS = (".tar.gz", ".tar.bz2", ".tar.xz")
FIELD = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
ID_DIGITS = re.compile(r"[0-9]{9,}|(?<![0-9])[0-9]{3}-[0-9]{2}-[0-9]{4}(?![0-9])")
# Not ID numbers: a form number followed by a month and year (dd-214-06-2012), and a date-time stamp.
FORM_DATE = re.compile(r"(?<![a-z0-9])(?:dd|da|sf)-[0-9]{3}-(?:0[1-9]|1[0-2])-(?:19|20)[0-9]{2}(?![0-9])")
STAMP = re.compile(r"(?<![0-9])(?:19|20)[0-9]{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12][0-9]|3[01])[0-9]{4}(?:[0-9]{2})?(?![0-9])")
WORKING_DOCUMENT = re.compile(r"_[A-Z][A-Z_]{3,}$")      # ..._ANALYSIS, ..._EVIDENCE_AUDIT
FORMULA_STARTS = ("=", "+", "-", "@", "'")


class PlanError(Exception):
    """A row of the plan that cannot be sorted as written."""


class Stop(Exception):
    """The command cannot go on safely. The message says why, in plain words."""


def extension(path: Path) -> str:
    """The file's extension in lowercase, or '' when what follows the last dot is not one."""
    name = path.name.lower().rstrip(" .")
    for double in DOUBLE_EXTENSIONS:
        if name.endswith(double):
            return double
    ext = Path(name).suffix
    return ext if re.fullmatch(r"\.[a-z0-9]{1,8}", ext) and not ext[1:].isdigit() else ""


def kind_of(path: Path) -> str:
    ext = extension(path)
    return next((kind for kind, exts in KINDS.items() if ext in exts), "other")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def same_file(one: Path, other: Path) -> bool:
    try:
        return os.path.samefile(one, other)
    except OSError:
        return False


def inside(path: Path, parent: Path) -> bool:
    """True when path is parent or lies under it. Compares the folders themselves, not their spelling."""
    try:
        here = path.resolve()
    except (OSError, ValueError):
        return False
    return any(same_file(candidate, parent) for candidate in (here, *here.parents))


def relative(path: Path, files: Path) -> str:
    return path.resolve().relative_to(files.resolve()).as_posix()


def is_system_file(path: Path, inbox: Path) -> bool:
    parts = path.relative_to(inbox).parts
    return (path.name.lower() in SKIP_NAMES or path.name.startswith("._")
            or path.name == LOCK or "__MACOSX" in parts)


def waiting(files: Path) -> list[Path]:
    """Every file in the inbox, in name order. Links and system files are left out."""
    inbox = files / INBOX
    found = [p for p in inbox.rglob("*")
             if p.is_file() and not p.is_symlink() and not is_system_file(p, inbox)]
    return sorted(found, key=lambda p: p.relative_to(inbox).as_posix().lower())


def sorted_hashes(files: Path, sizes: set[int]) -> dict[str, str]:
    """sha256 -> path for files already outside the inbox. Only files whose size could match are read."""
    inbox = files / INBOX
    hashes: dict[str, str] = {}
    for path in sorted(files.rglob("*")):
        try:
            if (path.is_symlink() or not path.is_file() or inbox in path.parents or path.parent == files
                    or path.name.endswith(".part") or path.stat().st_size not in sizes):
                continue
            hashes.setdefault(sha256(path), path.relative_to(files).as_posix())
        except OSError:
            continue
    return hashes


# ---------------------------------------------------------------- the log

def read_log(files: Path) -> tuple[list[dict], list[str]]:
    """Return (rows, the veteran's own extra columns). Refuses a log it cannot trust."""
    path = files / LOG
    if not path.exists():
        return [], []
    try:
        with open(path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            header = list(reader.fieldnames or [])
    except (OSError, ValueError, csv.Error) as error:
        raise Stop(f"{LOG} cannot be read ({error}). Nothing was moved.") from None
    missing = [name for name in NEEDED if name not in header]
    if header and missing:
        raise Stop(f"{LOG} has lost its columns ({', '.join(missing)}). It may have been saved by a "
                   f"spreadsheet in another format. Nothing was moved. Its first line should be: "
                   f"{','.join(LOG_FIELDS)}")
    spill = max((len(row.get(None) or []) for row in rows), default=0)
    notes = [f"note_{number + 1}" for number in range(spill)]   # cells typed past the last heading
    for row in rows:
        for name, value in zip(notes, row.pop(None, None) or []):
            row[name] = value
        for name in LOG_FIELDS:
            row[name] = row.get(name) or ""
        for name in ("from", "was", "basis"):       # take off the guard write_log put on
            if row[name][:1] == "'" and row[name][1:2] in FORMULA_STARTS:
                row[name] = row[name][1:]
    return rows, [name for name in header if name and name not in LOG_FIELDS] + \
        [name for name in notes if name not in header]


def write_log(files: Path, rows: list[dict], extra: list[str]) -> None:
    """Write the whole log beside the old one, then swap. The old log is never cut short."""
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=LOG_FIELDS + extra, restval="", extrasaction="ignore")
    writer.writeheader()
    for row in rows:
        safe = dict(row)
        for name in ("from", "was", "basis"):       # a spreadsheet must not run a cell as a formula
            if (safe.get(name) or "")[:1] in FORMULA_STARTS:
                safe[name] = "'" + safe[name]
        writer.writerow(safe)
    temp = files / f"{LOG}.{os.getpid()}.tmp"
    try:
        handle = os.fdopen(os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644), "wb")
        with handle:                                 # a new file of our own: never written through a link
            handle.write(b"\xef\xbb\xbf" + buffer.getvalue().encode("utf-8", "backslashreplace"))
            handle.flush()
            os.fsync(handle.fileno())
        for attempt in range(10):
            try:
                os.replace(temp, files / LOG)
                break
            except PermissionError:                  # another program has the log open for a moment
                if attempt == 9:
                    raise
                time.sleep(0.3)
    except OSError as error:
        try:
            os.unlink(temp)
        except OSError:
            pass
        raise Stop(f"{LOG} cannot be written ({error.strerror or error}). Close it if it is open in "
                   f"another program, then try again.") from None


def run_number(row: dict) -> int | None:
    text = (row.get("run") or "").strip()
    return int(text) if text.isascii() and text.isdigit() else None


def reconcile(files: Path, log: list[dict]) -> bool:
    """Put right the rows a stopped run left marked sorted. True when a row changed."""
    inbox = files / INBOX
    changed = False
    for row in log:
        if row["status"] != "sorted" or not row["to"] or not row["from"]:
            continue
        there, home = files / row["to"], inbox / row["from"]
        try:
            if not inside(home.parent, inbox) or home.is_symlink() or not home.is_file():
                continue
            if not inside(there.parent, files) or inside(there, inbox):
                continue
            if same_file(there, home):
                os.unlink(home)                      # one file under both names: finish the move
                changed = True
            elif sha256(home) == row["sha256"]:
                if there.is_file() and not there.is_symlink() and there.stat().st_size == 0:
                    os.unlink(there)                 # the empty name a stopped copy had reserved
                if not os.path.lexists(there):
                    row["status"] = "interrupted"    # logged, never moved: it is still in the inbox
                    changed = True
        except OSError:
            continue
    return changed


class Lock:
    """One sort at a time. The system drops the lock when this process ends, however it ends."""

    def __init__(self, files: Path):
        self.path = files / LOCK
        self.handle = None

    def __enter__(self):
        try:
            self.handle = open(self.path, "a+b")     # never deleted, so there is nothing to go stale
        except OSError as error:
            raise Stop(f"claim-files/ cannot be written to ({error.strerror or error}).") from None
        try:
            if os.name == "nt":
                import msvcrt
                self.handle.seek(0)
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            if error.errno in (errno.EACCES, errno.EAGAIN, getattr(errno, "EDEADLK", -1)):
                self.handle.close()
                self.handle = None
                raise Stop("Another sort is running right now. Nothing was moved. Wait for it to finish, "
                           "then try again.") from None
            # A drive that cannot hold a lock: go on. A move still cannot replace a file.
        return self

    def __exit__(self, *exc):
        if self.handle:
            self.handle.close()                      # closing releases the lock; the file stays


NO_LINKS = {errno.EXDEV, errno.EPERM, errno.EMLINK, errno.ENOSYS, errno.EACCES,
            getattr(errno, "ENOTSUP", -1), getattr(errno, "EOPNOTSUPP", -1)}


class BothNames(OSError):
    """The file now has its new name and its old one, and the old one could not be taken away."""


def drop_source(source: Path, target: Path) -> None:
    try:
        os.unlink(source)
    except OSError as error:
        try:
            os.unlink(target)                        # back to one copy, in the old place
        except OSError:
            raise BothNames(error.errno, f"{source.name} is now also at {target.name}, and its old name "
                            f"could not be removed ({error.strerror}). Close the file if it is open and "
                            f"delete the old name by hand") from None
        raise


def move_no_replace(source: Path, target: Path) -> None:
    """Move one file. Raises FileExistsError if the target name is taken. Never copies over anything."""
    if os.name == "nt":
        try:
            os.rename(source, target)                # on Windows: one step, and it refuses a name that exists
            return
        except FileExistsError:
            raise
        except OSError as error:
            if getattr(error, "winerror", None) != 17:   # 17: the folder is on another drive, so copy
                raise
    else:
        try:
            os.link(source, target)                  # refuses a name that exists, link or not
        except FileExistsError:
            raise
        except OSError as error:
            if error.errno not in NO_LINKS:          # anything but "this drive has no hard links"
                raise
        else:
            drop_source(source, target)
            return
    part = target.with_name(f".{target.name}.{os.getpid()}.part")
    try:
        with open(source, "rb") as reader, open(part, "xb") as writer:
            shutil.copyfileobj(reader, writer)
            writer.flush()
            os.fsync(writer.fileno())
        try:
            shutil.copystat(source, part)
        except OSError:
            pass                                     # some drives refuse it; the contents are what matter
        if sha256(part) != sha256(source):
            raise OSError(0, f"the copy of {source.name} did not match, so it stays where it was")
        os.close(os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644))   # take the name: ours alone
        os.replace(part, target)                     # replaces only the empty file made on the line above
    except BaseException:
        try:
            os.unlink(part)
        except OSError:
            pass
        raise
    drop_source(source, target)


def free_name(folder: Path, stem: str, ext: str, taken: set[Path], allow: Path | None = None) -> Path:
    target = folder / f"{stem}{ext}"
    number = 2
    while (os.path.lexists(target) and not (allow and same_file(target, allow))) or target in taken:
        target = folder / f"{stem}_{number}{ext}"
        number += 1
    return target


# ---------------------------------------------------------------- reading PDFs

def open_pdf(path: Path):
    """Return (reader, problem). One of the two is None."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None, "pypdf is not installed: run the setup again (pip install -e .)"
    try:
        reader = PdfReader(str(path))
        if reader.is_encrypted and not reader.decrypt(""):
            return None, "locked: it needs a password"
        len(reader.pages)
        return reader, None
    except Exception as error:  # a damaged file must not stop the whole list
        if type(error).__name__ == "DependencyError":
            return None, "protected: run the setup again (pip install -e .) so it can be read"
        return None, f"cannot open: {type(error).__name__}"


def page_text(reader, index: int) -> str:
    try:
        return (reader.pages[index].extract_text() or "").strip()
    except Exception:
        return ""


def pdf_summary(path: Path) -> str:
    reader, problem = open_pdf(path)
    if problem:
        return problem
    total = len(reader.pages)
    if total == 0:
        return "0 pages"
    sample = [len(re.sub(r"\s", "", page_text(reader, i))) >= 20 for i in range(min(total, 3))]
    words = "has text" if all(sample) else "scan: no text layer" if not any(sample) \
        else "part text, part scan"
    return f"{total} page{'s' if total != 1 else ''}, {words}"


def parse_pages(spec: str, total: int) -> list[int]:
    pages: list[int] = []
    for part in spec.replace(" ", "").split(","):
        if not part:
            continue
        if part == "last":
            first = last = total
        elif part == "all":
            first, last = 1, total
        else:
            match = re.fullmatch(r"([0-9]{1,7})(?:-([0-9]{1,7}|last))?", part)
            if not match:
                raise ValueError(f"cannot read the page list '{spec}': use forms like 1-3, 7, last")
            first = int(match.group(1))
            last = first if match.group(2) is None else total if match.group(2) == "last" \
                else int(match.group(2))
            if first < 1 or last < first:
                raise ValueError(f"'{part}' is not a page range: pages start at 1 and a range runs low to high")
        pages.extend(range(max(first, 1), min(last, total) + 1))
    return list(dict.fromkeys(pages))


# ---------------------------------------------------------------- checking a plan

def check_date(text: str) -> str:
    parts = text.split("-")
    if len(parts) not in (1, 2) or not all(re.fullmatch(r"[0-9]{8}", p) for p in parts):
        raise PlanError(f"date '{text}' must be YYYYMMDD, or YYYYMMDD-YYYYMMDD for a file that covers a range")
    today = date.today()
    days = []
    for index, part in enumerate(parts):
        try:
            day = date(int(part[:4]), int(part[4:6]), int(part[6:]))
        except ValueError:
            raise PlanError(f"date '{part}' is not a real calendar date") from None
        if day.year < 1900 or (index == 0 and day > today):
            raise PlanError(f"date '{part}' is before 1900 or in the future")
        days.append(day)
    if len(days) == 2:
        first, last = days
        if first > last:
            raise PlanError(f"date range '{text}' ends before it starts")
        month_end = (first.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        whole_month = first.day == 1 and last == month_end
        whole_year = (first.month, first.day) == (1, 1) and last == date(first.year, 12, 31)
        if last > today and not (whole_month or whole_year):   # a month or year still running is allowed
            raise PlanError(f"date '{parts[1]}' is in the future")
    return text


def check_field(label: str, text: str) -> str:
    if not FIELD.fullmatch(text) or len(text) > 60:
        raise PlanError(f"{label} '{text}' must be lowercase letters, digits and hyphens, 60 characters at most")
    return text


def id_like(text: str) -> str | None:
    """Say what in the text is shaped like an ID number, without repeating it. None when nothing is."""
    plain = unicodedata.normalize("NFKC", text).lower()
    plain = re.sub(r"[\s.\u2010-\u2015\u2212-]+", "-", plain)   # spaces, dots and every kind of dash
    match = ID_DIGITS.search(STAMP.sub(" ", FORM_DATE.sub(" ", plain)))
    if not match:
        return None
    found = match.group(0)
    return "digits shaped like 000-00-0000" if "-" in found else f"{len(found)} digits in a row"


def check_basis(text: str) -> str:
    text = " ".join("".join(ch for ch in text if ch.isprintable() or ch.isspace()).split())
    if not text:
        raise PlanError("missing basis")
    found = id_like(text)
    if found:
        raise PlanError(f"the basis holds {found}, which looks like an ID number. Quote only the words that "
                        f"show the date. If it is a phone number, a time or a page count, leave it out")
    return text


def check_stem(stem: str) -> str:
    found = id_like(stem.split("_", 1)[1].replace("_", "-"))
    if found:
        raise PlanError(f"the name '{stem}' holds {found}, which looks like an ID number: leave it out of "
                        f"file names")
    return stem


def check_folder(text: str | None, files: Path, default: Path | None = None) -> Path:
    if text is None and default is not None:
        return default
    folder = files / str(text).strip().strip("/")
    inbox = files / INBOX
    if not inside(folder, files) or same_file(folder, files) or inside(folder, inbox):
        raise PlanError(f"folder '{text}' must be a folder inside claim-files/, not the inbox")
    if not folder.is_dir():
        raise PlanError(f"folder '{text}' does not exist: use one that does")
    try:
        if not os.access(folder, os.W_OK):
            raise OSError
        with tempfile.TemporaryFile(dir=folder):     # the real test: os.access says yes to every Windows folder
            pass
    except OSError:
        raise PlanError(f"folder '{text}' cannot be written to") from None
    return folder.resolve()


def check_row(row: dict, files: Path) -> dict:
    """Validate one plan row and return it with its source path and target folder."""
    if not isinstance(row, dict):
        raise PlanError("each row must be an object")
    keys = ("from", "folder", "date", "source", "what", "basis")
    missing = [key for key in keys if not isinstance(row.get(key), str) or not row[key].strip()]
    if missing:
        raise PlanError(f"missing {', '.join(missing)} (each must be text in quotes)")
    if any(ord(ch) < 32 for key in ("from", "folder") for ch in row[key]):
        raise PlanError("a file or folder name holds a character that cannot be used")
    try:
        row["from"].encode("utf-8")
    except UnicodeEncodeError:
        raise PlanError("this file's name has characters that cannot be recorded: rename it in the inbox "
                        "first") from None
    inbox = files / INBOX
    source = inbox / row["from"]
    if source.is_symlink() or not source.is_file() or not inside(source, inbox) \
            or same_file(source.parent, files):
        raise PlanError(f"'{row['from']}' is not a file in the inbox")
    if source.stat().st_size == 0:
        raise PlanError(f"'{row['from']}' is empty (0 bytes): leave it in the inbox")
    if not os.access(source.parent, os.W_OK):
        raise PlanError(f"'{row['from']}' is in a folder that cannot be changed, so it cannot be moved")
    folder = check_folder(row["folder"], files)
    day = check_date(row["date"].strip())
    src = check_field("source", row["source"].strip())
    what = check_field("what", row["what"].strip())
    stem = check_stem(f"{day}_{src}_{what}")
    ext = extension(source)
    if len(f"{stem}_99{ext}".encode()) > 200:
        raise PlanError(f"the name '{stem}{ext}' would be too long: shorten the source or the what")
    return {"source": source, "folder": folder, "from": relative(source, inbox), "date": day,
            "src": src, "what": what, "stem": stem, "ext": ext, "basis": check_basis(row["basis"])}


# ---------------------------------------------------------------- commands

def find(text: str, *bases: Path) -> Path | None:
    """The file the user named, tried against each base folder in turn."""
    for base in bases:
        candidate = base / text
        if candidate.is_file():
            return candidate
    return None


def cmd_list(files: Path, args) -> int:
    paths = waiting(files)
    if not paths:
        print(f"Nothing is waiting in {INBOX}/.")
        return 0
    inbox = files / INBOX
    sizes = {}
    for path in paths:
        try:
            sizes[path] = path.stat().st_size
        except OSError:
            sizes[path] = -1
    here = sorted_hashes(files, {size for size in sizes.values() if size > 0})
    seen: dict[str, str] = {}
    rows = []
    for path in sorted(paths, key=lambda p: (len(p.name), p.relative_to(inbox).as_posix().lower())):
        rel = path.relative_to(inbox).as_posix()               # of identical files, the plainest name is kept
        size, kind = sizes[path], kind_of(path)
        if size <= 0:
            note = "EMPTY FILE (0 bytes): download it again" if size == 0 else "cannot be read"
        else:
            try:
                digest = sha256(path)
            except OSError:
                digest, note = "", "cannot be read"
            else:
                note = pdf_summary(path) if kind == "pdf" else ""
                if digest in here:
                    note = f"ALREADY HERE as {here[digest]}"
                elif digest in seen:
                    note = f"SAME FILE as {seen[digest]}"
                seen.setdefault(digest, rel)
        rows.append({"file": rel, "kind": kind, "size": "under 1 KB" if size < 1024 else f"{size // 1024} KB",
                     "note": note})
    rows.sort(key=lambda row: row["file"].lower())
    if args.json:
        print(json.dumps(rows, indent=1))
        return 0
    print(f"{len(rows)} file{'s' if len(rows) != 1 else ''} waiting in {INBOX}/:")
    for row in rows:
        print(f"- {row['file']}  [{row['kind']}, {row['size']}{', ' + row['note'] if row['note'] else ''}]")
    return 0


def load_ocr():
    """The local OCR helper beside this script, or None if it is not there."""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import ocr
        return ocr
    except ImportError:
        return None


OCR_NOTE = "read by OCR on this computer: check dates and numbers against the page"


def cmd_text(files: Path, args) -> int:
    path = find(args.file, files / INBOX, files, Path.cwd())
    if path is None:
        print(f"No such file: {args.file}. Give the name as `list` prints it.", file=sys.stderr)
        return 1
    kind = kind_of(path)
    if args.ocr and args.no_ocr:
        print("Give --ocr or --no-ocr, not both.", file=sys.stderr)
        return 1
    ocr = None if args.no_ocr else load_ocr()
    if kind == "image":
        if args.no_ocr:
            print("This is a picture. It can only be read by OCR, and you asked for no OCR. Look at the "
                  "picture itself.", file=sys.stderr)
            return 1
        if ocr is None or not ocr.available():
            print("This picture can only be read by OCR, which is not set up on this computer. Look at the "
                  "picture itself, or run: python scripts/ocr.py check", file=sys.stderr)
            return 1
        try:
            text = ocr.image_text(path)
        except ocr.OcrError as error:
            print(f"{path.name}: {error}.", file=sys.stderr)
            return 1
        print(f"=== {path.name} ({OCR_NOTE}) ===")
        print(text if text else "[OCR found no words in this picture. Look at the picture itself.]")
        return 0
    if kind != "pdf":
        print("This command reads PDFs and pictures. Read other files with doc_read.py or your own file "
              "reader.", file=sys.stderr)
        return 1
    reader, problem = open_pdf(path)
    if problem:
        print(f"{path.name}: {problem}", file=sys.stderr)
        return 1
    total = len(reader.pages)
    try:
        pages = parse_pages(args.pages, total)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    can_ocr = ocr is not None and ocr.available(for_pdf=True)
    if args.ocr and not can_ocr:
        print("OCR is not set up on this computer, so --ocr changes nothing: python scripts/ocr.py check",
              file=sys.stderr)
    unread = 0
    for number in pages:
        text = page_text(reader, number - 1)
        has_text = len(re.sub(r"\s", "", text)) >= 20
        if has_text and not (args.ocr and can_ocr):
            print(f"=== page {number} of {total} ===")
            print(text)
            continue
        if can_ocr:
            try:
                words = ocr.pdf_page_text(path, number)
            except ocr.OcrError as error:
                if has_text:                          # --ocr failed: the page's own text is still there
                    print(f"=== page {number} of {total} (OCR failed: {error}. This is the page's own "
                          f"text layer) ===")
                    print(text)
                    continue
                words = f"[OCR could not read this page ({error}). Look at the page itself.]"
            print(f"=== page {number} of {total} ({OCR_NOTE}) ===")
            print(words if words else "[OCR found no words on this page. Look at the page itself.]")
            continue
        unread += 1
        print(f"=== page {number} of {total} ===")
        print(text if text else "[No text on this page. It is a scan: look at the page itself.]")
    if not pages:
        print(f"{path.name} has {total} pages. None of the pages you asked for exist.")
    if unread and not args.no_ocr:
        print("\nTo read scanned pages on this computer, set up OCR: python scripts/ocr.py check")
    return 0


def cmd_apply(files: Path, args) -> int:
    try:
        plan = json.loads(Path(args.plan).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as error:
        print(f"Cannot read the plan: {error}", file=sys.stderr)
        return 1
    if not isinstance(plan, list) or not plan:
        print("The plan must be a list with at least one row.", file=sys.stderr)
        return 1

    log, extra = read_log(files)
    if not args.dry_run and reconcile(files, log):   # finish or mark what a stopped run left behind
        write_log(files, log, extra)

    rows, problems, used = [], [], set()
    for number, raw in enumerate(plan, 1):
        try:
            row = check_row(raw, files)
            row["digest"] = sha256(row["source"])    # a file that cannot be read stops the plan here
            info = row["source"].stat()
            if (info.st_dev, info.st_ino) in used:
                raise PlanError(f"'{row['from']}' is in the plan twice")
            used.add((info.st_dev, info.st_ino))
            rows.append(row)
        except PlanError as error:
            problems.append(f"row {number}: {error}")
        except OSError as error:
            problems.append(f"row {number}: {error.strerror or error}")
    if problems:
        print("Nothing was moved. Correct these rows from the documents and run the whole plan again:",
              file=sys.stderr)
        for problem in problems:
            print(f"- {problem}", file=sys.stderr)
        return 1

    here = sorted_hashes(files, {row["source"].stat().st_size for row in rows})
    run = str(max([run_number(r) or 0 for r in log] or [0]) + 1)
    when = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not args.dry_run:
        write_log(files, log, extra)                 # stop here, before any move, if the log is locked
    taken: set[Path] = set()
    moved: list[dict] = []
    skipped = 0
    for row in rows:
        digest = row["digest"]
        if digest in here:
            print(f"SKIPPED  {row['from']}: the same file is already here as {here[digest]}. "
                  f"It stays in the inbox.")
            skipped += 1
            continue
        target = free_name(row["folder"], row["stem"], row["ext"], taken)
        to = relative(target, files)
        if args.dry_run:
            taken.add(target)
            here[digest] = to
            moved.append(row)
            print(f"WOULD MOVE  {row['from']}  ->  {to}")
            continue
        entry = {"run": run, "when": when, "from": row["from"], "to": to, "sha256": digest,
                 "date": row["date"], "source": row["src"], "what": row["what"],
                 "basis": row["basis"], "status": "sorted", "was": ""}
        log.append(entry)
        write_log(files, log, extra)                 # the log knows before the disk changes
        try:
            while True:
                try:
                    move_no_replace(row["source"], target)
                    break
                except FileExistsError:              # the name was taken since we looked
                    taken.add(target)
                    target = free_name(row["folder"], row["stem"], row["ext"], taken)
                    entry["to"] = to = relative(target, files)
                    write_log(files, log, extra)
        except BothNames as error:                   # it did move, so its row stays
            print(f"STOPPED at {row['from']}: {error.strerror}. {len(moved)} moved before it (run {run}).",
                  file=sys.stderr)
            return 1
        except OSError as error:
            log.remove(entry)
            write_log(files, log, extra)
            print(f"STOPPED at {row['from']}: {error.strerror or error}. It is still in the inbox, and so are "
                  f"the rows after it. {len(moved)} moved before it (run {run}).", file=sys.stderr)
            return 1
        here[digest] = to
        moved.append(row)
        print(f"MOVED  {row['from']}  ->  {to}")
    if not args.dry_run:
        inbox = files / INBOX
        for parent in sorted({row["source"].parent for row in moved}, key=lambda p: -len(p.parts)):
            while parent != inbox and inbox in parent.parents and not parent.is_symlink():
                try:
                    parent.rmdir()                   # only succeeds on an empty folder
                except OSError:
                    break
                parent = parent.parent
    count = len(moved)
    print(f"{count} would be moved, {skipped} skipped as already here." if args.dry_run
          else f"{count} moved (run {run}), {skipped} skipped as already here.")
    if moved and not args.dry_run:
        print(f"The list of moves is in claim-files/{LOG}. To put this run back: "
              f"sort_records.py undo --run {run}")
    return 0


def cmd_undo(files: Path, args) -> int:
    log, extra = read_log(files)
    if reconcile(files, log):
        write_log(files, log, extra)
    live = [r for r in log if r["status"] == "sorted" and run_number(r) is not None]
    if not live:
        print("There is nothing to undo.")
        return 0
    runs = sorted({run_number(r) for r in live})
    if args.run is None:                             # the newest run that still has a file to put back
        usable = [n for n in runs if any(run_number(r) == n and (files / r["to"]).is_file() for r in live)]
        run = (usable or runs)[-1]
    elif args.run.isascii() and args.run.isdigit() and int(args.run) in runs:
        run = int(args.run)
    else:
        print(f"There is no run '{args.run}' to undo. Runs that can be put back: "
              f"{', '.join(str(n) for n in runs)}.", file=sys.stderr)
        return 1
    write_log(files, log, extra)
    back = stayed = 0
    inbox = files / INBOX
    for row in live:
        if run_number(row) != run:
            continue
        current, home = files / row["to"], inbox / row["from"]
        reason = None
        if not row["to"] or not row["from"] or not inside(current, files) or inside(current, inbox) \
                or not inside(home.parent, inbox):
            reason = "its logged path is not usable"
        elif current.is_symlink() or not current.is_file():
            reason = "it is no longer at that path"
        elif os.path.lexists(home):
            reason = f"{INBOX}/{row['from']} exists again"
        else:
            try:
                if sha256(current) != row["sha256"]:
                    reason = "it has changed since it was sorted"
                else:
                    home.parent.mkdir(parents=True, exist_ok=True)
                    move_no_replace(current, home)
            except BothNames as error:               # it is back in the inbox, and still at its sorted name
                print(f"NOTE  {error.strerror}.")
            except OSError as error:
                reason = f"it could not be moved ({error.strerror or error})"
        if reason:
            print(f"LEFT  {row['to']}: {reason}.")
            stayed += 1
            continue
        row["status"] = "undone"
        write_log(files, log, extra)
        print(f"PUT BACK  {row['to']}  ->  {INBOX}/{row['from']}")
        back += 1
    print(f"Run {run}: {back} put back, {stayed} left where they are.")
    return 0 if not stayed else 1


def cmd_correct(files: Path, args) -> int:
    inbox = files / INBOX
    current = find(args.file, files, Path.cwd())
    if current is None or current.is_symlink() or not inside(current, files) or inside(current, inbox) \
            or same_file(current.parent, files) \
            or any(part.startswith(".") for part in current.resolve().relative_to(files.resolve()).parts):
        print(f"'{args.file}' is not a sorted record inside claim-files/. For a file still in the inbox, "
              f"put it in a plan and use apply.", file=sys.stderr)
        return 1
    current = current.resolve()
    old = relative(current, files)
    log, extra = read_log(files)
    if reconcile(files, log):
        write_log(files, log, extra)
    entry = next((r for r in reversed(log) if r["status"] in ("sorted", "corrected") and r["to"]
                  and same_file(files / r["to"], current)), None)
    dated = re.match(r"[0-9]{8}(-[0-9]{8})?_", current.name)
    if WORKING_DOCUMENT.search(current.stem) or (entry is None and not dated and not args.adopt):
        print(f"'{args.file}' was not sorted by this script and is not named like a record, so it may be a "
              f"working document that other steps find by name. Nothing was moved. If it is a record that "
              f"was put there by hand, run this again with --adopt.", file=sys.stderr)
        return 1
    try:
        folder = check_folder(args.folder, files, default=current.parent)
        day = check_date(args.date.strip())
        src = check_field("source", args.source.strip())
        what = check_field("what", args.what.strip())
        stem = check_stem(f"{day}_{src}_{what}")
        basis = check_basis(args.basis)
        ext = extension(current)
        if len(f"{stem}_99{ext}".encode()) > 200:
            raise PlanError(f"the name '{stem}{ext}' would be too long")
    except PlanError as error:
        print(f"Nothing was moved: {error}", file=sys.stderr)
        return 1
    target = free_name(folder, stem, ext, set(), allow=current)
    respell = same_file(target, current) and target.name != current.name   # same name but for its capitals
    to = old if same_file(target, current) and not respell else (target.parent / target.name).relative_to(
        files.resolve()).as_posix()
    when = datetime.now().strftime("%Y-%m-%d %H:%M")
    added = entry is None
    if added:
        entry = {"run": "", "when": when, "from": "", "to": old, "sha256": sha256(current),
                 "status": "corrected", "was": ""}
        log.append(entry)
    before = dict(entry)
    entry.update({"to": to, "date": day, "source": src, "what": what, "basis": basis})
    if to != old:
        entry["was"] = " | ".join(part for part in (before.get("was", ""), old) if part)
    write_log(files, log, extra)                     # the log knows before the disk changes
    if to == old:
        print(f"{old} keeps its name. Its date, source, what and basis are updated in the log.")
        return 0
    try:
        if respell:
            os.rename(current, target)
        else:
            move_no_replace(current, target)
    except BothNames as error:                       # it did move, so the log keeps the new name
        print(f"CORRECTED  {old}  ->  {to}\nNOTE  {error.strerror}.")
        return 1
    except OSError as error:
        if added:
            log.remove(entry)
        else:
            entry.clear()
            entry.update(before)
        write_log(files, log, extra)
        print(f"Nothing was moved: {error.strerror or error}", file=sys.stderr)
        return 1
    print(f"CORRECTED  {old}  ->  {to}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Sort the files waiting in claim-files/inbox/.")
    parser.add_argument("--files", default=str(ROOT / "claim-files"), help=argparse.SUPPRESS)
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="what is waiting in the inbox")
    listing.add_argument("--json", action="store_true")
    text = commands.add_parser("text", help="the words on some pages of a PDF, or on a picture")
    text.add_argument("file")
    text.add_argument("--pages", default="1-3", help="for example 1-3, 7, last (default 1-3)")
    text.add_argument("--ocr", action="store_true", help="read every page by OCR, even one that has text")
    text.add_argument("--no-ocr", action="store_true", help="never use OCR")
    apply = commands.add_parser("apply", help="name and move every row of a plan")
    apply.add_argument("plan")
    apply.add_argument("--dry-run", action="store_true")
    undo = commands.add_parser("undo", help="put a run back in the inbox")
    undo.add_argument("--run", help="a run number (default: the last one)")
    correct = commands.add_parser("correct", help="correct the name or folder of a sorted record")
    correct.add_argument("file", help="its path inside claim-files/")
    for name in ("date", "source", "what", "basis"):
        correct.add_argument(f"--{name}", required=True)
    correct.add_argument("--folder", help="a different folder inside claim-files/ (default: stay put)")
    correct.add_argument("--adopt", action="store_true",
                         help="the file is a record that was put in its folder by hand")
    args = parser.parse_args(argv)

    files = Path(args.files).resolve()
    if not files.is_dir():
        print(f"{files} does not exist yet. Run scripts/init_workspace.py first.", file=sys.stderr)
        return 1
    inbox = files / INBOX
    if inbox.is_symlink() or getattr(os.path, "isjunction", lambda path: False)(inbox):
        print(f"claim-files/{INBOX} must be a real folder, not a link to one somewhere else.", file=sys.stderr)
        return 1
    try:
        inbox.mkdir(exist_ok=True)
    except OSError:
        print(f"claim-files/{INBOX} is not a folder. Rename whatever has that name and try again.",
              file=sys.stderr)
        return 1
    commands_by_name = {"list": cmd_list, "text": cmd_text, "apply": cmd_apply, "undo": cmd_undo,
                        "correct": cmd_correct}
    changes = args.command in ("undo", "correct") or (args.command == "apply" and not args.dry_run)
    try:
        if changes:
            with Lock(files):
                return commands_by_name[args.command](files, args)
        return commands_by_name[args.command](files, args)
    except Stop as error:
        print(error, file=sys.stderr)
        return 1
    except OSError as error:
        print(f"Stopped: {error.strerror or error}"
              f"{' (' + str(error.filename) + ')' if error.filename else ''}.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
