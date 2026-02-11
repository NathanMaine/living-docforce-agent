"""Evidence logging: append-only JSONL log of drift check runs."""

import json
from dataclasses import asdict
from pathlib import Path

from src.models import DriftReport, EvidenceEntry


def build_evidence_entry(
    report: DriftReport,
    timestamp: str,
    note: str = "",
) -> EvidenceEntry:
    """Build an EvidenceEntry from a DriftReport.

    Args:
        report: The drift report to summarize.
        timestamp: ISO 8601 timestamp string.
        note: Optional note for this run.

    Returns:
        An EvidenceEntry instance.
    """
    return EvidenceEntry(
        timestamp=timestamp,
        scope_id=report.scope_id,
        total_items=report.total_items,
        overall_severity=report.overall_severity,
        note=note if note else None,
    )


def entry_to_json(entry: EvidenceEntry) -> str:
    """Serialize an EvidenceEntry to a JSON string (single line)."""
    data = {
        "timestamp": entry.timestamp,
        "scope_id": entry.scope_id,
        "total_items": entry.total_items,
        "overall_severity": entry.overall_severity,
    }
    if entry.note:
        data["note"] = entry.note
    return json.dumps(data, separators=(",", ":"))


def append_evidence(entry: EvidenceEntry, log_path: str) -> None:
    """Append an evidence entry to a JSONL log file.

    Creates the file (and parent directories) if it does not exist.

    Args:
        entry: The evidence entry to append.
        log_path: Path to the JSONL log file.
    """
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(entry_to_json(entry) + "\n")
