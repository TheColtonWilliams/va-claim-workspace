"""Tests for the inbox sorter. It must never lose, replace or misplace a record."""

import csv
import json
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "sort_records.py"


def run(files, *args):
    return subprocess.run([sys.executable, str(SCRIPT), "--files", str(files), *args],
                          capture_output=True, text=True, encoding="utf-8")


@pytest.fixture
def files(tmp_path):
    root = tmp_path / "claim-files"
    for folder in ("inbox", "medical_records/civilian", "medical_records/military", "military_records"):
        (root / folder).mkdir(parents=True)
    return root


def plan(tmp_path, rows):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(rows), encoding="utf-8")
    return str(path)


def row(name, **changes):
    base = {"from": name, "folder": "medical_records/civilian", "date": "20240315",
            "source": "riverside-clinic", "what": "visit-notes", "basis": "page 1: date of service"}
    return {**base, **changes}


def log_rows(files):
    with open(files / "sort_log.csv", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def make_pdf(path, lines=None):
    """A one-page PDF with a text layer, or a blank page when lines is None."""
    pypdf = pytest.importorskip("pypdf")
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = pypdf.PdfWriter()
    page = writer.add_blank_page(612, 792)
    if lines:
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page[NameObject("/Resources")] = DictionaryObject(
            {NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})})
        stream = DecodedStreamObject()
        body = " ".join(f"1 0 0 1 72 {720 - 20 * i} Tm ({line}) Tj" for i, line in enumerate(lines))
        stream.set_data(f"BT /F1 12 Tf {body} ET".encode())
        page[NameObject("/Contents")] = writer._add_object(stream)
    with open(path, "wb") as handle:
        writer.write(handle)


def test_apply_moves_under_a_dated_name_and_logs_it(files, tmp_path):
    (files / "inbox/scan0001.PDF").write_bytes(b"record one")
    result = run(files, "apply", plan(tmp_path, [row("scan0001.PDF")]))
    assert result.returncode == 0, result.stderr
    target = files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    assert target.read_bytes() == b"record one"
    assert not (files / "inbox/scan0001.PDF").exists()
    (entry,) = log_rows(files)
    assert entry["from"] == "scan0001.PDF"
    assert entry["to"] == "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    assert entry["basis"] == "page 1: date of service"
    assert entry["status"] == "sorted"


def test_apply_never_replaces_a_file_that_is_already_there(files, tmp_path):
    existing = files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    existing.write_bytes(b"older record")
    (files / "inbox/new.pdf").write_bytes(b"different record")
    assert run(files, "apply", plan(tmp_path, [row("new.pdf")])).returncode == 0
    assert existing.read_bytes() == b"older record"
    assert existing.with_name("20240315_riverside-clinic_visit-notes_2.pdf").read_bytes() == b"different record"


def test_two_files_with_one_name_in_the_same_plan_both_survive(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"first")
    (files / "inbox/b.pdf").write_bytes(b"second")
    assert run(files, "apply", plan(tmp_path, [row("a.pdf"), row("b.pdf")])).returncode == 0
    folder = files / "medical_records/civilian"
    assert sorted(p.read_bytes() for p in folder.iterdir()) == [b"first", b"second"]


def test_a_copy_of_a_sorted_record_stays_in_the_inbox(files, tmp_path):
    (files / "military_records/20100601_army_dd214.pdf").write_bytes(b"same bytes")
    (files / "inbox/download (1).pdf").write_bytes(b"same bytes")
    result = run(files, "apply", plan(tmp_path, [row("download (1).pdf")]))
    assert result.returncode == 0
    assert "already here as military_records/20100601_army_dd214.pdf" in result.stdout
    assert (files / "inbox/download (1).pdf").exists()
    assert list((files / "medical_records/civilian").iterdir()) == []


@pytest.mark.parametrize("changes, message", [
    ({"from": "../military_records/keep.pdf"}, "not a file in the inbox"),
    ({"from": "missing.pdf"}, "not a file in the inbox"),
    ({"folder": "../outside"}, "inside claim-files"),
    ({"folder": "inbox/later"}, "not the inbox"),
    ({"folder": "medical_records/dental"}, "does not exist"),
    ({"date": "20240230"}, "not a real calendar date"),
    ({"date": "2024-03-15"}, "must be YYYYMMDD"),
    ({"date": "20240315-20230101"}, "ends before it starts"),
    ({"date": (date.today() + timedelta(days=2)).strftime("%Y%m%d")}, "in the future"),
    ({"source": "Riverside Clinic"}, "lowercase letters"),
    ({"what": "visit/notes"}, "lowercase letters"),
    ({"what": "claim-123456789"}, "ID number"),
    ({"basis": "  "}, "missing basis"),
])
def test_a_bad_row_moves_nothing(files, tmp_path, changes, message):
    (files / "military_records/keep.pdf").write_bytes(b"keep")
    (files / "inbox/good.pdf").write_bytes(b"good")
    (files / "inbox/bad.pdf").write_bytes(b"bad")
    result = run(files, "apply", plan(tmp_path, [row("good.pdf"), row("bad.pdf", **changes)]))
    assert result.returncode == 1
    assert message in result.stderr
    assert "Nothing was moved" in result.stderr
    assert (files / "inbox/good.pdf").exists() and (files / "inbox/bad.pdf").exists()
    assert (files / "military_records/keep.pdf").read_bytes() == b"keep"
    assert not (files / "sort_log.csv").exists()


def test_the_same_file_twice_in_a_plan_is_refused(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf"), row("a.pdf", what="other")]))
    assert result.returncode == 1 and "in the plan twice" in result.stderr
    assert (files / "inbox/a.pdf").exists()


def test_a_date_range_is_allowed_for_a_file_that_covers_years(files, tmp_path):
    (files / "inbox/everything.pdf").write_bytes(b"many visits")
    assert run(files, "apply", plan(tmp_path, [row("everything.pdf", date="20190104-20231120",
                                                    what="records-2019-to-2023")])).returncode == 0
    assert (files / "medical_records/civilian/20190104-20231120_riverside-clinic_records-2019-to-2023.pdf").exists()


def test_dry_run_moves_nothing(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf")]), "--dry-run")
    assert result.returncode == 0 and "WOULD MOVE" in result.stdout
    assert (files / "inbox/a.pdf").exists() and not (files / "sort_log.csv").exists()


def test_undo_puts_the_last_run_back_under_its_old_name(files, tmp_path):
    (files / "inbox/portal").mkdir()
    (files / "inbox/portal/Document (3).pdf").write_bytes(b"visit")
    assert run(files, "apply", plan(tmp_path, [row("portal/Document (3).pdf")])).returncode == 0
    assert not (files / "inbox/portal").exists()
    result = run(files, "undo")
    assert result.returncode == 0, result.stdout
    assert (files / "inbox/portal/Document (3).pdf").read_bytes() == b"visit"
    assert list((files / "medical_records/civilian").iterdir()) == []
    assert log_rows(files)[0]["status"] == "undone"
    assert "nothing to undo" in run(files, "undo").stdout


def test_undo_leaves_a_file_that_changed_after_it_was_sorted(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    target = files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    target.write_bytes(b"edited since")
    result = run(files, "undo")
    assert result.returncode == 1 and "has changed since it was sorted" in result.stdout
    assert target.read_bytes() == b"edited since"
    assert log_rows(files)[0]["status"] == "sorted"


def test_undo_only_touches_the_last_run(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    (files / "inbox/b.pdf").write_bytes(b"b")
    run(files, "apply", plan(tmp_path, [row("b.pdf", what="lab-results")]))
    assert run(files, "undo").returncode == 0
    assert (files / "inbox/b.pdf").exists() and not (files / "inbox/a.pdf").exists()
    assert [r["status"] for r in log_rows(files)] == ["sorted", "undone"]


def test_list_says_what_kind_of_file_each_one_is(files):
    make_pdf(files / "inbox/typed.pdf", ["Riverside Clinic", "Date of service: 03/15/2024"])
    make_pdf(files / "inbox/scanned.pdf")
    (files / "inbox/photo.JPG").write_bytes(b"jpeg")
    (files / "inbox/.DS_Store").write_bytes(b"system")
    (files / "military_records/20100601_army_dd214.pdf").write_bytes(b"dd214")
    (files / "inbox/copy.pdf").write_bytes(b"dd214")
    out = run(files, "list").stdout
    assert "4 files waiting" in out and ".DS_Store" not in out
    assert "typed.pdf  [pdf, under 1 KB, 1 page, has text]" in out
    assert "scan: no text, look at the pages" in out
    assert "photo.JPG  [image" in out
    assert "ALREADY HERE as military_records/20100601_army_dd214.pdf" in out


def test_text_prints_the_words_and_says_when_a_page_is_a_scan(files):
    make_pdf(files / "inbox/typed.pdf", ["Riverside Clinic", "Date of service: 03/15/2024"])
    make_pdf(files / "inbox/scanned.pdf")
    typed = run(files, "text", "typed.pdf")
    assert "=== page 1 of 1 ===" in typed.stdout and "Date of service: 03/15/2024" in typed.stdout
    assert "It is a scan" in run(files, "text", "scanned.pdf", "--pages", "last").stdout
    assert run(files, "text", "typed.pdf", "--pages", "one").returncode == 1


def test_a_damaged_pdf_does_not_stop_the_list(files):
    (files / "inbox/broken.pdf").write_bytes(b"not a pdf at all")
    (files / "inbox/note.txt").write_text("hello", encoding="utf-8")
    result = run(files, "list")
    assert result.returncode == 0
    assert "broken.pdf  [pdf, under 1 KB, cannot open" in result.stdout and "note.txt  [document" in result.stdout


def test_an_empty_inbox_is_not_an_error(files):
    assert "Nothing is waiting" in run(files, "list").stdout


def test_correct_corrects_a_date_and_the_log_follows_it(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    result = run(files, "correct", "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf",
                 "--date", "20230315", "--source", "riverside-clinic", "--what", "visit-notes",
                 "--basis", "veteran: the visit was in 2023")
    assert result.returncode == 0, result.stderr
    assert (files / "medical_records/civilian/20230315_riverside-clinic_visit-notes.pdf").read_bytes() == b"a"
    (entry,) = log_rows(files)
    assert entry["to"].endswith("20230315_riverside-clinic_visit-notes.pdf") and entry["date"] == "20230315"
    assert run(files, "undo").returncode == 0
    assert (files / "inbox/a.pdf").read_bytes() == b"a"


def test_correct_never_replaces_and_can_change_folder(files):
    (files / "medical_records/military/20240315_va_visit-notes.pdf").write_bytes(b"there first")
    mine = files / "medical_records/civilian/old name.pdf"
    mine.write_bytes(b"mine")
    args = ["correct", "medical_records/civilian/old name.pdf", "--folder", "medical_records/military",
            "--date", "20240315", "--source", "va", "--what", "visit-notes", "--basis", "page 1"]
    refused = run(files, *args)
    assert refused.returncode == 1 and "--adopt" in refused.stderr and mine.exists()
    result = run(files, *args, "--adopt")
    assert result.returncode == 0, result.stderr
    assert (files / "medical_records/military/20240315_va_visit-notes.pdf").read_bytes() == b"there first"
    assert (files / "medical_records/military/20240315_va_visit-notes_2.pdf").read_bytes() == b"mine"
    assert log_rows(files)[0]["status"] == "corrected"
    assert "nothing to undo" in run(files, "undo").stdout


def test_correct_refuses_a_bad_date_or_a_file_in_the_inbox(files):
    record = files / "medical_records/civilian/20240315_clinic_notes.pdf"
    record.write_bytes(b"x")
    (files / "inbox/waiting.pdf").write_bytes(b"y")
    common = ["--source", "clinic", "--what", "notes", "--basis", "page 1"]
    bad = run(files, "correct", "medical_records/civilian/20240315_clinic_notes.pdf", "--date", "20241301", *common)
    assert bad.returncode == 1 and record.exists()
    assert run(files, "correct", "inbox/waiting.pdf", "--date", "20240101", *common).returncode == 1
    assert (files / "inbox/waiting.pdf").exists()


# ---- the promises under failure: nothing lost, nothing replaced, the log matches the disk

def assert_log_matches_disk(files):
    """Every row marked sorted points at a file that exists with the logged contents."""
    import hashlib
    for entry in log_rows(files):
        if entry["status"] == "sorted":
            path = files / entry["to"]
            assert path.is_file(), entry["to"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
            assert not (files / "inbox" / entry["from"]).exists(), entry["from"]
    for folder in ("medical_records/civilian", "medical_records/military", "military_records"):
        assert not [p.name for p in (files / folder).iterdir() if p.name.startswith(".")]


def test_month_and_year_only_is_a_range_not_an_invented_day(files, tmp_path):
    (files / "inbox/cert.pdf").write_bytes(b"award")
    assert run(files, "apply", plan(tmp_path, [row("cert.pdf", date="20160501-20160531", source="army",
                                               what="certificate", folder="military_records")])).returncode == 0
    assert (files / "military_records/20160501-20160531_army_certificate.pdf").exists()
    this_month = date.today().replace(day=1).strftime("%Y%m%d") + "-" + date.today().strftime("%Y") + "1231"
    (files / "inbox/now.pdf").write_bytes(b"now")
    assert run(files, "apply", plan(tmp_path, [row("now.pdf", date=this_month)])).returncode == 0


@pytest.mark.parametrize("changes, message", [
    ({"date": 20240315}, "missing date"),
    ({"basis": None}, "missing basis"),
    ({"what": ["notes"]}, "missing what"),
    ({"date": "\u0662\u0660\u0662\u0664\u0660\u0663\u0661\u0665"}, "must be YYYYMMDD"),
    ({"basis": "page 1, 123-45-6789"}, "ID number"),
    ({"source": "va-123-45", "what": "6789"}, "ID number"),
    ({"source": "a" * 60, "what": "b" * 60, "date": "19990101-20240101"}, None),
])
def test_values_that_are_not_plain_text_or_hold_an_id_are_refused(files, tmp_path, changes, message):
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf", **changes)]))
    if message is None:
        assert result.returncode == 0, result.stderr
        return
    assert result.returncode == 1 and message in result.stderr
    assert (files / "inbox/a.pdf").exists()


def test_a_what_with_years_in_it_is_not_mistaken_for_an_id(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    assert run(files, "apply", plan(tmp_path, [row("a.pdf", what="records-2019-10-2023")])).returncode == 0


def test_an_empty_download_is_never_sorted_or_called_a_copy(files, tmp_path):
    (files / "medical_records/civilian/.gitkeep").write_bytes(b"")
    (files / "inbox/failed.pdf").write_bytes(b"")
    listing = run(files, "list").stdout
    assert "EMPTY FILE" in listing and "ALREADY HERE" not in listing
    result = run(files, "apply", plan(tmp_path, [row("failed.pdf")]))
    assert result.returncode == 1 and "empty" in result.stderr


def test_the_same_file_spelled_two_ways_is_refused(files, tmp_path):
    (files / "inbox/sub").mkdir()
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf"), row("sub/../a.pdf", what="other")]))
    assert result.returncode == 1 and "in the plan twice" in result.stderr
    assert (files / "inbox/a.pdf").exists()


def test_a_log_edited_in_a_spreadsheet_keeps_its_rows_and_its_extra_column(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    log = files / "sort_log.csv"
    lines = log.read_text(encoding="utf-8-sig").splitlines()
    log.write_text("\ufeff" + lines[0] + ",checked\n" + lines[1] + ",yes,a note with no heading\n",
                   encoding="utf-8")
    (files / "inbox/b.pdf").write_bytes(b"b")
    assert run(files, "apply", plan(tmp_path, [row("b.pdf", what="lab-results")])).returncode == 0
    entries = log_rows(files)
    assert [e["from"] for e in entries] == ["a.pdf", "b.pdf"] and entries[0]["checked"] == "yes"
    assert entries[0]["note_1"] == "a note with no heading"
    assert_log_matches_disk(files)


def test_a_log_that_lost_its_columns_stops_everything_before_a_move(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    log = files / "sort_log.csv"
    damaged = log.read_text(encoding="utf-8").replace(",", ";")
    log.write_text(damaged, encoding="utf-8")
    (files / "inbox/b.pdf").write_bytes(b"b")
    result = run(files, "apply", plan(tmp_path, [row("b.pdf", what="lab-results")]))
    assert result.returncode == 1 and "lost its columns" in result.stderr
    assert (files / "inbox/b.pdf").exists() and log.read_text(encoding="utf-8") == damaged
    assert run(files, "undo").returncode == 1


HOLD_LOCK = """
import sys, time
sys.path.insert(0, sys.argv[1])
import sort_records
from pathlib import Path
with sort_records.Lock(Path(sys.argv[2])):
    print("held", flush=True)
    time.sleep(60)
"""


def test_a_second_sort_waits_its_turn_and_a_killed_one_blocks_nothing(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    holder = subprocess.Popen([sys.executable, "-c", HOLD_LOCK, str(SCRIPT.parent), str(files)],
                              stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline().strip() == "held"
        result = run(files, "apply", plan(tmp_path, [row("a.pdf")]))
        assert result.returncode == 1 and "Another sort is running" in result.stderr
        assert (files / "inbox/a.pdf").exists()
        assert run(files, "list").returncode == 0          # looking is never blocked
    finally:
        holder.kill()
        holder.wait()
    assert run(files, "apply", plan(tmp_path, [row("a.pdf")])).returncode == 0   # nothing left to clear


def test_a_name_that_is_only_a_broken_link_is_never_written_through(files, tmp_path):
    outside = tmp_path / "leak.pdf"
    (files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf").symlink_to(outside)
    (files / "inbox/a.pdf").write_bytes(b"private")
    assert run(files, "apply", plan(tmp_path, [row("a.pdf")])).returncode == 0
    assert not outside.exists()
    assert (files / "medical_records/civilian/20240315_riverside-clinic_visit-notes_2.pdf").read_bytes() == b"private"


def test_a_linked_inbox_is_refused(files, tmp_path):
    elsewhere = tmp_path / "Downloads"
    elsewhere.mkdir()
    (elsewhere / "keep").mkdir()
    (files / "inbox").rmdir()
    (files / "inbox").symlink_to(elsewhere, target_is_directory=True)
    assert run(files, "list").returncode == 1
    assert (elsewhere / "keep").is_dir()


def test_only_folders_this_run_emptied_are_removed(files, tmp_path):
    (files / "inbox/to scan later").mkdir()
    (files / "inbox/portal").mkdir()
    (files / "inbox/portal/a.pdf").write_bytes(b"a")
    assert run(files, "apply", plan(tmp_path, [row("portal/a.pdf")])).returncode == 0
    assert not (files / "inbox/portal").exists() and (files / "inbox/to scan later").is_dir()


def test_a_file_with_no_real_extension_keeps_none(files, tmp_path):
    (files / "inbox/Letter from Dr. Jones").write_bytes(b"letter")
    (files / "inbox/scan.PDF ").write_bytes(b"scan")
    assert run(files, "apply", plan(tmp_path, [row("Letter from Dr. Jones", what="letter"),
                                               row("scan.PDF ", what="scan")])).returncode == 0
    folder = files / "medical_records/civilian"
    assert (folder / "20240315_riverside-clinic_letter").exists()
    assert (folder / "20240315_riverside-clinic_scan.pdf").exists()


def test_undo_goes_on_after_one_file_cannot_go_back_and_the_log_stays_true(files, tmp_path):
    (files / "inbox/sub").mkdir()
    (files / "inbox/a.pdf").write_bytes(b"a")
    (files / "inbox/sub/b.pdf").write_bytes(b"b")
    run(files, "apply", plan(tmp_path, [row("sub/b.pdf", what="lab-results"), row("a.pdf")]))
    (files / "inbox/sub").write_bytes(b"a file where the folder was")
    result = run(files, "undo")
    assert result.returncode == 1
    assert (files / "inbox/a.pdf").read_bytes() == b"a"
    assert sorted(e["status"] for e in log_rows(files)) == ["sorted", "undone"]
    assert_log_matches_disk(files)


def test_undo_takes_a_run_number_and_refuses_one_that_does_not_exist(files, tmp_path):
    for name in ("a", "b"):
        (files / f"inbox/{name}.pdf").write_bytes(name.encode())
        run(files, "apply", plan(tmp_path, [row(f"{name}.pdf", what=f"notes-{name}")]))
    bad = run(files, "undo", "--run", "7")
    assert bad.returncode == 1 and "Runs that can be put back: 1, 2" in bad.stderr
    assert run(files, "undo", "--run", "1").returncode == 0
    assert (files / "inbox/a.pdf").exists() and not (files / "inbox/b.pdf").exists()


def test_correct_refuses_the_log_and_working_files(files):
    (files / "sort_log.csv").write_text("run,when,from,to,sha256,date,source,what,basis,status,was\n", encoding="utf-8")
    common = ["--date", "20240101", "--source", "me", "--what", "log", "--basis", "x",
              "--folder", "military_records"]
    assert run(files, "correct", "sort_log.csv", *common).returncode == 1
    assert (files / "sort_log.csv").exists() and list((files / "military_records").iterdir()) == []


def test_correct_accepts_a_path_from_the_project_folder_and_keeps_the_old_name_on_record(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    run(files, "apply", plan(tmp_path, [row("a.pdf")]))
    absolute = files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    result = run(files, "correct", str(absolute), "--date", "20240314", "--source", "riverside-clinic",
                 "--what", "visit-notes", "--basis", "veteran: calendar says the 14th; page 1 says 03/15/2024")
    assert result.returncode == 0, result.stderr
    (entry,) = log_rows(files)
    assert entry["was"] == "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf"
    same = run(files, "correct", entry["to"], "--date", "20240314", "--source", "riverside-clinic",
               "--what", "visit-notes", "--basis", "veteran confirmed")
    assert same.returncode == 0 and "keeps its name" in same.stdout
    assert log_rows(files)[0]["basis"] == "veteran confirmed"
    assert_log_matches_disk(files)


def test_text_takes_the_name_as_list_prints_it_and_rejects_backward_ranges(files):
    (files / "inbox/portal").mkdir()
    make_pdf(files / "inbox/portal/typed.pdf", ["Date of service: 03/15/2024"])
    assert "Date of service" in run(files, "text", "portal/typed.pdf").stdout
    assert "Date of service" in run(files, "text", "inbox/portal/typed.pdf", "--pages", "1-9999999").stdout
    assert run(files, "text", "portal/typed.pdf", "--pages", "3-1").returncode == 1
    assert run(files, "text", "portal/typed.pdf", "--pages", "0").returncode == 1


def test_mac_zip_leftovers_are_not_listed_as_records(files):
    (files / "inbox/__MACOSX").mkdir()
    (files / "inbox/__MACOSX/._visit.pdf").write_bytes(b"resource fork")
    (files / "inbox/._visit.pdf").write_bytes(b"resource fork")
    (files / "inbox/visit.pdf").write_bytes(b"not a pdf")
    assert "1 file waiting" in run(files, "list").stdout


# ---- stopped runs, drives without hard links, and files that cannot be removed

@pytest.fixture
def sorter(monkeypatch):
    """The script as a module, so one step inside it can be made to fail."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("sort_records_under_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def call(sorter, files, *args):
    return sorter.main(["--files", str(files), *args])


def no_hard_links(monkeypatch, sorter):
    import errno

    def refuse(source, target):
        raise OSError(errno.EXDEV, "no hard links on this drive")
    monkeypatch.setattr(sorter.os, "link", refuse)


def test_a_drive_without_hard_links_sorts_undoes_and_corrects(files, tmp_path, sorter, monkeypatch):
    no_hard_links(monkeypatch, sorter)
    (files / "inbox/a.pdf").write_bytes(b"private")
    (files / "medical_records/civilian/20240315_riverside-clinic_visit-notes.pdf").write_bytes(b"first")
    assert call(sorter, files, "apply", plan(tmp_path, [row("a.pdf")])) == 0
    folder = files / "medical_records/civilian"
    assert (folder / "20240315_riverside-clinic_visit-notes.pdf").read_bytes() == b"first"
    assert (folder / "20240315_riverside-clinic_visit-notes_2.pdf").read_bytes() == b"private"
    assert not (files / "inbox/a.pdf").exists()
    assert call(sorter, files, "correct", "medical_records/civilian/20240315_riverside-clinic_visit-notes_2.pdf",
                "--date", "20240316", "--source", "riverside-clinic", "--what", "visit-notes",
                "--basis", "page 1") == 0
    assert_log_matches_disk(files)
    assert call(sorter, files, "undo") == 0
    assert (files / "inbox/a.pdf").read_bytes() == b"private"
    assert sorted(p.name for p in folder.iterdir()) == ["20240315_riverside-clinic_visit-notes.pdf"]


def test_a_copy_that_fails_part_way_leaves_nothing_under_the_record_name(files, tmp_path, sorter, monkeypatch):
    no_hard_links(monkeypatch, sorter)

    def half(reader, writer):
        writer.write(reader.read(3))
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(sorter.shutil, "copyfileobj", half)
    (files / "inbox/a.pdf").write_bytes(b"a whole record")
    assert call(sorter, files, "apply", plan(tmp_path, [row("a.pdf")])) == 1
    assert (files / "inbox/a.pdf").read_bytes() == b"a whole record"
    assert list((files / "medical_records/civilian").iterdir()) == [] and log_rows(files) == []


def test_an_old_name_that_cannot_be_removed_is_put_back_to_one_copy(files, tmp_path, sorter, monkeypatch):
    (files / "inbox/a.pdf").write_bytes(b"a")
    real = sorter.os.unlink

    def stuck(path, *args, **kwargs):
        if Path(path).name == "a.pdf":
            raise PermissionError(13, "Permission denied")
        return real(path, *args, **kwargs)
    monkeypatch.setattr(sorter.os, "unlink", stuck)
    assert call(sorter, files, "apply", plan(tmp_path, [row("a.pdf")])) == 1
    assert (files / "inbox/a.pdf").exists() and log_rows(files) == []
    assert list((files / "medical_records/civilian").iterdir()) == []


def test_a_file_left_under_both_names_keeps_its_log_row(files, tmp_path, sorter, monkeypatch):
    (files / "inbox/a.pdf").write_bytes(b"a")

    def stuck(path, *args, **kwargs):
        raise PermissionError(13, "Permission denied")
    monkeypatch.setattr(sorter.os, "unlink", stuck)
    assert call(sorter, files, "apply", plan(tmp_path, [row("a.pdf")])) == 1
    monkeypatch.undo()
    (entry,) = log_rows(files)
    assert entry["status"] == "sorted" and (files / entry["to"]).read_bytes() == b"a"
    assert run(files, "undo").returncode == 0               # the next command finishes the move first
    assert (files / "inbox/a.pdf").read_bytes() == b"a" and not (files / entry["to"]).exists()


def test_a_run_stopped_before_the_move_is_noticed_and_sorted_again(files, tmp_path, sorter, monkeypatch):
    (files / "inbox/a.pdf").write_bytes(b"a")

    def interrupted(source, target):
        raise KeyboardInterrupt
    monkeypatch.setattr(sorter, "move_no_replace", interrupted)
    with pytest.raises(KeyboardInterrupt):
        call(sorter, files, "apply", plan(tmp_path, [row("a.pdf")]))
    monkeypatch.undo()
    assert (files / "inbox/a.pdf").exists() and log_rows(files)[0]["status"] == "sorted"   # the stale row
    assert run(files, "apply", plan(tmp_path, [row("a.pdf")])).returncode == 0
    assert [e["status"] for e in log_rows(files)] == ["interrupted", "sorted"]
    assert_log_matches_disk(files)
    assert run(files, "undo").returncode == 0
    assert (files / "inbox/a.pdf").read_bytes() == b"a"
    assert "nothing to undo" in run(files, "undo").stdout


def test_a_log_that_cannot_be_saved_during_undo_is_put_right_next_time(files, tmp_path, sorter, monkeypatch):
    (files / "inbox/a.pdf").write_bytes(b"a")
    (files / "inbox/b.pdf").write_bytes(b"b")
    run(files, "apply", plan(tmp_path, [row("a.pdf"), row("b.pdf", what="lab-results")]))
    real, calls = sorter.os.replace, []

    def held(source, target):
        calls.append(target)
        if len(calls) >= 2:
            raise OSError(5, "Input/output error")
        return real(source, target)
    monkeypatch.setattr(sorter.os, "replace", held)
    assert call(sorter, files, "undo") == 1
    monkeypatch.undo()
    assert not [p.name for p in files.iterdir() if p.name.endswith(".tmp")]
    assert run(files, "undo").returncode == 0
    assert sorted(p.name for p in (files / "inbox").iterdir()) == ["a.pdf", "b.pdf"]
    assert "nothing to undo" in run(files, "undo").stdout


def test_a_plan_with_a_file_that_cannot_be_read_moves_nothing(files, tmp_path):
    import os
    for name in ("a", "b", "c"):
        (files / f"inbox/{name}.pdf").write_bytes(name.encode())
    (files / "inbox/b.pdf").chmod(0)
    if os.access(files / "inbox/b.pdf", os.R_OK):
        pytest.skip("running as an account that can read every file")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf", what="one"), row("b.pdf", what="two"),
                                                 row("c.pdf", what="three")]))
    assert result.returncode == 1 and "row 2" in result.stderr
    assert (files / "inbox/a.pdf").exists() and (files / "inbox/c.pdf").exists()


def test_plain_undo_reaches_an_older_run_when_the_newest_has_nothing_left(files, tmp_path):
    for name in ("a", "b"):
        (files / f"inbox/{name}.pdf").write_bytes(name.encode())
        run(files, "apply", plan(tmp_path, [row(f"{name}.pdf", what=f"notes-{name}")]))
    (files / "medical_records/civilian/20240315_riverside-clinic_notes-b.pdf").unlink()   # removed by hand
    assert run(files, "undo").returncode == 0
    assert (files / "inbox/a.pdf").exists()


def test_correct_keeps_one_row_for_a_record_it_adopted_and_refuses_working_documents(files):
    folder = files / "medical_records/civilian"
    (folder / "Old Scan.pdf").write_bytes(b"old")
    common = ["--source", "clinic", "--what", "scan", "--basis", "page 1"]
    assert run(files, "correct", "medical_records/civilian/Old Scan.pdf", "--date", "20200101", *common,
               "--adopt").returncode == 0
    assert run(files, "correct", "medical_records/civilian/20200101_clinic_scan.pdf", "--date", "20200102",
               *common).returncode == 0
    (entry,) = log_rows(files)
    assert entry["to"].endswith("20200102_clinic_scan.pdf")
    assert entry["was"] == "medical_records/civilian/Old Scan.pdf | medical_records/civilian/20200101_clinic_scan.pdf"
    (folder / "Disability_Tracker.xlsx").write_bytes(b"tracker")
    (folder / "20251014_session_transcript_ANALYSIS.docx").write_bytes(b"analysis")
    (folder / ".hidden").mkdir()
    (folder / ".hidden/20200101_x_y.pdf").write_bytes(b"h")
    for name in ("Disability_Tracker.xlsx", "20251014_session_transcript_ANALYSIS.docx", ".hidden/20200101_x_y.pdf"):
        assert run(files, "correct", f"medical_records/civilian/{name}", "--date", "20200101", *common).returncode == 1
        assert (folder / name).exists()
    assert run(files, "correct", "medical_records/civilian/20251014_session_transcript_ANALYSIS.docx",
               "--date", "20200101", *common, "--adopt").returncode == 1


@pytest.mark.parametrize("changes, refused", [
    ({"source": "army", "what": "dd-214-06-2012"}, False),
    ({"source": "army", "what": "sf-600-03-2019"}, False),
    ({"basis": "file stamp 20240315101500, page 1 date of service"}, False),
    ({"basis": "page 1, 123 45 6789"}, True),
    ({"basis": "page 1, 123\u201345\u20136789"}, True),
    ({"basis": "page 1, \uff11\uff12\uff13-45-6789"}, True),
    ({"source": "army", "what": "dd-214-45-6789"}, True),
    ({"basis": "page 1\x00\x1b[31m date of service"}, False),
])
def test_what_counts_as_an_id_number(files, tmp_path, changes, refused):
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf", **changes)]))
    assert (result.returncode == 1 and "ID number" in result.stderr) if refused else result.returncode == 0
    if not refused:
        assert "\x1b" not in (files / "sort_log.csv").read_text(encoding="utf-8-sig")


def test_a_range_may_run_past_today_only_for_a_whole_month_or_year(files, tmp_path):
    today = date.today()
    start = today.replace(day=1).strftime("%Y%m%d")
    year = f"{today.year}0101-{today.year}1231"
    tomorrow = (today + timedelta(days=1)).strftime("%Y%m%d")
    (files / "inbox/a.pdf").write_bytes(b"a")
    assert run(files, "apply", "--dry-run", plan(tmp_path, [row("a.pdf", date=year)])).returncode == 0
    for bad in (f"20240315-{tomorrow}", f"{start}-{today.year + 1}0115", tomorrow):
        result = run(files, "apply", plan(tmp_path, [row("a.pdf", date=bad)]))
        assert result.returncode == 1 and "future" in result.stderr, bad


def test_an_old_name_that_looks_like_a_formula_comes_back_unchanged(files, tmp_path):
    for name in ("=SUM(1+1).pdf", "'quoted.pdf", "-draft.pdf"):
        (files / "inbox" / name).write_bytes(name.encode())
    rows = [row(name, what=f"notes-{i}") for i, name in enumerate(("=SUM(1+1).pdf", "'quoted.pdf", "-draft.pdf"))]
    assert run(files, "apply", plan(tmp_path, rows)).returncode == 0
    raw = (files / "sort_log.csv").read_text(encoding="utf-8-sig")
    assert "'=SUM(1+1).pdf" in raw and ",=SUM" not in raw
    assert run(files, "undo").returncode == 0
    assert sorted(p.name for p in (files / "inbox").iterdir()) == ["'quoted.pdf", "-draft.pdf", "=SUM(1+1).pdf"]


def test_a_name_ending_in_a_date_does_not_keep_it_as_an_extension(files, tmp_path):
    (files / "inbox/visit 3.15.2024").write_bytes(b"v")
    assert run(files, "apply", plan(tmp_path, [row("visit 3.15.2024")])).returncode == 0
    assert (files / "medical_records/civilian/20240315_riverside-clinic_visit-notes").exists()


def test_a_folder_name_with_a_control_character_is_a_plain_refusal(files, tmp_path):
    (files / "inbox/a.pdf").write_bytes(b"a")
    result = run(files, "apply", plan(tmp_path, [row("a.pdf", folder="medical\u0000records")]))
    assert result.returncode == 1 and "Traceback" not in result.stderr and (files / "inbox/a.pdf").exists()
