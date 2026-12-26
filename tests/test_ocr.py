"""Tests for reading scans on this computer. Nothing here may need the network."""

import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
posix_only = pytest.mark.skipif(os.name == "nt", reason="the stand-in programs are shell scripts")


def run(script, *args, path=None):
    env = dict(os.environ)
    if path is not None:
        env["PATH"] = str(path)
    return subprocess.run([sys.executable, str(SCRIPTS / script), *args], capture_output=True, text=True,
                          encoding="utf-8", env=env)


@pytest.fixture
def files(tmp_path):
    root = tmp_path / "claim-files"
    (root / "inbox").mkdir(parents=True)
    return root


def blank_pdf(path):
    pypdf = pytest.importorskip("pypdf")
    writer = pypdf.PdfWriter()
    writer.add_blank_page(612, 792)
    with open(path, "wb") as handle:
        writer.write(handle)


def stand_in(folder, name, body):
    folder.mkdir(exist_ok=True)
    program = folder / name
    program.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
    program.chmod(program.stat().st_mode | stat.S_IEXEC)
    return folder


@pytest.fixture
def fake_programs(tmp_path):
    """A tesseract and a pdftoppm that need nothing installed and always answer the same."""
    folder = tmp_path / "bin"
    stand_in(folder, "tesseract", 'echo "Date of service: 03/15/2024"')
    stand_in(folder, "pdftoppm", 'for last; do :; done; : > "$last.png"')
    return folder


@posix_only
def test_a_photo_is_read_on_this_computer_and_says_so(files, fake_programs):
    (files / "inbox/IMG_0001.jpg").write_bytes(b"not really a picture")
    result = run("sort_records.py", "--files", str(files), "text", "IMG_0001.jpg", path=fake_programs)
    assert result.returncode == 0, result.stderr
    assert "read by OCR on this computer" in result.stdout and "Date of service: 03/15/2024" in result.stdout


@posix_only
def test_a_scanned_pdf_page_is_read_by_ocr_and_marked(files, fake_programs):
    blank_pdf(files / "inbox/scan.pdf")
    result = run("sort_records.py", "--files", str(files), "text", "scan.pdf", path=fake_programs)
    assert result.returncode == 0, result.stderr
    assert "page 1 of 1 (read by OCR" in result.stdout and "03/15/2024" in result.stdout
    plain = run("sort_records.py", "--files", str(files), "text", "scan.pdf", "--no-ocr", path=fake_programs)
    assert "It is a scan: look at the page itself" in plain.stdout and "OCR" not in plain.stdout


@posix_only
def test_without_ocr_installed_the_command_says_what_to_do(files, tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    blank_pdf(files / "inbox/scan.pdf")
    (files / "inbox/IMG_0001.jpg").write_bytes(b"x")
    scan = run("sort_records.py", "--files", str(files), "text", "scan.pdf", path=empty)
    assert scan.returncode == 0 and "look at the page itself" in scan.stdout
    assert "python scripts/ocr.py check" in scan.stdout
    photo = run("sort_records.py", "--files", str(files), "text", "IMG_0001.jpg", path=empty)
    assert photo.returncode == 1 and "ocr.py check" in photo.stderr
    check = run("ocr.py", "check", path=empty)
    assert check.returncode == 1 and "Tesseract" in check.stdout and "Install it with" in check.stdout


@posix_only
def test_a_failed_reading_is_reported_and_never_invented(files, tmp_path):
    folder = stand_in(tmp_path / "bin", "tesseract", 'echo "Error opening data file" >&2; exit 1')
    (files / "inbox/IMG_0001.jpg").write_bytes(b"x")
    result = run("sort_records.py", "--files", str(files), "text", "IMG_0001.jpg", path=folder)
    assert result.returncode == 1 and "could not read it" in result.stderr and result.stdout == ""


@posix_only
def test_ocr_leaves_nothing_behind_and_changes_nothing(files, fake_programs, tmp_path):
    blank_pdf(files / "inbox/scan.pdf")
    before = (files / "inbox/scan.pdf").read_bytes()
    env_tmp = tmp_path / "tmp"
    env_tmp.mkdir()
    env = dict(os.environ, PATH=str(fake_programs), TMPDIR=str(env_tmp))
    subprocess.run([sys.executable, str(SCRIPTS / "sort_records.py"), "--files", str(files), "text", "scan.pdf"],
                   capture_output=True, env=env, check=True)
    assert list(env_tmp.iterdir()) == []                      # the page picture is deleted
    assert (files / "inbox/scan.pdf").read_bytes() == before
    assert sorted(p.name for p in (files / "inbox").iterdir()) == ["scan.pdf"]


def test_a_kind_of_picture_tesseract_cannot_read_is_refused_plainly(files, tmp_path):
    sys.path.insert(0, str(SCRIPTS))
    try:
        import ocr
    finally:
        sys.path.pop(0)
    with pytest.raises(ocr.OcrError) as error:
        ocr.image_text(tmp_path / "IMG_0002.heic")
    assert "not a picture Tesseract can read" in str(error.value)


@pytest.mark.skipif(not shutil.which("tesseract"), reason="Tesseract is not installed here")
def test_the_real_program_reads_a_typed_page(files):
    image = pytest.importorskip("PIL.Image")
    draw = pytest.importorskip("PIL.ImageDraw")
    font = pytest.importorskip("PIL.ImageFont")
    try:
        face = font.truetype("DejaVuSans.ttf", 48)
    except OSError:
        pytest.skip("no typeface to draw the page with")
    page = image.new("L", (1400, 400), 255)
    draw.Draw(page).text((60, 150), "Date of service: 03/15/2024", fill=0, font=face)
    page.save(files / "inbox/typed.png")
    result = run("sort_records.py", "--files", str(files), "text", "typed.png")
    assert result.returncode == 0, result.stderr
    assert "03/15/2024" in result.stdout


# ---- doc_read.py: one command for every kind of file

def read(*args, path=None):
    return run("doc_read.py", *args, path=path)


def typed_pdf(path, pages):
    """A PDF with a text layer, one list of lines per page."""
    pypdf = pytest.importorskip("pypdf")
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = pypdf.PdfWriter()
    for lines in pages:
        page = writer.add_blank_page(612, 792)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
        stream = DecodedStreamObject()
        body = " ".join(f"1 0 0 1 72 {720 - 20 * i} Tm ({line}) Tj" for i, line in enumerate(lines))
        stream.set_data(f"BT /F1 12 Tf {body} ET".encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as handle:
        writer.write(handle)


def test_a_pdf_is_read_a_few_pages_at_a_time_and_says_what_is_left(tmp_path):
    typed_pdf(tmp_path / "export.pdf", [[f"Visit note {n}", f"Visit date: 0{n}/04/2019"] for n in range(1, 6)])
    first = read(str(tmp_path / "export.pdf"))
    assert "=== page 3 of 5 ===" in first.stdout and "page 4 of 5" not in first.stdout
    assert "2 more page(s) after page 3: add --pages 4-5" in first.stdout
    last = read(str(tmp_path / "export.pdf"), "--pages", "last")
    assert "Visit date: 05/04/2019" in last.stdout and "more page" not in last.stdout


def test_find_searches_every_page_and_prints_only_the_matches(tmp_path):
    typed_pdf(tmp_path / "export.pdf", [[f"Visit note {n}", f"Visit date: 0{n}/04/2019"] for n in range(1, 6)])
    result = read(str(tmp_path / "export.pdf"), "--find", "05/04/2019", "--context", "1")
    assert "Visit date: 05/04/2019" in result.stdout and "Visit date: 01/04/2019" not in result.stdout
    assert "is on 1 line(s)" in result.stdout
    nothing = read(str(tmp_path / "export.pdf"), "--find", "shoulder")
    assert nothing.returncode == 0 and "was not found" in nothing.stdout


def test_find_and_lines_work_on_a_transcript(tmp_path):
    transcript = tmp_path / "talk.txt"
    transcript.write_text("\n".join(f"line {n}: {'my knee hurts' if n == 50 else 'talk'}" for n in range(1, 101)),
                          encoding="utf-8")
    found = read(str(transcript), "--find", "KNEE", "--context", "2")
    assert "50: line 50: my knee hurts" in found.stdout and "48: line 48" in found.stdout
    assert "47: line 47" not in found.stdout
    part = read(str(transcript), "--lines", "10-12")
    assert part.stdout.splitlines()[0] == "10: line 10: talk" and "[lines 10-12 of 100]" in part.stdout
    assert "Cannot read the line range" in read(str(transcript), "--lines", "12-10").stdout


@posix_only
def test_doc_read_reads_a_scan_and_a_photo_by_ocr_and_says_so(tmp_path, fake_programs):
    blank_pdf(tmp_path / "scan.pdf")
    (tmp_path / "photo.jpg").write_bytes(b"x")
    scan = read(str(tmp_path / "scan.pdf"), path=fake_programs)
    assert "page 1 of 1 (read by OCR" in scan.stdout and "03/15/2024" in scan.stdout
    photo = read(str(tmp_path / "photo.jpg"), path=fake_programs)
    assert "photo.jpg (read by OCR" in photo.stdout
    plain = read(str(tmp_path / "scan.pdf"), "--no-ocr", path=fake_programs)
    assert "It is a scan" in plain.stdout


@posix_only
def test_doc_read_without_ocr_says_what_to_install(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    (tmp_path / "photo.jpg").write_bytes(b"x")
    result = read(str(tmp_path / "photo.jpg"), path=empty)
    assert result.returncode == 1 and "ocr.py check" in result.stderr


def test_a_file_that_cannot_be_read_is_never_reported_as_searched(tmp_path):
    (tmp_path / "broken.pdf").write_bytes(b"not a pdf at all")
    result = read(str(tmp_path / "broken.pdf"), "--find", "knee")
    assert result.returncode == 1 and "was not found" not in result.stdout
    (tmp_path / "empty.docx").write_bytes(b"")
    empty = read(str(tmp_path / "empty.docx"))
    assert empty.returncode == 1 and "Traceback" not in empty.stderr and "could not be read" in empty.stderr


def test_find_says_which_pages_it_could_not_search(tmp_path):
    blank_pdf(tmp_path / "scan.pdf")
    result = read(str(tmp_path / "scan.pdf"), "--find", "knee", "--no-ocr")
    assert "NOT SEARCHED: 1 page(s)" in result.stdout and "pages 1" in result.stdout


def test_lines_and_find_count_the_same_lines_of_a_pdf(tmp_path):
    typed_pdf(tmp_path / "export.pdf", [[f"Visit note {n}", f"Visit date: 0{n}/04/2019"] for n in range(1, 6)])
    found = read(str(tmp_path / "export.pdf"), "--find", "05/04/2019", "--context", "0").stdout
    number = int(found.split(":")[0])
    assert number > 9                                  # past the first three pages
    part = read(str(tmp_path / "export.pdf"), "--lines", f"{number}-{number}").stdout
    assert part.splitlines()[0] == found.splitlines()[0]
    assert "There is no line 900" in read(str(tmp_path / "export.pdf"), "--lines", "900-950").stdout


def test_an_older_windows_text_file_is_shown_not_refused(tmp_path):
    (tmp_path / "note.txt").write_bytes("Caf\xe9 visit 03/15/2024".encode("latin-1"))
    result = read(str(tmp_path / "note.txt"))
    assert result.returncode == 0 and "03/15/2024" in result.stdout


@posix_only
def test_a_long_scan_is_read_a_set_number_of_pages_at_a_time(tmp_path, fake_programs):
    pypdf = pytest.importorskip("pypdf")
    writer = pypdf.PdfWriter()
    for _ in range(23):
        writer.add_blank_page(612, 792)
    with open(tmp_path / "long.pdf", "wb") as handle:
        writer.write(handle)
    result = read(str(tmp_path / "long.pdf"), "--pages", "all", path=fake_programs)
    assert result.stdout.count("read by OCR") == 20
    assert "already read 20 scanned pages. Read this one with --pages 21" in result.stdout


@posix_only
def test_text_keeps_the_pages_own_words_when_forced_ocr_fails(files, tmp_path):
    typed_pdf(files / "inbox/typed.pdf", [["Riverside Clinic visit note", "Date of service: 03/15/2024"]])
    bin_dir = tmp_path / "bin"
    stand_in(bin_dir, "tesseract", "echo broken >&2; exit 1")
    stand_in(bin_dir, "pdftoppm", 'for last; do :; done; : > "$last.png"')
    result = run("sort_records.py", "--files", str(files), "text", "typed.pdf", "--ocr", path=bin_dir)
    assert "Date of service: 03/15/2024" in result.stdout and "OCR failed" in result.stdout
    both = run("sort_records.py", "--files", str(files), "text", "typed.pdf", "--ocr", "--no-ocr", path=bin_dir)
    assert both.returncode == 1 and "not both" in both.stderr
