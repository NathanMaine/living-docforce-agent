"""Drift comparison logic: compare extracted entities from code vs docs.

Produces DriftItem instances for each detected mismatch.
"""

import re
from typing import Dict, List, Set, Tuple

from src.extractor import Endpoint, Flag
from src.models import DriftItem


def _normalize_path(path: str) -> str:
    """Normalize an endpoint path for comparison.

    Replaces named parameters like <id>, :id, {id} with a uniform placeholder.
    """
    path = re.sub(r'<\w+>', '<param>', path)
    path = re.sub(r':\w+', '<param>', path)
    path = re.sub(r'\{\w+\}', '<param>', path)
    return path.rstrip('/')


def _path_base(path: str) -> str:
    """Extract the base path without version prefix for loose matching."""
    return re.sub(r'^/v\d+', '', path)


def compare_endpoints(
    code_endpoints: List[Endpoint],
    doc_endpoints: List[Endpoint],
) -> List[DriftItem]:
    """Compare endpoints found in code vs documentation.

    Detects:
    - Endpoints in code but not in docs (undocumented).
    - Endpoints in docs but not in code (stale docs).
    - Version mismatches (same base path, different version).

    Returns:
        List of DriftItem instances.
    """
    items = []
    item_counter = 0

    # Build lookup sets using normalized paths
    code_set: Dict[str, Endpoint] = {}
    for ep in code_endpoints:
        key = f"{ep.method} {_normalize_path(ep.path)}"
        code_set[key] = ep

    doc_set: Dict[str, Endpoint] = {}
    for ep in doc_endpoints:
        key = f"{ep.method} {_normalize_path(ep.path)}"
        doc_set[key] = ep

    code_keys = set(code_set.keys())
    doc_keys = set(doc_set.keys())

    # Endpoints in code but not in docs
    for key in code_keys - doc_keys:
        ep = code_set[key]
        # Check for version mismatch
        base = f"{ep.method} {_normalize_path(_path_base(ep.path))}"
        version_match = None
        for dk in doc_keys:
            dep = doc_set[dk]
            doc_base = f"{dep.method} {_normalize_path(_path_base(dep.path))}"
            if base == doc_base:
                version_match = dep
                break

        item_counter += 1
        if version_match:
            items.append(DriftItem(
                id=f"d{item_counter}",
                description=(
                    f"Version mismatch: doc mentions {version_match.method} {version_match.path} "
                    f"but code exposes {ep.method} {ep.path}."
                ),
                doc_location=version_match.source_file,
                source_location=ep.source_file,
                severity="major",
            ))
        else:
            items.append(DriftItem(
                id=f"d{item_counter}",
                description=f"Endpoint {ep.method} {ep.path} found in code but not documented.",
                doc_location="(not found in docs)",
                source_location=ep.source_file,
                severity="moderate",
            ))

    # Endpoints in docs but not in code (and not already caught by version mismatch)
    matched_doc_keys = set()
    for item in items:
        if "Version mismatch" in item.description:
            # Extract the doc endpoint from the description
            for dk in doc_keys:
                dep = doc_set[dk]
                if f"{dep.method} {dep.path}" in item.description:
                    matched_doc_keys.add(dk)

    for key in doc_keys - code_keys:
        if key in matched_doc_keys:
            continue
        ep = doc_set[key]
        # Check if it was already handled as a version mismatch
        base = f"{ep.method} {_normalize_path(_path_base(ep.path))}"
        already_matched = False
        for ck in code_keys:
            cep = code_set[ck]
            code_base = f"{cep.method} {_normalize_path(_path_base(cep.path))}"
            if base == code_base:
                already_matched = True
                break

        if already_matched:
            continue

        item_counter += 1
        items.append(DriftItem(
            id=f"d{item_counter}",
            description=f"Endpoint {ep.method} {ep.path} documented but not found in code.",
            doc_location=ep.source_file,
            source_location="(not found in code)",
            severity="moderate",
        ))

    return items


def compare_flags(
    config_flags: List[Flag],
    doc_flags: List[Flag],
) -> List[DriftItem]:
    """Compare flags found in config vs documentation.

    Detects:
    - Flags in config but not in docs (undocumented).
    - Flags in docs but not in config (stale docs).
    - Value mismatches (same flag, different default value).

    Returns:
        List of DriftItem instances.
    """
    items = []
    item_counter = 0

    config_map: Dict[str, Flag] = {f.name: f for f in config_flags}
    doc_map: Dict[str, Flag] = {f.name: f for f in doc_flags}

    config_names = set(config_map.keys())
    doc_names = set(doc_map.keys())

    # Flags in both -- check for value mismatches
    for name in config_names & doc_names:
        cf = config_map[name]
        df = doc_map[name]
        if df.value is not None and cf.value is not None:
            if str(cf.value).lower() != str(df.value).lower():
                item_counter += 1
                items.append(DriftItem(
                    id=f"d{item_counter}",
                    description=(
                        f"Flag '{name}' has value '{cf.value}' in config "
                        f"but doc says '{df.value}'."
                    ),
                    doc_location=df.source_file,
                    source_location=cf.source_file,
                    severity="moderate",
                ))

    # Flags in config but not in docs
    for name in sorted(config_names - doc_names):
        cf = config_map[name]
        item_counter += 1
        items.append(DriftItem(
            id=f"d{item_counter}",
            description=f"Flag '{name}' (value: {cf.value}) found in config but not documented.",
            doc_location="(not found in docs)",
            source_location=cf.source_file,
            severity="minor",
        ))

    # Flags in docs but not in config
    for name in sorted(doc_names - config_names):
        df = doc_map[name]
        item_counter += 1
        items.append(DriftItem(
            id=f"d{item_counter}",
            description=f"Flag '{name}' documented but not found in config.",
            doc_location=df.source_file,
            source_location="(not found in config)",
            severity="minor",
        ))

    return items
