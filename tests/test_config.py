"""Tests for gdrive.config."""

from pathlib import Path
from unittest.mock import patch

import pytest

from gdrive.config import CONFIG_FILE, GDriveConfig, load_config, save_config
from gdrive.exceptions import ConfigError, PathEscapeError


class TestGDriveConfig:
    def test_defaults(self):
        cfg = GDriveConfig()
        assert cfg.remote == "gdrive"
        assert cfg.export_format == "office"
        assert cfg.default_local_dir == "."
        assert cfg.default_remote_dir == ""
        assert cfg.verbose is False

    def test_remote_path_no_args(self):
        cfg = GDriveConfig(remote="myremote")
        assert cfg.remote_path() == "myremote:"

    def test_remote_path_with_path(self):
        cfg = GDriveConfig(remote="myremote")
        assert cfg.remote_path("docs/file.txt") == "myremote:docs/file.txt"

    def test_remote_path_with_default_dir(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="base")
        assert cfg.remote_path() == "myremote:base"
        assert cfg.remote_path("sub") == "myremote:base/sub"

    def test_remote_path_rejects_traversal(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="base/scoped")
        with pytest.raises(PathEscapeError):
            cfg.remote_path("../../etc")

    def test_remote_path_rejects_parent_escape(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="base/scoped")
        with pytest.raises(PathEscapeError):
            cfg.remote_path("../other")

    def test_remote_path_rejects_sibling_with_same_prefix(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="base/scoped")
        with pytest.raises(PathEscapeError):
            cfg.remote_path("../scoped-old/file")

    def test_remote_path_allows_subdirs(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="base/scoped")
        assert cfg.remote_path("sub/dir") == "myremote:base/scoped/sub/dir"

    def test_remote_path_no_validation_when_unscoped(self):
        cfg = GDriveConfig(remote="myremote", default_remote_dir="")
        assert cfg.remote_path("../anywhere") == "myremote:../anywhere"


class TestLoadConfig:
    def test_returns_defaults_when_no_file(self, tmp_path):
        fake_config = tmp_path / "config.toml"
        with patch("gdrive.config.CONFIG_FILE", fake_config):
            cfg = load_config()
        assert cfg.remote == "gdrive"

    def test_loads_valid_config(self, tmp_path):
        config_file = tmp_path / "config.toml"
        config_file.write_text(
            'remote = "test_remote"\n'
            'export_format = "pdf"\n'
            'verbose = true\n'
        )
        with patch("gdrive.config.CONFIG_FILE", config_file):
            cfg = load_config()
        assert cfg.remote == "test_remote"
        assert cfg.export_format == "pdf"
        assert cfg.verbose is True

    def test_ignores_unknown_keys(self, tmp_path):
        config_file = tmp_path / "config.toml"
        config_file.write_text(
            'remote = "myremote"\n'
            'unknown_key = "ignored"\n'
        )
        with patch("gdrive.config.CONFIG_FILE", config_file):
            cfg = load_config()
        assert cfg.remote == "myremote"
        assert not hasattr(cfg, "unknown_key")

    def test_raises_config_error_on_bad_toml(self, tmp_path):
        config_file = tmp_path / "config.toml"
        config_file.write_text("not valid toml {{{}}")
        with patch("gdrive.config.CONFIG_FILE", config_file):
            with pytest.raises(ConfigError):
                load_config()


class TestSaveConfig:
    def test_round_trip(self, tmp_path):
        config_dir = tmp_path / "gdrive"
        config_file = config_dir / "config.toml"
        with (
            patch("gdrive.config.CONFIG_DIR", config_dir),
            patch("gdrive.config.CONFIG_FILE", config_file),
        ):
            cfg = GDriveConfig(remote="test", export_format="pdf", verbose=True)
            save_config(cfg)

            loaded = load_config()
            assert loaded.remote == "test"
            assert loaded.export_format == "pdf"
            assert loaded.verbose is True

    def test_creates_directory(self, tmp_path):
        config_dir = tmp_path / "nested" / "gdrive"
        config_file = config_dir / "config.toml"
        with (
            patch("gdrive.config.CONFIG_DIR", config_dir),
            patch("gdrive.config.CONFIG_FILE", config_file),
        ):
            save_config(GDriveConfig())
            assert config_file.exists()


class TestOddFolderNames:
    @pytest.mark.parametrize("name", ['VA\\Claim', 'My "VA" folder', "Reclamación VA", "Заявка"])
    def test_folder_name_survives_save_and_load(self, tmp_path, name):
        config_dir = tmp_path / "cfg"
        config_file = config_dir / "config.toml"
        with (
            patch("gdrive.config.CONFIG_DIR", config_dir),
            patch("gdrive.config.CONFIG_FILE", config_file),
        ):
            save_config(GDriveConfig(default_remote_dir=name))
            assert load_config().default_remote_dir == name
