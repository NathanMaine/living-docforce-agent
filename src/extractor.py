"""Entity extraction from code/config and documentation files.

Uses simple heuristics (regex-based) to extract:
- Endpoints: HTTP method + path pairs from code and docs.
- Flags: key/value pairs from config files and doc mentions.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple


@dataclass
class Endpoint:
    """A detected HTTP endpoint."""

    method: str  # e.g. "GET", "POST", "PUT", "DELETE", "PATCH"
    path: str  # e.g. "/v2/notify"
    source_file: str = ""

    @property
    def key(self) -> str:
        return f"{self.method} {self.path}"


@dataclass
class Flag:
    """A detected feature flag or config key/value."""

    name: str
    value: Optional[str] = None
    source_file: str = ""

    @property
    def key(self) -> str:
        return self.name


# --- Endpoint extraction ---

# Matches patterns like: @app.route("/v2/notify", methods=["POST"])
_FLASK_ROUTE_RE = re.compile(
    r'@\w+\.route\(\s*["\']([^"\']+)["\']\s*,\s*methods\s*=\s*\[([^\]]+)\]',
    re.IGNORECASE,
)

# Matches patterns like: app.get("/path"), router.post("/path")
_EXPRESS_ROUTE_RE = re.compile(
    r'\.\s*(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']',
    re.IGNORECASE,
)

# Matches doc patterns like: **GET** `/v1/notify` or - GET /v1/notify
_DOC_ENDPOINT_RE = re.compile(
    r'(?:\*\*)?'           # optional bold markers
    r'(GET|POST|PUT|DELETE|PATCH)'
    r'(?:\*\*)?'           # optional bold markers
    r'\s+'
    r'[`]?(/[^\s`]+)[`]?',  # path, optionally in backticks
    re.IGNORECASE,
)


def extract_endpoints_from_code(content: str, source_file: str = "") -> List[Endpoint]:
    """Extract HTTP endpoints from source code using heuristics."""
    endpoints = []

    # Flask/Python decorators
    for match in _FLASK_ROUTE_RE.finditer(content):
        path = match.group(1)
        methods_str = match.group(2)
        for method in re.findall(r'["\'](\w+)["\']', methods_str):
            endpoints.append(Endpoint(method=method.upper(), path=path, source_file=source_file))

    # Express-style: app.get("/path")
    for match in _EXPRESS_ROUTE_RE.finditer(content):
        method = match.group(1).upper()
        path = match.group(2)
        endpoints.append(Endpoint(method=method, path=path, source_file=source_file))

    return endpoints


def extract_endpoints_from_docs(content: str, source_file: str = "") -> List[Endpoint]:
    """Extract HTTP endpoints mentioned in documentation."""
    endpoints = []
    for match in _DOC_ENDPOINT_RE.finditer(content):
        method = match.group(1).upper()
        path = match.group(2)
        # Normalize path: strip trailing punctuation and parameter placeholders
        path = re.sub(r':(\w+)', r'<\1>', path)  # :id -> <id>
        endpoints.append(Endpoint(method=method, path=path, source_file=source_file))
    return endpoints


# --- Flag extraction ---

# Matches YAML key: value lines (simple top-level or nested).
# Uses [^\S\n]* for horizontal-only whitespace to avoid crossing lines.
_YAML_KV_RE = re.compile(
    r'^[^\S\n]*(\w[\w_.-]*)[^\S\n]*:[^\S\n]+(.+?)[^\S\n]*$',
    re.MULTILINE,
)

# Matches doc table rows like: | `flag_name` | `value` | description |
_DOC_FLAG_TABLE_RE = re.compile(
    r'\|\s*`?(\w[\w_.-]*)`?\s*\|\s*`?([^|]*?)`?\s*\|',
)

# Matches inline backtick references to flag names
_DOC_FLAG_INLINE_RE = re.compile(
    r'`(\w[\w_.-]*)`',
)


def extract_flags_from_config(content: str, source_file: str = "") -> List[Flag]:
    """Extract feature flags / config key-value pairs from config files."""
    flags = []
    # Skip comment lines and section headers
    for match in _YAML_KV_RE.finditer(content):
        key = match.group(1)
        value = match.group(2).strip().strip('"').strip("'")
        # Skip structural YAML keys that are just section names
        if value in ("", "{", "[") or key in ("service", "defaults", "channels", "feature_flags"):
            continue
        flags.append(Flag(name=key, value=value, source_file=source_file))
    return flags


def extract_flags_from_docs(content: str, source_file: str = "") -> List[Flag]:
    """Extract flag references from documentation."""
    flags = []
    seen = set()

    # Try table format first
    for match in _DOC_FLAG_TABLE_RE.finditer(content):
        name = match.group(1).strip()
        value = match.group(2).strip()
        if name.lower() in ("flag", "name", "---", "------"):
            continue  # Skip table headers
        if name not in seen:
            flags.append(Flag(name=name, value=value if value else None, source_file=source_file))
            seen.add(name)

    return flags
