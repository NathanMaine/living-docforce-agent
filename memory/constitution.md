# Constitution for IDE / AI Assistants (Documentation Drift Monitor)

This document describes how IDE-integrated AI assistants (e.g., Copilot Chat) should behave when working in this repository.

1. General Rules
- Treat this repository as a personal prototype, not a production documentation or compliance tool.
- Avoid generating or suggesting:
  - Employer-specific repository names, internal documentation structures, or proprietary APIs
  - Real customer names, project names, or URLs
  - Any content that looks like it is copied from internal docs
- Use generic service names, endpoints, flags, and configuration examples.

2. Scope of Assistance
- AI assistants may help with:
  - Implementing:
    - CLI or HTTP endpoints
    - Scope configuration loaders
    - File readers for code/config/docs
    - Extraction utilities (endpoints, flags, etc.)
    - Comparison logic and drift item builders
    - Evidence logging (JSONL/CSV)
  - Designing:
    - Data models for scopes, drift items, reports, and evidence entries
    - Prompt patterns for extracting structured representations from text
  - Writing:
    - Tests/fixtures for sample scopes and drift cases
    - Documentation as capabilities evolve
- AI assistants should not:
  - Introduce heavy parsing frameworks or AST libraries without clear benefit
  - Embed any secrets, tokens, or internal URLs
  - Recreate internal documentation or repo layouts from real organizations.

3. Design Preferences
- Clear models, for example:
  - `ScopeConfig`
  - `DriftItem`
  - `DriftReport`
  - `EvidenceEntry`
- Small, focused modules such as:
  - `scopeLoader`
  - `fileReader`
  - `entityExtractor`
  - `driftComparator`
  - `reportFormatter`
  - `evidenceLog`
- Simple, explicit logging and error handling (e.g., which files were loaded, what entities were extracted, any comparison failures).

4. Safety & IP
- Do not reference employer names, internal products, or proprietary documentation.
- Keep examples and patterns abstract and generic.
- When in doubt, choose conservative, generic designs over detailed replicas of real documentation and systems.
