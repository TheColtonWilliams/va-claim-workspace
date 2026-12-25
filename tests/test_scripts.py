"""Tests for the document scripts."""

import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _write(target, text="hello"):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "doc_write.py"), str(target), "-"],
        input=text, capture_output=True, text=True, encoding="utf-8",
    )


def test_doc_write_refuses_other_file_types(tmp_path):
    target = tmp_path / "tracker.xlsx"
    target.write_bytes(b"original")
    result = _write(target)
    assert result.returncode != 0
    assert target.read_bytes() == b"original"


def test_doc_write_then_read_round_trip(tmp_path):
    target = tmp_path / "note.docx"
    assert _write(target, "caf\u00e9 \u2192 ok").returncode == 0
    out = subprocess.run(
        [sys.executable, str(SCRIPTS / "doc_read.py"), str(target)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert out.returncode == 0
    assert "caf\u00e9 \u2192 ok" in out.stdout
