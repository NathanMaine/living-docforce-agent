# Specification: Documentation Drift Monitor (Prototype)

## 1. Problem

Documentation frequently becomes **out of sync** with implementation:

- APIs change but docs don’t
- Config defaults evolve without being updated in docs
- Behavior notes become stale after refactors

This can cause confusion, bugs, and wasted time.

This prototype explores a small **Documentation Drift Monitor** that:

- Accepts source snippets (code/config) and documentation excerpts
- Detects **likely drift** between description and implementation
- Outputs a **drift report** and logs minimal **evidence** for each check

The goal is to support **spot checks** over focused areas (not full repo scans).

---

## 2. Users and Use Cases

### Users

- **Developers / maintainers** wanting to sanity-check a part of the system.
- **Experimenters** exploring drift detection patterns that might later scale.

### Primary use cases (first slice)

1. **Manual spot-check for drift**
   - Input:
     - Small set of code/config files
     - Corresponding doc excerpts (e.g., README sections)
   - Output:
     - A drift report highlighting potential mismatches.

2. **Evidence that drift checks occurred**
   - Each run appends an evidence entry:
     - When the check was run
     - What scope was checked
     - How many drift items were detected and their severity.

---

## 3. Inputs and Outputs

### 3.1 Source Snippets (Input)

For the first slice, we support:

- **Code/config snippets** as file paths or text files:
  - Could be:
    - API route definitions
    - Feature flag/config files
    - Simple constants or schemas
- For simplicity:
  - Limit the scope to a small subset (specified by user).

Example (YAML-ish “source selection” config):

```yaml
scope_id: "notifications-service-endpoints"
code_paths:
  - "src/api/notifications.ts"
config_paths:
  - "config/notifications.yaml"
```

### 3.2 Documentation Excerpts (Input)

Docs can be:

- Markdown or text files, or
- Extracted sections of a larger doc

Example:

```yaml
doc_paths:
  - "docs/notifications-api.md"
  - "README.md"
```

A simple wrapper config file can reference both code/config and doc files.

### 3.3 Drift Check Definition (Input)

For the first slice, a minimal JSON/YAML structure can describe what to focus on, e.g.:

- `focus`:
  - `endpoints` (e.g., HTTP methods/paths)
  - `flags` (e.g., feature flags/config values)
- `severity_rules` (optional) to label differences.

Example:

```yaml
focus: "endpoints"
```

or:

```yaml
focus: "flags"
```

### 3.4 Drift Report (Output)

The drift report should contain:

- Summary:
  - Scope identifier
  - Number of suspected drift items
  - Overall severity label (e.g., none, low, moderate, high)
- Items (each may include):
  - `id` (short identifier)
  - `description` (human-readable mismatch summary)
  - `doc_location` (file + line or section label if available)
  - `source_location` (file + line or snippet label if available)
  - `severity` (`minor`, `moderate`, `major`)

Example (JSON-ish):

```json
{
  "scope_id": "notifications-service-endpoints",
  "summary": {
    "total_items": 2,
    "overall_severity": "moderate"
  },
  "items": [
    {
      "id": "d1",
      "description": "Doc mentions endpoint POST /v1/notify but code exposes POST /v2/notify.",
      "doc_location": "docs/notifications-api.md#endpoints",
      "source_location": "src/api/notifications.ts",
      "severity": "major"
    },
    {
      "id": "d2",
      "description": "Doc lists 'email' and 'sms' channels; code supports 'push' as well.",
      "doc_location": "docs/notifications-api.md#channels",
      "source_location": "src/api/notifications.ts",
      "severity": "minor"
    }
  ]
}
```

The report may be returned as JSON (for programmatic use) and optionally formatted as Markdown/text for CLI display.

### 3.5 Evidence Log (Output)

Evidence entries can be stored in JSONL or CSV, containing:

- `timestamp`
- `scope_id`
- `total_items`
- `overall_severity`
- Optional `note`

Example JSONL:

```json
{"timestamp":"2025-01-09T14:22:00Z","scope_id":"notifications-service-endpoints","total_items":2,"overall_severity":"moderate","note":"spot-check before release"}
```

---

## 4. Scope

In scope for the first slice:

- A CLI or simple HTTP endpoint that:
  - Accepts a “scope” config (which files to compare and what to focus on)
  - Loads code/config and docs as text
  - Uses simple differencing and/or an LLM to extract structured representations (e.g., endpoint lists, flags), compare them, and detect mismatches
  - Outputs a drift report
- A simple evidence log for each run.

Out of scope for the first slice:

- Large-scale indexing of entire repositories
- Multi-language parsing for complex AST-level analysis
- Continuous integration hooks (can be added later as a wrapper)

---

## 5. Constraints

- Implemented as a small service or CLI in a common language (e.g., Node/TypeScript or Python).
- Must run locally with minimal setup.
- No employer-specific repo names, internal docs, or proprietary schemas.
- Examples (API paths, flags, configs) must be generic.

---

## 6. LLM & Heuristics (First Slice)

The first slice may combine:

- Simple heuristics:
  - For `focus: endpoints`: look for method+path patterns in code and docs, build two sets, and find differences.
  - For `focus: flags`: parse key/value pairs in config; scan doc sections for mentions.
- LLM assistance (optional): given raw snippets, ask the model to list endpoints/flags in both code and docs, compare lists, and describe mismatches. Prompts should be explicit about what to extract and how to format results (JSON), and to avoid fabrication.

---

## 7. Minimal Acceptable First Slice

This prototype is considered “working” when:

- A user can run a command or call an endpoint specifying a scope with code/config files, doc files, and a focus type (endpoints or flags).
- The tool loads files, extracts key entities, compares doc vs source, and produces a drift report with summary (total items, overall severity) and item entries.
- An evidence log entry is appended for each run with timestamp, scope identifier, total drift items, and overall severity.
- There are basic run instructions in `README.md`.

Future enhancements might include:

- Multi-focus scopes (endpoints + flags + config sections).
- CI-friendly output formats and exit codes.
- Integration with a simple web UI for browsing drift over time.
