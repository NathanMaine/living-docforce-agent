"""Tests for scope loader and file readers."""

import os
import tempfile

import pytest
import yaml

from src.loader import load_scope_config, read_file, read_files


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")


class TestLoadScopeConfig:
    def test_load_valid_scope(self):
        config = load_scope_config(os.path.join(FIXTURES_DIR, "scope.yaml"))
        assert config.scope_id == "notifications-service-endpoints"
        assert config.focus == "endpoints"
        assert len(config.code_paths) >= 1
        assert len(config.doc_paths) >= 1

    def test_load_flags_scope(self):
        config = load_scope_config(os.path.join(FIXTURES_DIR, "scope_flags.yaml"))
        assert config.scope_id == "feature-flags-check"
        assert config.focus == "flags"

    def test_missing_file(self):
        with pytest.raises(FileNotFoundError):
            load_scope_config("/nonexistent/path.yaml")

    def test_invalid_config(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump({"scope_id": ""}, f)
            f.flush()
            with pytest.raises(ValueError, match="invalid scope config"):
                load_scope_config(f.name)
        os.unlink(f.name)

    def test_non_mapping_config(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("- just\n- a\n- list\n")
            f.flush()
            with pytest.raises(ValueError, match="YAML mapping"):
                load_scope_config(f.name)
        os.unlink(f.name)


class TestReadFile:
    def test_read_existing_file(self):
        content = read_file(
            "fixtures/code/notifications.py",
            base_dir=os.path.join(FIXTURES_DIR, ".."),
        )
        assert "flask" in content.lower() or "route" in content.lower()

    def test_read_missing_file(self):
        with pytest.raises(FileNotFoundError):
            read_file("nonexistent.txt")


class TestReadFiles:
    def test_read_multiple(self):
        base = os.path.join(FIXTURES_DIR, "..")
        results = read_files(
            ["fixtures/code/notifications.py", "fixtures/docs/notifications-api.md"],
            base_dir=base,
        )
        assert len(results) == 2
        assert "fixtures/code/notifications.py" in results
        assert "fixtures/docs/notifications-api.md" in results
