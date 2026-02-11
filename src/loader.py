"""Scope loader and file readers for the Documentation Drift Monitor."""

import os
from pathlib import Path
from typing import Dict, List

import yaml

from src.models import ScopeConfig


def load_scope_config(path: str) -> ScopeConfig:
    """Load a scope configuration from a YAML file.

    Args:
        path: Path to the YAML scope config file.

    Returns:
        A validated ScopeConfig instance.

    Raises:
        FileNotFoundError: If the config file does not exist.
        ValueError: If the config is invalid.
    """
    config_path = Path(path)
    if not config_path.exists():
        raise FileNotFoundError(f"scope config not found: {path}")

    with open(config_path, "r") as f:
        raw = yaml.safe_load(f)

    if not isinstance(raw, dict):
        raise ValueError(f"scope config must be a YAML mapping, got {type(raw).__name__}")

    config = ScopeConfig(
        scope_id=raw.get("scope_id", ""),
        code_paths=raw.get("code_paths", []),
        config_paths=raw.get("config_paths", []),
        doc_paths=raw.get("doc_paths", []),
        focus=raw.get("focus", "endpoints"),
    )

    errors = config.validate()
    if errors:
        raise ValueError(f"invalid scope config: {'; '.join(errors)}")

    return config


def read_file(path: str, base_dir: str = "") -> str:
    """Read the contents of a file as text.

    Args:
        path: Path to the file. If relative, resolved against base_dir.
        base_dir: Base directory for resolving relative paths.

    Returns:
        The file contents as a string.

    Raises:
        FileNotFoundError: If the file does not exist.
    """
    resolved = Path(base_dir) / path if base_dir else Path(path)
    if not resolved.exists():
        raise FileNotFoundError(f"file not found: {resolved}")
    return resolved.read_text(encoding="utf-8")


def read_files(paths: List[str], base_dir: str = "") -> Dict[str, str]:
    """Read multiple files and return a mapping of path to content.

    Args:
        paths: List of file paths.
        base_dir: Base directory for resolving relative paths.

    Returns:
        Dict mapping each path to its file contents.
    """
    results = {}
    for p in paths:
        results[p] = read_file(p, base_dir)
    return results
