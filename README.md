# Documentation Drift Monitor (Prototype)

This repository contains a small, personal proof-of-concept for a **Documentation Drift Monitor**.

The goal is to experiment with a helper that can:

- Compare **code/config snapshots** to **documentation excerpts**
- Highlight potential **drift** between what’s implemented vs what’s described
- Produce a compact **drift report** (sections, items, severity)
- Append a minimal **evidence record** whenever a drift check is run

This is a personal R&D prototype, not a production documentation or compliance system.

<!-- current-status:start -->
## Current status

Last update applied: 2026-12-27.

**Changed in this update**

- Updated `.gitignore`.

**Checked**

- On macOS: 64 tests pass.
- `python -m src.cli --scope fixtures/scope.yaml` runs without errors.
<!-- current-status:end -->

## Goals

- Make it easier for an individual engineer to:
  - Point the tool at a small part of the code/config and related docs
  - Get a **concise report** of likely mismatches (“doc says X, code does Y”)
  - Track over time when drift checks were run and what they found.
- Keep inputs, outputs, and code small enough to understand quickly.

## Non-goals

- Full documentation platform or docs engine
- Automated docs generation
- Large-scale, repo-wide indexing or search

## Status

- [x] Initial specification (`SPEC.md`)
- [x] Minimal flow: code/config + doc excerpts -> drift report
- [x] Evidence log of drift checks
- [x] Basic CLI
- [x] Run instructions in README

## How this repo is structured

- `SPEC.md` -- detailed specification for this prototype
- `DISCLAIMER.md` -- IP and usage disclaimer
- `memory/constitution.md` -- constraints/instructions for IDE agents
- `src/` -- Python implementation
  - `models.py` -- dataclasses for ScopeConfig, DriftItem, DriftReport, EvidenceEntry
  - `loader.py` -- scope config loader and file readers
  - `extractor.py` -- heuristic entity extraction (endpoints, flags)
  - `comparator.py` -- drift comparison logic and severity labeling
  - `reporter.py` -- report formatting (JSON and Markdown)
  - `evidence.py` -- append-only JSONL evidence logging
  - `cli.py` -- click CLI entry point
- `fixtures/` -- sample scope configs, code/config snippets, and doc excerpts
- `tests/` -- pytest test suite

---

## Quick Start

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run a drift check

```bash
# JSON output (default)
python -m src.cli --scope fixtures/scope.yaml

# Markdown output
python -m src.cli --scope fixtures/scope.yaml --format markdown

# Write report to a file
python -m src.cli --scope fixtures/scope.yaml --out report.json

# Append evidence log
python -m src.cli --scope fixtures/scope.yaml --log evidence.jsonl

# Check feature flags instead of endpoints
python -m src.cli --scope fixtures/scope_flags.yaml --format markdown
```

### CLI options

```text
Usage: python -m src.cli [OPTIONS]

Options:
  --scope PATH                Path to the scope config YAML file. [required]
  --out PATH                  Path to write the drift report. Prints to stdout
                              if omitted.
  --log PATH                  Path to the evidence log file (JSONL). Appends
                              an entry per run.
  --format [json|markdown]    Output format for the drift report.
  --base-dir DIRECTORY        Base directory for resolving relative file paths
                              in the scope config. Defaults to current working
                              directory.
  --help                      Show this message and exit.
```

### Run tests

```bash
python -m pytest tests/ -v
```

## Scope Config Format

A scope config is a YAML file that tells the tool what to check:

```yaml
scope_id: "notifications-service-endpoints"
code_paths:
  - "fixtures/code/notifications.py"
config_paths:
  - "fixtures/config/notifications.yaml"
doc_paths:
  - "fixtures/docs/notifications-api.md"
focus: "endpoints"   # "endpoints" or "flags"
```

Paths are resolved relative to the current working directory (or `--base-dir` if specified).

## Evidence Log

Each run with `--log` appends a single JSONL entry:

```json
{"timestamp":"2025-01-09T14:22:00Z","scope_id":"notifications-service-endpoints","total_items":3,"overall_severity":"high"}
```

See `SPEC.md` for detailed requirements.

---
