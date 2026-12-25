"""Load and save gdrive configuration."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass, field, fields
from pathlib import Path

from .exceptions import ConfigError, PathEscapeError, UnscopedError

CONFIG_DIR = Path.home() / ".config" / "va-claim-workspace"
CONFIG_FILE = CONFIG_DIR / "config.toml"


@dataclass
class GDriveConfig:
    remote: str = "gdrive"
    export_format: str = "office"
    default_local_dir: str = "."
    default_remote_dir: str = ""
    verbose: bool = False

    def remote_path(self, path: str = "") -> str:
        """Build a full remote:path string.

        Raises PathEscapeError if the resolved path escapes default_remote_dir.
        """
        base = self.default_remote_dir
        if path:
            base = path if not base else f"{base}/{path}"
        if self.default_remote_dir:
            self._validate_path(base)
        return f"{self.remote}:{base}"

    def require_scope(self) -> None:
        """Refuse to transfer files until the Drive folder has been chosen."""
        if not self.default_remote_dir.strip("/. "):
            raise UnscopedError()

    def _validate_path(self, resolved: str) -> None:
        """Ensure resolved path stays within the scoped directory."""
        from posixpath import normpath
        normalized = normpath(resolved)
        scoped = normpath(self.default_remote_dir)
        if normalized != scoped and not normalized.startswith(scoped + "/"):
            raise PathEscapeError(resolved, self.default_remote_dir)


def load_config() -> GDriveConfig:
    """Load config from ~/.config/va-claim-workspace/config.toml, returning defaults if absent."""
    if not CONFIG_FILE.exists():
        return GDriveConfig()

    try:
        text = CONFIG_FILE.read_text(encoding="utf-8")
        data = tomllib.loads(text)
    except Exception as e:
        raise ConfigError(f"Failed to read config file {CONFIG_FILE}: {e}") from e

    valid_fields = {f.name for f in fields(GDriveConfig)}
    filtered = {k: v for k, v in data.items() if k in valid_fields}
    return GDriveConfig(**filtered)


def save_config(config: GDriveConfig) -> None:
    """Save config to ~/.config/va-claim-workspace/config.toml."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    lines = []
    for f in fields(config):
        value = getattr(config, f.name)
        if isinstance(value, bool):
            lines.append(f"{f.name} = {str(value).lower()}")
        elif isinstance(value, str):
            lines.append(f"{f.name} = {json.dumps(value, ensure_ascii=False)}")
        else:
            lines.append(f"{f.name} = {value}")
    CONFIG_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
