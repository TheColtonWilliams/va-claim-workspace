"""Exception classes for gdrive."""


class GDriveError(Exception):
    """Base exception for all gdrive errors."""


class RcloneNotFoundError(GDriveError):
    """Raised when rclone is not found on PATH."""

    def __init__(self):
        super().__init__(
            "rclone not found on PATH. Install it: https://rclone.org/install/"
        )


class RcloneError(GDriveError):
    """Raised when an rclone command exits with a non-zero status."""

    def __init__(self, exit_code: int, stderr: str, command: list[str]):
        self.exit_code = exit_code
        self.stderr = stderr
        self.command = command
        cmd_str = " ".join(command)
        super().__init__(
            f"rclone command failed (exit {exit_code}): {cmd_str}\n{stderr}"
        )


class RemoteNotConfiguredError(GDriveError):
    """Raised when the configured rclone remote does not exist."""

    def __init__(self, remote: str):
        self.remote = remote
        super().__init__(
            f"Remote '{remote}' is not configured in rclone. Run 'gdrive setup' first."
        )


class ConfigError(GDriveError):
    """Raised for configuration file errors."""


class PathEscapeError(GDriveError):
    """Raised when a path attempts to escape the scoped remote directory."""

    def __init__(self, path: str, scoped_dir: str):
        self.path = path
        self.scoped_dir = scoped_dir
        super().__init__(
            f"Path '{path}' escapes the allowed directory '{scoped_dir}'. "
            f"All operations are restricted to this directory."
        )


class UnscopedError(GDriveError):
    """Raised when a transfer is attempted before a Drive folder is chosen."""

    def __init__(self) -> None:
        super().__init__(
            "No Drive folder is set, so this would act on your whole Drive. "
            'Run: gdrive init "<folder path on Drive>"'
        )
