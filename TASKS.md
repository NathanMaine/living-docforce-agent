# Tasks

- [x] Define data models and validation for `ScopeConfig`, `DriftItem`, `DriftReport`, `EvidenceEntry`.
- [x] Create fixtures under `fixtures/`: sample scope config, code/config snippets, doc excerpts, expected drift report, evidence log sample.
- [x] Implement scope loader and file readers for code/config/docs.
- [x] Implement entity extractors for endpoints/flags (heuristics first, optional LLM assist) and comparison logic.
- [x] Implement severity labeling and report formatting (JSON + Markdown/text).
- [x] Implement evidence logging (append-only JSONL/CSV) with timestamp, scope_id, total_items, severity.
- [x] Provide CLI `drift --scope <path> [--out <path>] [--log <path>] [--format markdown|json]`.
- [x] Add tests for scope loading, extraction, comparison, reporting, and evidence logging using fixtures.
- [x] Update README with usage examples once CLI exists.
