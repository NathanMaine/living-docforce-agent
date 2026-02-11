# Plan

- [x] Baseline documentation: README, DISCLAIMER, SPEC, constitution.
- [x] Define data shapes for scope configs, drift items, reports, and evidence entries.
- [x] Implement scope loader and file readers for code/config/docs.
- [x] Implement entity extraction for endpoints/flags (heuristics + optional LLM assist).
- [x] Implement drift comparator and severity labeling.
- [x] Implement drift report formatter (JSON + Markdown) and evidence logging (JSONL/CSV).
- [x] Provide CLI command, e.g., `drift --scope <path> [--out <path>] [--log <path>] [--format markdown|json]`.
- [x] Add fixtures and tests for scope loading, extraction, comparison, reporting, and logging.
- [x] Update README with usage examples once CLI exists.

## Near-Term Sequence

1. Define models/types and validation for `ScopeConfig`, `DriftItem`, `DriftReport`, `EvidenceEntry`.
2. Build scope loader + file readers; stub extraction for endpoints/flags.
3. Implement comparator + severity rules; generate structured report and Markdown/text rendering.
4. Wire CLI to load scope, run extraction/comparison, emit report, append evidence log.
5. Add fixtures under `fixtures/` (sample scope, code/doc snippets) and tests.
6. Document CLI usage and evidence log format in README.
