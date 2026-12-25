"""Tests for gdrive.formats."""

from gdrive.formats import (
    EXPORT_PRESETS,
    GOOGLE_MIME_TYPES,
    get_export_formats_flag,
    is_google_native,
)


class TestIsGoogleNative:
    def test_google_doc(self):
        assert is_google_native("application/vnd.google-apps.document") is True

    def test_google_sheet(self):
        assert is_google_native("application/vnd.google-apps.spreadsheet") is True

    def test_google_slides(self):
        assert is_google_native("application/vnd.google-apps.presentation") is True

    def test_regular_pdf(self):
        assert is_google_native("application/pdf") is False

    def test_empty_string(self):
        assert is_google_native("") is False


class TestGetExportFormatsFlag:
    def test_office_preset(self):
        result = get_export_formats_flag("office")
        assert result == ["--drive-export-formats", "docx,xlsx,pptx,svg"]

    def test_libre_preset(self):
        result = get_export_formats_flag("libre")
        assert result == ["--drive-export-formats", "odt,ods,odp,svg"]

    def test_pdf_preset(self):
        result = get_export_formats_flag("pdf")
        assert result == ["--drive-export-formats", "pdf"]

    def test_custom_format_string(self):
        result = get_export_formats_flag("docx,pdf")
        assert result == ["--drive-export-formats", "docx,pdf"]

    def test_unknown_preset_treated_as_custom(self):
        result = get_export_formats_flag("txt")
        assert result == ["--drive-export-formats", "txt"]


class TestConstants:
    def test_all_presets_exist(self):
        assert "office" in EXPORT_PRESETS
        assert "libre" in EXPORT_PRESETS
        assert "pdf" in EXPORT_PRESETS

    def test_google_doc_in_mime_types(self):
        assert "application/vnd.google-apps.document" in GOOGLE_MIME_TYPES
