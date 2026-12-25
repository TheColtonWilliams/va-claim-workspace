"""Tests for gdrive.cli."""

import json
from unittest.mock import MagicMock, patch

import pytest
from click.testing import CliRunner

from gdrive.cli import _format_size, main
from gdrive.config import GDriveConfig
from gdrive.exceptions import RcloneNotFoundError


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def mock_config():
    return GDriveConfig(remote="testremote")


@pytest.fixture
def mock_drive(mock_config):
    """Patch _get_drive to return a mock GoogleDrive."""
    drive = MagicMock()
    with patch("gdrive.cli._get_drive", return_value=drive):
        yield drive


@pytest.fixture(autouse=True)
def mock_load_config(mock_config):
    with patch("gdrive.cli.load_config", return_value=mock_config):
        yield


class TestFormatSize:
    def test_negative_size(self):
        assert _format_size(-1) == "-"

    def test_bytes(self):
        assert _format_size(500) == "500 B"

    def test_kilobytes(self):
        result = _format_size(1536)
        assert "KB" in result

    def test_megabytes(self):
        result = _format_size(5 * 1024 * 1024)
        assert "MB" in result

    def test_zero(self):
        assert _format_size(0) == "0 B"


class TestLsCommand:
    def test_ls_default(self, runner, mock_drive):
        mock_drive.ls.return_value = [
            {"Name": "file.txt", "Size": 1024, "IsDir": False,
             "MimeType": "text/plain", "ModTime": "2024-01-01T00:00:00.000Z"}
        ]
        result = runner.invoke(main, ["ls"])
        assert result.exit_code == 0
        assert "file.txt" in result.output

    def test_ls_json(self, runner, mock_drive):
        items = [{"Name": "file.txt", "Size": 1024}]
        mock_drive.ls.return_value = items
        result = runner.invoke(main, ["ls", "--json"])
        assert result.exit_code == 0
        parsed = json.loads(result.output)
        assert parsed == items

    def test_ls_recursive(self, runner, mock_drive):
        mock_drive.ls.return_value = []
        result = runner.invoke(main, ["ls", "-r"])
        assert result.exit_code == 0
        mock_drive.ls.assert_called_once_with(
            "", recursive=True, dirs_only=False, files_only=False
        )

    def test_ls_empty(self, runner, mock_drive):
        mock_drive.ls.return_value = []
        result = runner.invoke(main, ["ls"])
        assert result.exit_code == 0
        assert "No items found" in result.output

    def test_ls_google_doc_size(self, runner, mock_drive):
        mock_drive.ls.return_value = [
            {"Name": "My Doc", "Size": -1, "IsDir": False,
             "MimeType": "application/vnd.google-apps.document",
             "ModTime": "2024-01-01T00:00:00.000Z"}
        ]
        result = runner.invoke(main, ["ls"])
        assert result.exit_code == 0
        assert "My Doc" in result.output
        # Size -1 should display as "-", not "0 B"
        lines = result.output.strip().split("\n")
        data_line = [l for l in lines if "My Doc" in l][0]
        assert "-" in data_line


class TestSearchCommand:
    def test_search(self, runner, mock_drive):
        mock_drive.search.return_value = [
            {"Name": "report.pdf", "Path": "docs/report.pdf", "Size": 2048,
             "IsDir": False, "MimeType": "application/pdf",
             "ModTime": "2024-01-01T00:00:00.000Z"}
        ]
        result = runner.invoke(main, ["search", "*.pdf"])
        assert result.exit_code == 0
        assert "report.pdf" in result.output

    def test_search_json(self, runner, mock_drive):
        items = [{"Name": "report.pdf", "Path": "report.pdf"}]
        mock_drive.search.return_value = items
        result = runner.invoke(main, ["search", "*.pdf", "--json"])
        assert result.exit_code == 0
        assert json.loads(result.output) == items


class TestDownloadCommand:
    def test_download(self, runner, mock_drive):
        result = runner.invoke(main, ["download", "file.txt", "/tmp"])
        assert result.exit_code == 0
        mock_drive.download.assert_called_once_with(
            "file.txt", "/tmp", export_format=None, overwrite=False)
        assert "Downloaded" in result.output

    def test_download_with_format(self, runner, mock_drive):
        result = runner.invoke(main, ["download", "doc", "--format", "pdf"])
        assert result.exit_code == 0
        mock_drive.download.assert_called_once_with(
            "doc", ".", export_format="pdf", overwrite=False)


class TestUploadCommand:
    def test_upload(self, runner, mock_drive):
        result = runner.invoke(main, ["upload", "/tmp/file.txt"])
        assert result.exit_code == 0
        mock_drive.upload.assert_called_once_with("/tmp/file.txt", "")
        assert "Uploaded" in result.output

    def test_upload_with_remote_path(self, runner, mock_drive):
        result = runner.invoke(main, ["upload", "/tmp/file.txt", "Documents"])
        assert result.exit_code == 0
        mock_drive.upload.assert_called_once_with("/tmp/file.txt", "Documents")


class TestSyncCommand:
    def test_sync_up(self, runner, mock_drive):
        mock_drive.sync.return_value = ""
        result = runner.invoke(main, ["sync", "/local"])
        assert result.exit_code == 0
        assert "Sync complete" in result.output

    def test_sync_down(self, runner, mock_drive):
        mock_drive.sync.return_value = ""
        result = runner.invoke(main, ["sync", "/local", "--direction", "down"])
        assert result.exit_code == 0
        mock_drive.sync.assert_called_once_with(
            "/local", "", direction="down", dry_run=False, delete=False
        )

    def test_sync_dry_run(self, runner, mock_drive):
        mock_drive.sync.return_value = "would copy file.txt\n"
        result = runner.invoke(main, ["sync", "/local", "--dry-run"])
        assert result.exit_code == 0
        assert "Dry run only" in result.output
        assert "Sync complete" not in result.output


class TestInitCommand:
    def test_sets_folder_once(self, runner, mock_config):
        with patch("gdrive.cli.save_config") as save:
            result = runner.invoke(main, ["init", "Personal/VA Claim/"])
        assert result.exit_code == 0
        assert save.call_args[0][0].default_remote_dir == "Personal/VA Claim"

    def test_refuses_to_change_it(self, runner, mock_config):
        mock_config.default_remote_dir = "Claim"
        with patch("gdrive.cli.save_config") as save:
            result = runner.invoke(main, ["init", "Other"])
        assert result.exit_code != 0
        save.assert_not_called()

    @pytest.mark.parametrize("bad", ["a/../..", "../x", "a/../b"])
    def test_refuses_parent_folders(self, runner, mock_config, bad):
        with patch("gdrive.cli.save_config") as save:
            result = runner.invoke(main, ["init", bad])
        assert result.exit_code != 0
        save.assert_not_called()

    def test_accepts_dots_inside_a_name(self, runner, mock_config):
        with patch("gdrive.cli.save_config") as save:
            result = runner.invoke(main, ["init", "VA..2024/Claim"])
        assert result.exit_code == 0
        assert save.call_args[0][0].default_remote_dir == "VA..2024/Claim"

    @pytest.mark.parametrize("bad", ["", "/", ".", "../"])
    def test_refuses_whole_drive(self, runner, mock_config, bad):
        with patch("gdrive.cli.save_config") as save:
            result = runner.invoke(main, ["init", bad])
        assert result.exit_code != 0
        save.assert_not_called()


class TestConfigCommand:
    def test_config_show(self, runner, mock_config):
        result = runner.invoke(main, ["config", "--show"])
        assert result.exit_code == 0
        assert "remote = testremote" in result.output

    def test_config_set(self, runner, mock_config):
        with patch("gdrive.cli.save_config") as mock_save:
            result = runner.invoke(main, ["config", "--set", "export_format", "pdf"])
            assert result.exit_code == 0
            assert "Configuration saved" in result.output
            mock_save.assert_called_once()

    def test_config_set_unknown_key(self, runner, mock_config):
        result = runner.invoke(main, ["config", "--set", "badkey", "val"])
        assert result.exit_code != 0
        assert "Unknown config key" in result.output

    def test_config_set_locked_remote(self, runner, mock_config):
        result = runner.invoke(main, ["config", "--set", "remote", "newremote"])
        assert result.exit_code != 0
        assert "locked" in result.output

    def test_config_set_locked_default_remote_dir(self, runner, mock_config):
        result = runner.invoke(main, ["config", "--set", "default_remote_dir", "other"])
        assert result.exit_code != 0
        assert "locked" in result.output


class TestInfoCommand:
    def test_info(self, runner, mock_drive):
        mock_drive.info.return_value = {
            "Total": 16106127360,
            "Used": 5368709120,
        }
        result = runner.invoke(main, ["info"])
        assert result.exit_code == 0
        assert "Total" in result.output
        assert "Used" in result.output

    def test_info_empty(self, runner, mock_drive):
        mock_drive.info.return_value = {}
        result = runner.invoke(main, ["info"])
        assert result.exit_code == 0
        assert "No info available" in result.output
