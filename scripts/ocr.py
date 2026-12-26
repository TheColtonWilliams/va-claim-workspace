#!/usr/bin/env python3
"""Read the words on a scanned page or a photo, on this computer.

This script does not use the network. The reading is done by Tesseract, a free program that
runs on your own machine. The words it prints are then read by your assistant like any other
text. A scanned PDF page is first turned into a picture by pdftoppm
(Poppler) or, if that is not installed, by the pypdfium2 package.

    ocr.py check              what is installed, and what to install if something is missing
    ocr.py FILE [--page N]    print the words on a photo, or on one page of a PDF

OCR misreads. A 3 can come out as an 8 and a faint line can vanish. Treat what it prints
as a draft of the page, and check any date or number against the page itself.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

IMAGES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".gif", ".webp", ".pnm", ".ppm", ".pgm"}
WINDOWS_TESSERACT = (r"C:\Program Files\Tesseract-OCR\tesseract.exe",
                     r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe")
INSTALL = {
    "tesseract": {
        "win32": "winget install -e --id tesseract-ocr.tesseract",
        "darwin": "brew install tesseract",
        "linux": "sudo apt install tesseract-ocr   (Fedora: sudo dnf install tesseract)",
    },
    "renderer": {
        "win32": "pip install pypdfium2",
        "darwin": "brew install poppler   (or: pip install pypdfium2)",
        "linux": "sudo apt install poppler-utils   (or: pip install pypdfium2)",
    },
}


class OcrError(Exception):
    """OCR could not be done. The message says why and what to install."""


def system() -> str:
    return "win32" if os.name == "nt" else "darwin" if sys.platform == "darwin" else "linux"


def tesseract() -> str | None:
    found = shutil.which("tesseract")
    if found:
        return found
    return next((path for path in WINDOWS_TESSERACT if os.path.isfile(path)), None)


def renderer() -> str | None:
    """How a PDF page becomes a picture here: 'pdftoppm', 'pypdfium2' or None."""
    if shutil.which("pdftoppm"):
        return "pdftoppm"
    try:
        import pypdfium2  # noqa: F401
        return "pypdfium2"
    except Exception:
        return None


def missing() -> list[str]:
    """Plain lines saying what is not installed and how to install it. Empty when OCR is ready."""
    lines = []
    if not tesseract():
        lines.append(f"Tesseract (reads the words) is not installed. Install it with: "
                     f"{INSTALL['tesseract'][system()]}")
    if not renderer():
        lines.append(f"Nothing here can turn a PDF page into a picture. Install one with: "
                     f"{INSTALL['renderer'][system()]}")
    return lines


def available(for_pdf: bool = False) -> bool:
    return bool(tesseract()) and (not for_pdf or bool(renderer()))


def run_tesseract(image: Path, language: str = "eng") -> str:
    program = tesseract()
    if not program:
        raise OcrError(missing()[0])
    try:
        result = subprocess.run([program, str(image), "stdout", "-l", language], capture_output=True,
                                timeout=300)
    except subprocess.TimeoutExpired:
        raise OcrError("reading this page took too long and was stopped") from None
    except OSError as error:
        raise OcrError(f"Tesseract could not be started ({error.strerror or error})") from None
    if result.returncode != 0:
        reason = result.stderr.decode("utf-8", "replace").strip().splitlines()
        raise OcrError(f"Tesseract could not read it ({reason[-1] if reason else 'no reason given'})")
    return result.stdout.decode("utf-8", "replace").strip()


def image_text(path: Path, language: str = "eng") -> str:
    """The words on a photo or scan saved as a picture."""
    if path.suffix.lower() not in IMAGES:
        raise OcrError(f"{path.suffix or 'this kind of file'} is not a picture Tesseract can read. Save a "
                       f"copy as .jpg or .png in claim-workspace/tmp/ and read that")
    return run_tesseract(path, language)


def render_page(pdf: Path, page: int, folder: Path) -> Path:
    """Turn one page of a PDF (counted from 1) into a grey picture in folder."""
    how = renderer()
    if how == "pdftoppm":
        stem = folder / "page"
        try:
            result = subprocess.run(["pdftoppm", "-r", "300", "-gray", "-png", "-f", str(page), "-l", str(page),
                                     "-singlefile", str(pdf), str(stem)], capture_output=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired) as error:
            raise OcrError(f"the page could not be turned into a picture ({error})") from None
        picture = stem.with_suffix(".png")
        if result.returncode != 0 or not picture.is_file():
            reason = result.stderr.decode("utf-8", "replace").strip().splitlines()
            raise OcrError(f"the page could not be turned into a picture "
                           f"({reason[-1] if reason else 'no reason given'})")
        return picture
    if how == "pypdfium2":
        import pypdfium2
        try:
            document = pypdfium2.PdfDocument(str(pdf))
            bitmap = document[page - 1].render(scale=300 / 72, grayscale=True)
            width, height, stride = bitmap.width, bitmap.height, bitmap.stride
            data = bytes(bitmap.buffer)
        except Exception as error:
            raise OcrError(f"the page could not be turned into a picture ({type(error).__name__})") from None
        picture = folder / "page.pgm"                # a plain grey picture: no other package needed
        with open(picture, "wb") as handle:
            handle.write(f"P5 {width} {height} 255\n".encode())
            for row in range(height):
                handle.write(data[row * stride: row * stride + width])
        return picture
    raise OcrError(next(line for line in missing() if "picture" in line))


def pdf_page_text(pdf: Path, page: int, language: str = "eng") -> str:
    """The words on one page of a scanned PDF. Pages count from 1."""
    if not tesseract():
        raise OcrError(missing()[0])
    if page < 1:
        raise OcrError("pages count from 1")
    clean_up_when_stopped()
    with tempfile.TemporaryDirectory(prefix="claim-ocr-") as folder:   # the picture is deleted afterwards
        return run_tesseract(render_page(pdf, page, Path(folder)), language)


def clean_up_when_stopped() -> None:
    """Make a stop signal end the program the normal way, so the page picture is deleted first."""
    import signal
    import threading
    if threading.current_thread() is not threading.main_thread() or not hasattr(signal, "SIGTERM"):
        return
    if signal.getsignal(signal.SIGTERM) is signal.SIG_DFL:
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Read a scanned page or a photo on this computer.")
    parser.add_argument("file", help="a photo or a PDF, or the word check")
    parser.add_argument("--page", type=int, default=1, help="which page of a PDF (default 1)")
    parser.add_argument("--language", default="eng", help="Tesseract language code (default eng)")
    args = parser.parse_args(argv)
    if args.file == "check":
        problems = missing()
        if problems:
            print("Reading scans on this computer is not set up yet:")
            for line in problems:
                print(f"- {line}")
            return 1
        print(f"Ready. Words are read by {tesseract()}. PDF pages become pictures with {renderer()}.\n"
              f"This step runs on this computer. The words it prints are then read by your assistant like "
              f"any other text.")
        return 0
    path = Path(args.file)
    if not path.is_file():
        print(f"No such file: {args.file}", file=sys.stderr)
        return 1
    try:
        text = pdf_page_text(path, args.page, args.language) if path.suffix.lower() == ".pdf" \
            else image_text(path, args.language)
    except OcrError as error:
        print(f"{path.name}: {error}.", file=sys.stderr)
        return 1
    print(text if text else "[OCR found no words on this page.]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
