"""Tests for gdrive.drive."""

import json
import subprocess
from unittest.mock import MagicMock, call, patch

import pytest

from gdrive.config import GDriveConfig
from gdrive.drive import GoogleDrive
from gdrive.exceptions import GDriveError, RemoteNotConfiguredError, UnscopedError
from gdrive.rclone import Rclone


@pytest.fixture
def mock_rclone():
    """Create a mock Rclone instance."""
    rc = MagicMock(spec=Rclone)
    return rc


@pytest.fixture
def config():
    return GDriveConfig(remote="testremote", export_format="office",
                        default_remote_dir="Claim")


@pytest.fixture
def drive(config, mock_rclone):
    return GoogleDrive(config, rclone=mock_rclone)


class TestCheckRemote:
    def test_raises_when_not_configured(self, drive, mock_rclone):
        mock_rclone.remote_exists.return_value = False
        with pytest.raises(RemoteNotConfiguredError):
            drive.check_remote()

    def test_passes_when_configured(self, drive, mock_rclone):
        mock_rclone.remote_exists.return_value = True
        drive.check_remote()  # should not raise


class TestLs:
    def test_basic_ls(self, drive, mock_rclone):
        expected = [{"Name": "file.txt", "Size": 100}]
        mock_rclone.run_json.return_value = expected
        result = drive.ls()
        mock_rclone.run_json.assert_called_once_with(["lsjson", "testremote:Claim"])
        assert result == expected

    def test_ls_with_path(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        drive.ls("Documents")
        mock_rclone.run_json.assert_called_once_with(
            ["lsjson", "testremote:Claim/Documents"]
        )

    def test_ls_recursive(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        drive.ls(recursive=True)
        args = mock_rclone.run_json.call_args[0][0]
        assert "--recursive" in args

    def test_ls_dirs_only(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        drive.ls(dirs_only=True)
        args = mock_rclone.run_json.call_args[0][0]
        assert "--dirs-only" in args

    def test_ls_files_only(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        drive.ls(files_only=True)
        args = mock_rclone.run_json.call_args[0][0]
        assert "--files-only" in args


class TestSearch:
    def test_basic_search(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = [{"Name": "report.pdf"}]
        result = drive.search("*.pdf")
        args = mock_rclone.run_json.call_args[0][0]
        assert "lsjson" in args
        assert "--include" in args
        assert "*.pdf" in args
        assert "--recursive" in args

    def test_search_with_mime_filter(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = [
            {"Name": "a.pdf", "MimeType": "application/pdf"},
            {"Name": "b.txt", "MimeType": "text/plain"},
        ]
        result = drive.search("*", mime_type="application/pdf")
        assert len(result) == 1
        assert result[0]["Name"] == "a.pdf"

    def test_search_with_age_filters(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        drive.search("*", min_age="7d", max_age="1M")
        args = mock_rclone.run_json.call_args[0][0]
        assert "--min-age" in args
        assert "7d" in args
        assert "--max-age" in args
        assert "1M" in args


class TestDownload:
    def test_basic_download(self, drive, mock_rclone):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.download("file.txt", "/tmp/dest")
        args = mock_rclone.run.call_args[0][0]
        assert "copy" in args
        assert "testremote:Claim/file.txt" in args
        assert "/tmp/dest" in args
        assert "--drive-export-formats" in args
        assert "docx,xlsx,pptx,svg" in args  # default "office" preset

    def test_download_with_custom_format(self, drive, mock_rclone):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.download("doc.gdoc", "/tmp", export_format="pdf")
        args = mock_rclone.run.call_args[0][0]
        assert "--drive-export-formats" in args
        assert "pdf" in args

    def test_download_verbose(self, drive, mock_rclone, config):
        config.verbose = True
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.download("file.txt", "/tmp")
        args = mock_rclone.run.call_args[0][0]
        assert "--verbose" in args


class TestUpload:
    def test_upload_file(self, drive, mock_rclone, tmp_path):
        test_file = tmp_path / "test.txt"
        test_file.write_text("hello")
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.upload(str(test_file))
        args = mock_rclone.run.call_args[0][0]
        assert "copyto" in args
        assert str(test_file) in args

    def test_upload_directory(self, drive, mock_rclone, tmp_path):
        test_dir = tmp_path / "mydir"
        test_dir.mkdir()
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.upload(str(test_dir))
        args = mock_rclone.run.call_args[0][0]
        assert "copy" in args


class TestSync:
    def test_sync_up(self, drive, mock_rclone, tmp_path):
        mock_rclone.run.return_value = MagicMock(stdout="done\n", stderr="")
        result = drive.sync(str(tmp_path), "remote_dir", direction="up")
        args = mock_rclone.run.call_args[0][0]
        assert args[0] == "copy"
        assert args[1] == str(tmp_path)
        assert args[2] == "testremote:Claim/remote_dir"

    def test_sync_down(self, drive, mock_rclone):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync("/local", "remote_dir", direction="down")
        args = mock_rclone.run.call_args[0][0]
        assert args[1] == "testremote:Claim/remote_dir"
        assert args[2] == "/local"

    @pytest.mark.parametrize("direction", ["up", "down"])
    def test_the_sorters_working_files_stay_on_this_computer(self, drive, mock_rclone, tmp_path, direction):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync(str(tmp_path), direction=direction)
        args = mock_rclone.run.call_args[0][0]
        excluded = [args[i + 1] for i, arg in enumerate(args) if arg == "--exclude"]
        assert ".sort_records.lock" in excluded and "sort_log.csv" not in excluded

    def test_sync_dry_run(self, drive, mock_rclone, tmp_path):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync(str(tmp_path), direction="up", dry_run=True)
        args = mock_rclone.run.call_args[0][0]
        assert "--dry-run" in args


class TestSyncSafety:
    """The defaults must not be able to destroy anyone's files."""

    def _args(self, mock_rclone):
        return mock_rclone.run.call_args[0][0]

    def test_down_never_deletes_or_overwrites(self, drive, mock_rclone):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync("/local", direction="down")
        args = self._args(mock_rclone)
        assert args[0] == "copy"
        assert "--ignore-existing" in args

    def test_down_refuses_delete(self, drive, mock_rclone):
        with pytest.raises(GDriveError):
            drive.sync("/local", direction="down", delete=True)
        mock_rclone.run.assert_not_called()

    def test_up_does_not_delete_by_default(self, drive, mock_rclone, tmp_path):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync(str(tmp_path), direction="up")
        assert self._args(mock_rclone)[0] == "copy"

    def test_up_delete_mirrors_to_trash(self, drive, mock_rclone, tmp_path):
        (tmp_path / "a.txt").write_text("x")
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync(str(tmp_path), direction="up", delete=True)
        args = self._args(mock_rclone)
        assert args[0] == "sync"
        assert "--drive-use-trash=true" in args

    def test_up_delete_refuses_empty_folder(self, drive, mock_rclone, tmp_path):
        with pytest.raises(GDriveError):
            drive.sync(str(tmp_path), direction="up", delete=True)
        mock_rclone.run.assert_not_called()

    def test_up_refuses_missing_folder(self, drive, mock_rclone, tmp_path):
        with pytest.raises(GDriveError):
            drive.sync(str(tmp_path / "nope"), direction="up")
        mock_rclone.run.assert_not_called()

    @pytest.mark.parametrize("direction", ["up", "down"])
    def test_google_native_files_skipped_both_ways(self, drive, mock_rclone, tmp_path, direction):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.sync(str(tmp_path), direction=direction)
        assert "--drive-skip-gdocs" in self._args(mock_rclone)

    def test_unscoped_transfers_refused(self, mock_rclone, tmp_path):
        unscoped = GoogleDrive(GDriveConfig(remote="testremote"), rclone=mock_rclone)
        with pytest.raises(UnscopedError):
            unscoped.sync(str(tmp_path), direction="up")
        with pytest.raises(UnscopedError):
            unscoped.sync(str(tmp_path), direction="down")
        with pytest.raises(UnscopedError):
            unscoped.upload(str(tmp_path))
        with pytest.raises(UnscopedError):
            unscoped.download("x")
        mock_rclone.run.assert_not_called()

    def test_download_keeps_existing_unless_told(self, drive, mock_rclone):
        mock_rclone.run.return_value = MagicMock(stdout="", stderr="")
        drive.download("a.txt", "/tmp")
        assert "--ignore-existing" in self._args(mock_rclone)
        drive.download("a.txt", "/tmp", overwrite=True)
        assert "--ignore-existing" not in self._args(mock_rclone)


class TestInfo:
    def test_info_dict_response(self, drive, mock_rclone):
        info_data = {"Total": 16106127360, "Used": 5368709120, "Free": 10737418240}
        mock_rclone.run_json.return_value = info_data
        result = drive.info()
        assert result == info_data

    def test_info_list_response(self, drive, mock_rclone):
        info_data = [{"Total": 16106127360}]
        mock_rclone.run_json.return_value = info_data
        result = drive.info()
        assert result == {"Total": 16106127360}

    def test_info_empty(self, drive, mock_rclone):
        mock_rclone.run_json.return_value = []
        result = drive.info()
        assert result == {}


class TestListingNeedsAFolder:
    """Before a folder is chosen, nothing may list the whole Drive."""

    def test_ls_refused_without_folder(self, mock_rclone):
        drive = GoogleDrive(GDriveConfig(remote="testremote"), rclone=mock_rclone)
        with pytest.raises(GDriveError):
            drive.ls("", recursive=True)
        mock_rclone.run_json.assert_not_called()

    def test_search_refused_without_folder(self, mock_rclone):
        drive = GoogleDrive(GDriveConfig(remote="testremote"), rclone=mock_rclone)
        with pytest.raises(GDriveError):
            drive.search("*.pdf")
        mock_rclone.run_json.assert_not_called()
