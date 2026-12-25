"""Low-level subprocess wrapper for rclone — the only module that calls subprocess."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any

from .exceptions import RcloneError, RcloneNotFoundError


class Rclone:
    """Thin wrapper around rclone subprocess calls."""

    def __init__(self) -> None:
        self._binary = shutil.which("rclone")
        if self._binary is None:
            raise RcloneNotFoundError()

    def run(
        self,
        args: list[str],
        *,
        check: bool = True,
        timeout: int | None = None,
        inherit_stdin: bool = False,
    ) -> subprocess.CompletedProcess[str]:
        """Run an rclone command and return the CompletedProcess.

        Args:
            args: Arguments to pass after 'rclone'.
            check: If True, raise RcloneError on non-zero exit.
            timeout: Timeout in seconds. None means no timeout.
            inherit_stdin: If True, inherit stdin for interactive commands.

        Returns:
            The completed subprocess result.

        Raises:
            RcloneError: If the command fails and check is True.
        """
        cmd = [self._binary, *args]
        result = subprocess.run(
            cmd,
            capture_output=not inherit_stdin,
            text=True,
            timeout=timeout,
            stdin=None if inherit_stdin else subprocess.DEVNULL,
        )
        if check and result.returncode != 0:
            raise RcloneError(
                exit_code=result.returncode,
                stderr=result.stderr or "",
                command=cmd,
            )
        return result

    def run_json(self, args: list[str], **kwargs: Any) -> list[dict[str, Any]]:
        """Run an rclone command and parse JSON output.

        Returns:
            Parsed JSON (typically a list of dicts from lsjson).
        """
        result = self.run(args, **kwargs)
        if not result.stdout or not result.stdout.strip():
            return []
        return json.loads(result.stdout)

    def run_interactive(self, args: list[str]) -> subprocess.CompletedProcess[str]:
        """Run an rclone command with inherited stdin/stdout for interactive use."""
        cmd = [self._binary, *args]
        return subprocess.run(cmd)

    def list_remotes(self) -> list[str]:
        """List configured rclone remotes (without trailing colons)."""
        result = self.run(["listremotes"])
        remotes = []
        for line in result.stdout.strip().splitlines():
            remotes.append(line.rstrip(":").strip())
        return remotes

    def remote_exists(self, name: str) -> bool:
        """Check if a named remote is configured."""
        return name in self.list_remotes()
