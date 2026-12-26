"""High-level Google Drive operations wrapping rclone."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import GDriveConfig
from .exceptions import GDriveError, RemoteNotConfiguredError
from .formats import get_export_formats_flag
from .rclone import Rclone


class GoogleDrive:
    """High-level interface to Google Drive via rclone."""

    def __init__(self, config: GDriveConfig, rclone: Rclone | None = None) -> None:
        self.config = config
        self.rclone = rclone or Rclone()

    def check_remote(self) -> None:
        """Verify the configured remote exists in rclone."""
        if not self.rclone.remote_exists(self.config.remote):
            raise RemoteNotConfiguredError(self.config.remote)

    def ls(
        self,
        path: str = "",
        *,
        recursive: bool = False,
        dirs_only: bool = False,
        files_only: bool = False,
    ) -> list[dict[str, Any]]:
        """List files/dirs at the given remote path.

        Args:
            path: Remote path relative to default_remote_dir.
            recursive: Include subdirectories recursively.
            dirs_only: Only list directories.
            files_only: Only list files.

        Returns:
            List of dicts from rclone lsjson.
        """
        self.config.require_scope()
        args = ["lsjson", self.config.remote_path(path)]
        if recursive:
            args.append("--recursive")
        if dirs_only:
            args.append("--dirs-only")
        if files_only:
            args.append("--files-only")
        return self.rclone.run_json(args)

    def search(
        self,
        query: str,
        path: str = "",
        *,
        mime_type: str | None = None,
        min_age: str | None = None,
        max_age: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search for files matching a pattern.

        Args:
            query: Glob pattern to match filenames (e.g. "*.pdf", "report*").
            path: Remote path to search within.
            mime_type: Filter by MIME type.
            min_age: Minimum file age (e.g. "7d", "1M").
            max_age: Maximum file age (e.g. "1d", "2h").

        Returns:
            List of matching file dicts.
        """
        self.config.require_scope()
        args = ["lsjson", self.config.remote_path(path), "--recursive",
                "--include", query]
        if min_age:
            args.extend(["--min-age", min_age])
        if max_age:
            args.extend(["--max-age", max_age])
        results = self.rclone.run_json(args)
        if mime_type:
            results = [r for r in results if r.get("MimeType") == mime_type]
        return results

    def download(
        self,
        remote_path: str,
        local_path: str = ".",
        *,
        export_format: str | None = None,
        overwrite: bool = False,
    ) -> None:
        """Download a file or directory from Drive into a local folder.

        A local file that already exists is left alone unless overwrite is True.

        Args:
            remote_path: Path on the remote (relative to default_remote_dir).
            local_path: Local destination folder.
            export_format: Export format preset or custom string for Google Docs.
        """
        self.config.require_scope()
        src = self.config.remote_path(remote_path)
        args = ["copy", src, local_path]
        if not overwrite:
            args.append("--ignore-existing")
        fmt = export_format or self.config.export_format
        if fmt:
            args.extend(get_export_formats_flag(fmt))
        if self.config.verbose:
            args.append("--verbose")
        self.rclone.run(args, timeout=None)

    def upload(
        self,
        local_path: str,
        remote_path: str = "",
    ) -> None:
        """Upload a file or directory to Drive.

        Args:
            local_path: Local file or directory path.
            remote_path: Remote destination (relative to default_remote_dir).
        """
        self.config.require_scope()
        dst = self.config.remote_path(remote_path)
        local = Path(local_path)
        if local.is_file():
            args = ["copyto", str(local), f"{dst}/{local.name}"]
        else:
            args = ["copy", str(local), dst]
        if self.config.verbose:
            args.append("--verbose")
        self.rclone.run(args, timeout=None)

    def sync(
        self,
        local_dir: str,
        remote_dir: str = "",
        *,
        direction: str = "up",
        dry_run: bool = False,
        delete: bool = False,
    ) -> str:
        """Copy changes one way between local and remote.

        Nothing is deleted by default, in either direction.

        down: brings files that do not exist locally. It never overwrites or
              deletes a local file.
        up:   sends new and changed files; local wins. With delete=True, Drive
              files with no local copy go to Drive trash.

        Google-native files (Docs, Sheets) are skipped both ways. Use download()
        to export one.

        Args:
            local_dir: Local directory path.
            remote_dir: Remote directory (relative to default_remote_dir).
            direction: "up" (local→remote) or "down" (remote→local).
            dry_run: If True, show what would be done without making changes.
            delete: Up only. Mirror local deletions to Drive trash.

        Returns:
            Combined stdout+stderr output from rclone.
        """
        self.config.require_scope()
        if delete and direction != "up":
            raise GDriveError("--delete only works with --direction up.")
        remote = self.config.remote_path(remote_dir)
        if direction == "up":
            if not Path(local_dir).is_dir():
                raise GDriveError(f"Local folder not found: {local_dir}")
            if delete:
                if not any(p.is_file() for p in Path(local_dir).rglob("*")):
                    raise GDriveError(
                        f"{local_dir} has no files. Refusing to mirror an empty folder to Drive."
                    )
                args = ["sync", local_dir, remote, "--track-renames"]
            else:
                args = ["copy", local_dir, remote]
            args.append("--drive-use-trash=true")
        else:
            args = ["copy", remote, local_dir, "--ignore-existing"]
        args.append("--drive-skip-gdocs")
        # The sorter's own working files stay on this computer.
        for pattern in (".sort_records.lock", "sort_log.csv.*.tmp", ".*.part"):
            args += ["--exclude", pattern]
        if dry_run:
            args.append("--dry-run")
        if self.config.verbose:
            args.append("--verbose")
        result = self.rclone.run(args, timeout=None)
        return (result.stdout or "") + (result.stderr or "")

    def info(self) -> dict[str, Any]:
        """Get storage info (quota) for the remote.

        Returns:
            Dict with keys like Total, Used, Free, etc.
        """
        result = self.rclone.run_json(["about", f"{self.config.remote}:", "--json"])
        # about --json returns a single dict, not a list
        if isinstance(result, dict):
            return result
        return result[0] if result else {}
