#!/usr/bin/env python3
"""Write or update .docx documents with styled formatting.

Usage:
    doc_write.py <file_path> <content_file|->

    If <file_path> exists, replaces all content with new styled content.
    If <file_path> doesn't exist, creates a new .docx with styled content.

    Content is read from a file path or stdin (use - for stdin).

Formatting rules:
    ========  lines → treated as Heading 1 dividers (next non-empty line becomes H1)
    --------  lines → treated as Heading 2 dividers (next non-empty line becomes H2)
    # Text    → Heading 1
    ## Text   → Heading 2
    ### Text  → Heading 3
    Lines ending with : (short) → Heading 3 (e.g., "Evidence FOR:", "Action Items:")
    Lines starting with + or -  → bullet list items
    Lines starting with N.      → numbered list items
    **text**                    → bold inline
    Plain lines                 → Normal paragraph
"""

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor


def _is_separator(line: str, char: str) -> bool:
    """Check if a line is a separator (e.g., ======== or --------)."""
    stripped = line.strip()
    return len(stripped) >= 6 and all(c == char for c in stripped)


def _is_heading3_label(line: str) -> bool:
    """Detect short lines ending with : that should be H3 (e.g., 'Evidence FOR:')."""
    stripped = line.strip()
    if not stripped.endswith(":"):
        return False
    # Short label lines, not full sentences
    if len(stripped) > 60:
        return False
    # Must have some text before the colon
    if len(stripped) < 3:
        return False
    return True


def _add_formatted_text(paragraph, text: str):
    """Add text to a paragraph, handling **bold** markers."""
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)


def _style_heading(paragraph, level: int):
    """Apply heading style and formatting."""
    if level == 1:
        paragraph.style = paragraph.part.document.styles["Heading 1"]
    elif level == 2:
        paragraph.style = paragraph.part.document.styles["Heading 2"]
    elif level == 3:
        paragraph.style = paragraph.part.document.styles["Heading 3"]


def write_docx(path: Path, content: str) -> None:
    """Write content to a .docx file with proper styling."""
    doc = Document()

    # Configure default styles
    style = doc.styles["Normal"]
    style.font.size = Pt(11)
    style.font.name = "Calibri"
    style.paragraph_format.space_after = Pt(4)

    for level in (1, 2, 3):
        hstyle = doc.styles[f"Heading {level}"]
        hstyle.font.name = "Calibri"
        if level == 1:
            hstyle.font.size = Pt(18)
            hstyle.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        elif level == 2:
            hstyle.font.size = Pt(14)
            hstyle.font.color.rgb = RGBColor(0x2E, 0x4A, 0x7A)
        elif level == 3:
            hstyle.font.size = Pt(12)
            hstyle.font.color.rgb = RGBColor(0x3B, 0x5E, 0x8A)
            hstyle.font.bold = True

    lines = content.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]

        # Skip pure separator lines
        if _is_separator(line, "="):
            # Next non-empty line after === is Heading 1
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines):
                text = lines[i].strip()
                # Skip a trailing === separator if present
                if i + 1 < len(lines) and _is_separator(lines[i + 1], "="):
                    i += 1
                if text:
                    p = doc.add_paragraph()
                    _style_heading(p, 1)
                    _add_formatted_text(p, text)
            i += 1
            continue

        if _is_separator(line, "-"):
            # Next non-empty line after --- is Heading 2
            i += 1
            while i < len(lines) and not lines[i].strip():
                i += 1
            if i < len(lines):
                text = lines[i].strip()
                # Skip a trailing --- separator if present
                if i + 1 < len(lines) and _is_separator(lines[i + 1], "-"):
                    i += 1
                if text:
                    p = doc.add_paragraph()
                    _style_heading(p, 2)
                    _add_formatted_text(p, text)
            i += 1
            continue

        stripped = line.strip()

        # Empty line → skip (spacing handled by paragraph formatting)
        if not stripped:
            i += 1
            continue

        # Markdown-style headings
        if stripped.startswith("### "):
            p = doc.add_paragraph()
            _style_heading(p, 3)
            _add_formatted_text(p, stripped[4:])
            i += 1
            continue

        if stripped.startswith("## "):
            p = doc.add_paragraph()
            _style_heading(p, 2)
            _add_formatted_text(p, stripped[3:])
            i += 1
            continue

        if stripped.startswith("# "):
            p = doc.add_paragraph()
            _style_heading(p, 1)
            _add_formatted_text(p, stripped[2:])
            i += 1
            continue

        # Short label lines ending with : → Heading 3
        if _is_heading3_label(stripped):
            p = doc.add_paragraph()
            _style_heading(p, 3)
            _add_formatted_text(p, stripped)
            i += 1
            continue

        # Bullet list items (lines starting with +, -, or *)
        bullet_match = re.match(r"^\s*[+\-*]\s+(.+)$", line)
        if bullet_match:
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_text(p, bullet_match.group(1).strip())
            i += 1
            continue

        # Numbered list items (lines starting with N. )
        num_match = re.match(r"^\s*(\d+)\.\s+(.+)$", line)
        if num_match:
            p = doc.add_paragraph(style="List Number")
            _add_formatted_text(p, num_match.group(2).strip())
            i += 1
            continue

        # Indented sub-items that start with a label like "DC:", "Target:", etc.
        sublabel_match = re.match(r"^\s{2,}(\w[\w\s/]*:\s*.+)$", line)
        if sublabel_match:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.style.font.size = Pt(11)
            text = sublabel_match.group(1).strip()
            # Bold the label part before the colon
            colon_idx = text.index(":")
            run = p.add_run(text[: colon_idx + 1])
            run.bold = True
            run.font.size = Pt(11)
            run2 = p.add_run(text[colon_idx + 1 :])
            run2.font.size = Pt(11)
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        _add_formatted_text(p, stripped)
        i += 1

    doc.save(str(path))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: doc_write.py <output.docx> <content_file | ->", file=sys.stderr)
        sys.exit(1)

    out_path = Path(sys.argv[1])
    content_src = sys.argv[2]
    if out_path.suffix.lower() != ".docx":
        sys.exit(f"doc_write.py only writes .docx files, not {out_path.suffix or out_path.name}")

    if content_src == "-":
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")
        content = sys.stdin.read()
    else:
        content = Path(content_src).read_text(encoding="utf-8")

    write_docx(out_path, content)
    print(f"Written: {out_path}")
