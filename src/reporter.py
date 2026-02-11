"""Report formatting for drift reports: JSON and Markdown output."""

import json
from dataclasses import asdict
from typing import Any, Dict

from src.models import DriftReport


def report_to_dict(report: DriftReport) -> Dict[str, Any]:
    """Convert a DriftReport to a JSON-serializable dictionary."""
    return {
        "scope_id": report.scope_id,
        "summary": {
            "total_items": report.total_items,
            "overall_severity": report.overall_severity,
        },
        "items": [
            {
                "id": item.id,
                "description": item.description,
                "doc_location": item.doc_location,
                "source_location": item.source_location,
                "severity": item.severity,
            }
            for item in report.items
        ],
    }


def format_json(report: DriftReport, indent: int = 2) -> str:
    """Format a DriftReport as a JSON string."""
    return json.dumps(report_to_dict(report), indent=indent)


def format_markdown(report: DriftReport) -> str:
    """Format a DriftReport as a Markdown string."""
    lines = []
    lines.append(f"# Drift Report: {report.scope_id}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **Total drift items:** {report.total_items}")
    lines.append(f"- **Overall severity:** {report.overall_severity}")
    lines.append("")

    if not report.items:
        lines.append("No drift items detected.")
    else:
        lines.append("## Drift Items")
        lines.append("")
        for item in report.items:
            severity_badge = {
                "minor": "minor",
                "moderate": "MODERATE",
                "major": "**MAJOR**",
            }.get(item.severity, item.severity)

            lines.append(f"### {item.id} [{severity_badge}]")
            lines.append("")
            lines.append(f"{item.description}")
            lines.append("")
            lines.append(f"- **Doc location:** {item.doc_location}")
            lines.append(f"- **Source location:** {item.source_location}")
            lines.append("")

    return "\n".join(lines)
