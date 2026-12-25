"""Tests for gdrive.rclone."""

import json
import subprocess
from unittest.mock import MagicMock, patch

import pytest

from gdrive.exceptions import RcloneError, RcloneNotFoundError
from gdrive.rclone import Rclone


@pytest.fixture
def rclone():
    """Create an Rclone instance with mocked shutil.which."""
    with patch("shutil.which", return_value="/usr/bin/rclone"):
        return Rclone()


class TestRcloneInit:
    def test_raises_when_not_found(self):
        with patch("shutil.which", return_value=None):
            with pytest.raises(RcloneNotFoundError):
                Rclone()

    def test_success_when_found(self):
        with patch("shutil.which", return_value="/usr/bin/rclone"):
            rc = Rclone()
            assert rc._binary == "/usr/bin/rclone"


class TestRun:
    def test_successful_command(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=["rclone", "version"], returncode=0,
            stdout="rclone v1.60.0\n", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            result = rclone.run(["version"])
            assert result.stdout == "rclone v1.60.0\n"
            mock_run.assert_called_once_with(
                ["/usr/bin/rclone", "version"],
                capture_output=True, text=True, timeout=None,
                stdin=subprocess.DEVNULL,
            )

    def test_raises_on_failure(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=["rclone", "bad"], returncode=1,
            stdout="", stderr="error message"
        )
        with patch("subprocess.run", return_value=mock_result):
            with pytest.raises(RcloneError) as exc_info:
                rclone.run(["bad"])
            assert exc_info.value.exit_code == 1
            assert "error message" in exc_info.value.stderr

    def test_no_check(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=["rclone", "bad"], returncode=1,
            stdout="", stderr="error"
        )
        with patch("subprocess.run", return_value=mock_result):
            result = rclone.run(["bad"], check=False)
            assert result.returncode == 1

    def test_timeout_passed(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=["rclone", "ls"], returncode=0, stdout="", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result) as mock_run:
            rclone.run(["ls"], timeout=30)
            assert mock_run.call_args[1]["timeout"] == 30


class TestRunJson:
    def test_parses_json(self, rclone):
        data = [{"Name": "file.txt", "Size": 100}]
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout=json.dumps(data), stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            result = rclone.run_json(["lsjson", "remote:"])
            assert result == data

    def test_empty_output(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            result = rclone.run_json(["lsjson", "remote:empty"])
            assert result == []

    def test_whitespace_only_output(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="  \n  ", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            result = rclone.run_json(["lsjson", "remote:empty"])
            assert result == []


class TestListRemotes:
    def test_parses_remotes(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="gdrive:\npersonal:\n", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            remotes = rclone.list_remotes()
            assert remotes == ["gdrive", "personal"]

    def test_empty_remotes(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            remotes = rclone.list_remotes()
            assert remotes == []


class TestRemoteExists:
    def test_exists(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="gdrive:\n", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            assert rclone.remote_exists("gdrive") is True

    def test_not_exists(self, rclone):
        mock_result = subprocess.CompletedProcess(
            args=[], returncode=0, stdout="other:\n", stderr=""
        )
        with patch("subprocess.run", return_value=mock_result):
            assert rclone.remote_exists("gdrive") is False
