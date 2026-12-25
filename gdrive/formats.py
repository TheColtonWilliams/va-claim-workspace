"""Google MIME type to export format mapping."""

GOOGLE_MIME_TYPES: dict[str, str] = {
    "application/vnd.google-apps.document": "Google Doc",
    "application/vnd.google-apps.spreadsheet": "Google Sheet",
    "application/vnd.google-apps.presentation": "Google Slides",
    "application/vnd.google-apps.drawing": "Google Drawing",
    "application/vnd.google-apps.jam": "Google Jamboard",
    "application/vnd.google-apps.form": "Google Form",
    "application/vnd.google-apps.site": "Google Site",
    "application/vnd.google-apps.script": "Google Apps Script",
    "application/vnd.google-apps.map": "Google My Maps",
}

EXPORT_PRESETS: dict[str, str] = {
    "office": "docx,xlsx,pptx,svg",
    "libre": "odt,ods,odp,svg",
    "pdf": "pdf",
}


def get_export_formats_flag(preset_or_custom: str) -> list[str]:
    """Return rclone flags for the given export format preset or custom string.

    Args:
        preset_or_custom: A preset name ("office", "libre", "pdf") or a custom
            comma-separated format string (e.g. "docx,xlsx").

    Returns:
        A list like ["--drive-export-formats", "docx,xlsx,pptx,svg"].
    """
    formats = EXPORT_PRESETS.get(preset_or_custom, preset_or_custom)
    return ["--drive-export-formats", formats]


def is_google_native(mime_type: str) -> bool:
    """Check if a MIME type is a Google Workspace native document type."""
    return mime_type in GOOGLE_MIME_TYPES
