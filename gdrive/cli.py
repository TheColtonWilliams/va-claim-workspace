"""Click CLI for gdrive."""

from __future__ import annotations

import json
import sys

import click

from .config import CONFIG_FILE, GDriveConfig, load_config, save_config
from .drive import GoogleDrive
from .exceptions import GDriveError
from .formats import EXPORT_PRESETS, is_google_native
from .rclone import Rclone


def _format_size(size: int) -> str:
    """Format a byte count for display. Returns '-' for negative sizes (Google Docs)."""
    if size < 0:
        return "-"
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(size) < 1024:
            if unit == "B":
                return f"{size} {unit}"
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} PB"


def _print_file_table(items: list[dict], show_path: bool = False) -> None:
    """Print files in a human-readable table."""
    if not items:
        click.echo("No items found.")
        return

    name_key = "Path" if show_path else "Name"
    rows = []
    for item in items:
        name = item.get(name_key, item.get("Name", ""))
        is_dir = item.get("IsDir", False)
        size = _format_size(item.get("Size", -1)) if not is_dir else "<DIR>"
        mime = item.get("MimeType", "")
        mod_time = item.get("ModTime", "")[:19]  # trim to seconds
        rows.append((name, size, mod_time, mime))

    # Calculate column widths
    headers = ("Name", "Size", "Modified", "Type")
    widths = [len(h) for h in headers]
    for row in rows:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(val))

    # Print header
    header_line = "  ".join(h.ljust(widths[i]) for i, h in enumerate(headers))
    click.echo(header_line)
    click.echo("  ".join("-" * w for w in widths))

    # Print rows
    for row in rows:
        click.echo("  ".join(val.ljust(widths[i]) for i, val in enumerate(row)))


def _get_drive(config: GDriveConfig | None = None) -> GoogleDrive:
    """Create a GoogleDrive instance, handling errors cleanly."""
    cfg = config or load_config()
    return GoogleDrive(cfg)


@click.group()
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output.")
@click.pass_context
def main(ctx: click.Context, verbose: bool) -> None:
    """gdrive: move files between this computer and one Google Drive folder."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ctx.ensure_object(dict)
    try:
        config = load_config()
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    if verbose:
        config.verbose = True
    ctx.obj["config"] = config


@main.command()
@click.argument("path", default="")
@click.option("-r", "--recursive", is_flag=True, help="List recursively.")
@click.option("--dirs-only", is_flag=True, help="Only show directories.")
@click.option("--files-only", is_flag=True, help="Only show files.")
@click.option("--json-output", "--json", "json_out", is_flag=True,
              help="Output as JSON.")
@click.pass_context
def ls(ctx: click.Context, path: str, recursive: bool, dirs_only: bool,
       files_only: bool, json_out: bool) -> None:
    """List files and directories on Google Drive."""
    try:
        drive = _get_drive(ctx.obj["config"])
        items = drive.ls(path, recursive=recursive, dirs_only=dirs_only,
                         files_only=files_only)
        if json_out:
            click.echo(json.dumps(items, indent=2))
        else:
            _print_file_table(items, show_path=recursive)
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("query")
@click.argument("path", default="")
@click.option("--type", "mime_type", default=None, help="Filter by MIME type.")
@click.option("--min-age", default=None, help="Minimum file age (e.g. 7d, 1M).")
@click.option("--max-age", default=None, help="Maximum file age (e.g. 1d, 2h).")
@click.option("--json-output", "--json", "json_out", is_flag=True,
              help="Output as JSON.")
@click.pass_context
def search(ctx: click.Context, query: str, path: str, mime_type: str | None,
           min_age: str | None, max_age: str | None, json_out: bool) -> None:
    """Search for files matching a glob pattern."""
    try:
        drive = _get_drive(ctx.obj["config"])
        items = drive.search(query, path, mime_type=mime_type,
                             min_age=min_age, max_age=max_age)
        if json_out:
            click.echo(json.dumps(items, indent=2))
        else:
            _print_file_table(items, show_path=True)
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("remote_path")
@click.argument("local_path", default=".")
@click.option("--format", "export_format", default=None,
              help=f"Export format: {', '.join(EXPORT_PRESETS)} or custom (e.g. docx,pdf).")
@click.option("--overwrite", is_flag=True, help="Replace local files that already exist.")
@click.pass_context
def download(ctx: click.Context, remote_path: str, local_path: str,
             export_format: str | None, overwrite: bool) -> None:
    """Download into a local FOLDER. Existing local files are kept."""
    try:
        drive = _get_drive(ctx.obj["config"])
        drive.download(remote_path, local_path, export_format=export_format,
                       overwrite=overwrite)
        click.echo(f"Downloaded '{remote_path}' → '{local_path}'")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("local_path")
@click.argument("remote_path", default="")
@click.pass_context
def upload(ctx: click.Context, local_path: str, remote_path: str) -> None:
    """Upload a file or directory to Google Drive."""
    try:
        drive = _get_drive(ctx.obj["config"])
        drive.upload(local_path, remote_path)
        click.echo(f"Uploaded '{local_path}' → '{remote_path or 'your Drive folder'}'")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("local_dir")
@click.argument("remote_dir", default="")
@click.option("--direction", "-d", type=click.Choice(["up", "down"]), default="up",
              help="Sync direction: up (computer to Drive) or down (Drive to computer).")
@click.option("--dry-run", is_flag=True, help="Show what would be done.")
@click.option("--delete", is_flag=True,
              help="Up only: send Drive files with no local copy to Drive trash.")
@click.pass_context
def sync(ctx: click.Context, local_dir: str, remote_dir: str,
         direction: str, dry_run: bool, delete: bool) -> None:
    """Copy changes one way. Deletes nothing unless you pass --delete."""
    try:
        drive = _get_drive(ctx.obj["config"])
        output = drive.sync(local_dir, remote_dir, direction=direction,
                            dry_run=dry_run, delete=delete)
        if output.strip():
            click.echo(output)
        label = "computer to Drive" if direction == "up" else "Drive to computer"
        if dry_run:
            click.echo(f"Dry run only ({label}). Nothing was changed.")
        else:
            click.echo(f"Sync complete ({label})")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.argument("remote_dir")
@click.pass_context
def init(ctx: click.Context, remote_dir: str) -> None:
    """Choose the one Drive folder this tool may touch. Set once, then locked."""
    config = ctx.obj["config"]
    if config.default_remote_dir:
        click.echo(
            f"Already set to '{config.default_remote_dir}'. To change it, edit "
            f"{CONFIG_FILE} yourself.", err=True)
        sys.exit(1)
    config.default_remote_dir = remote_dir.strip("/")
    if ".." in config.default_remote_dir.split("/"):
        click.echo("Error: the folder path cannot contain '..'.", err=True)
        sys.exit(1)
    try:
        config.require_scope()
        config.remote_path("x")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    save_config(config)
    click.echo(f"This tool is now limited to '{config.default_remote_dir}' on Drive.")


@main.command(name="info")
@click.pass_context
def info_cmd(ctx: click.Context) -> None:
    """Show Google Drive storage info."""
    try:
        drive = _get_drive(ctx.obj["config"])
        data = drive.info()
        if not data:
            click.echo("No info available.")
            return
        for key, val in data.items():
            if isinstance(val, (int, float)) and key != "Trashed":
                click.echo(f"{key}: {_format_size(int(val))}")
            else:
                click.echo(f"{key}: {val}")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command(name="config")
@click.option("--show", is_flag=True, help="Show current configuration.")
@click.option("--set", "set_values", nargs=2, multiple=True,
              metavar="KEY VALUE", help="Set a config value.")
@click.pass_context
def config_cmd(ctx: click.Context, show: bool, set_values: tuple) -> None:
    """View or modify gdrive configuration."""
    try:
        config = ctx.obj["config"]
        locked_keys = {"remote", "default_remote_dir"}
        if set_values:
            for key, value in set_values:
                if key in locked_keys:
                    click.echo(f"Error: '{key}' is locked and cannot be changed via CLI.", err=True)
                    sys.exit(1)
                if not hasattr(config, key):
                    click.echo(f"Error: Unknown config key '{key}'", err=True)
                    sys.exit(1)
                current = getattr(config, key)
                if isinstance(current, bool):
                    value = value.lower() in ("true", "1", "yes")
                setattr(config, key, value)
            save_config(config)
            click.echo("Configuration saved.")
        if show or not set_values:
            from dataclasses import fields
            for f in fields(config):
                click.echo(f"{f.name} = {getattr(config, f.name)}")
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@main.command()
@click.pass_context
def setup(ctx: click.Context) -> None:
    """Set up rclone remote for Google Drive."""
    try:
        rclone = Rclone()
    except GDriveError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    config = ctx.obj["config"]
    remotes = rclone.list_remotes()

    if config.remote in remotes:
        click.echo(f"Remote '{config.remote}' is already configured.")
        if not click.confirm("Reconfigure it?", default=False):
            return

    click.echo("Launching rclone config...")
    click.echo("Create a new remote with these settings:")
    click.echo(f"  Name: {config.remote}")
    click.echo("  Type: drive (Google Drive)")
    click.echo()
    rclone.run_interactive(["config"])

    if rclone.remote_exists(config.remote):
        click.echo(f"\nRemote '{config.remote}' is ready.")
    else:
        click.echo(f"\nWarning: Remote '{config.remote}' not found after setup.",
                    err=True)
        click.echo(f"Run setup again and name the remote '{config.remote}'.", err=True)
