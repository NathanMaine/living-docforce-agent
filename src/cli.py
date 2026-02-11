"""CLI entry point for the Documentation Drift Monitor."""

import sys
from datetime import datetime, timezone
from pathlib import Path

import click

from src.comparator import compare_endpoints, compare_flags
from src.evidence import append_evidence, build_evidence_entry
from src.extractor import (
    extract_endpoints_from_code,
    extract_endpoints_from_docs,
    extract_flags_from_config,
    extract_flags_from_docs,
)
from src.loader import load_scope_config, read_files
from src.models import DriftReport
from src.reporter import format_json, format_markdown


@click.command()
@click.option(
    "--scope",
    required=True,
    type=click.Path(exists=True),
    help="Path to the scope config YAML file.",
)
@click.option(
    "--out",
    default=None,
    type=click.Path(),
    help="Path to write the drift report. Prints to stdout if omitted.",
)
@click.option(
    "--log",
    "log_path",
    default=None,
    type=click.Path(),
    help="Path to the evidence log file (JSONL). Appends an entry per run.",
)
@click.option(
    "--format",
    "fmt",
    default="json",
    type=click.Choice(["json", "markdown"], case_sensitive=False),
    help="Output format for the drift report.",
)
@click.option(
    "--base-dir",
    "base_dir_opt",
    default=None,
    type=click.Path(exists=True, file_okay=False),
    help="Base directory for resolving relative file paths in the scope config. "
         "Defaults to the current working directory.",
)
def drift(scope: str, out: str, log_path: str, fmt: str, base_dir_opt: str) -> None:
    """Run a documentation drift check.

    Loads a scope config, reads code/config and doc files, extracts entities,
    compares them, and produces a drift report.
    """
    scope_path = Path(scope).resolve()
    # Use explicit base-dir, or fall back to current working directory
    base_dir = base_dir_opt if base_dir_opt else str(Path.cwd())

    # Load scope config
    try:
        config = load_scope_config(str(scope_path))
    except (FileNotFoundError, ValueError) as e:
        click.echo(f"Error loading scope config: {e}", err=True)
        sys.exit(1)

    click.echo(f"Scope: {config.scope_id} (focus: {config.focus})")

    # Read source files
    try:
        code_contents = read_files(config.code_paths, base_dir)
        config_contents = read_files(config.config_paths, base_dir)
        doc_contents = read_files(config.doc_paths, base_dir)
    except FileNotFoundError as e:
        click.echo(f"Error reading files: {e}", err=True)
        sys.exit(1)

    click.echo(
        f"Loaded {len(code_contents)} code file(s), "
        f"{len(config_contents)} config file(s), "
        f"{len(doc_contents)} doc file(s)."
    )

    # Extract entities and compare based on focus
    if config.focus == "endpoints":
        source_endpoints = []
        for path, content in code_contents.items():
            source_endpoints.extend(extract_endpoints_from_code(content, source_file=path))
        for path, content in config_contents.items():
            source_endpoints.extend(extract_endpoints_from_code(content, source_file=path))

        doc_endpoints = []
        for path, content in doc_contents.items():
            doc_endpoints.extend(extract_endpoints_from_docs(content, source_file=path))

        click.echo(
            f"Extracted {len(source_endpoints)} endpoint(s) from code, "
            f"{len(doc_endpoints)} from docs."
        )

        drift_items = compare_endpoints(source_endpoints, doc_endpoints)

    elif config.focus == "flags":
        source_flags = []
        for path, content in config_contents.items():
            source_flags.extend(extract_flags_from_config(content, source_file=path))
        for path, content in code_contents.items():
            source_flags.extend(extract_flags_from_config(content, source_file=path))

        doc_flags = []
        for path, content in doc_contents.items():
            doc_flags.extend(extract_flags_from_docs(content, source_file=path))

        click.echo(
            f"Extracted {len(source_flags)} flag(s) from config, "
            f"{len(doc_flags)} from docs."
        )

        drift_items = compare_flags(source_flags, doc_flags)

    else:
        click.echo(f"Unsupported focus: {config.focus}", err=True)
        sys.exit(1)

    # Build report
    report = DriftReport(scope_id=config.scope_id, items=drift_items)

    # Format output
    if fmt == "markdown":
        output = format_markdown(report)
    else:
        output = format_json(report)

    # Write or print report
    if out:
        out_path = Path(out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
        click.echo(f"Report written to {out}")
    else:
        click.echo("")
        click.echo(output)

    # Append evidence log
    if log_path:
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        entry = build_evidence_entry(report, timestamp)
        append_evidence(entry, log_path)
        click.echo(f"Evidence logged to {log_path}")

    # Summary
    click.echo(
        f"\nDrift check complete: {report.total_items} item(s), "
        f"severity: {report.overall_severity}"
    )


if __name__ == "__main__":
    drift()
