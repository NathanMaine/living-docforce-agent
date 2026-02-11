"""Tests for report formatting."""

import json

from src.models import DriftItem, DriftReport
from src.reporter import format_json, format_markdown, report_to_dict


def _sample_report():
    return DriftReport(
        scope_id="test-scope",
        items=[
            DriftItem(
                id="d1",
                description="Doc says /v1, code says /v2.",
                doc_location="doc.md",
                source_location="code.py",
                severity="major",
            ),
            DriftItem(
                id="d2",
                description="Flag mismatch.",
                doc_location="doc.md",
                source_location="config.yaml",
                severity="minor",
            ),
        ],
    )


class TestReportToDict:
    def test_structure(self):
        d = report_to_dict(_sample_report())
        assert d["scope_id"] == "test-scope"
        assert d["summary"]["total_items"] == 2
        assert d["summary"]["overall_severity"] == "high"
        assert len(d["items"]) == 2

    def test_empty_report(self):
        d = report_to_dict(DriftReport(scope_id="empty"))
        assert d["summary"]["total_items"] == 0
        assert d["summary"]["overall_severity"] == "none"
        assert d["items"] == []


class TestFormatJson:
    def test_valid_json(self):
        output = format_json(_sample_report())
        parsed = json.loads(output)
        assert parsed["scope_id"] == "test-scope"
        assert len(parsed["items"]) == 2


class TestFormatMarkdown:
    def test_contains_header(self):
        output = format_markdown(_sample_report())
        assert "# Drift Report: test-scope" in output

    def test_contains_summary(self):
        output = format_markdown(_sample_report())
        assert "Total drift items" in output
        assert "2" in output

    def test_contains_items(self):
        output = format_markdown(_sample_report())
        assert "d1" in output
        assert "d2" in output
        assert "MAJOR" in output

    def test_empty_report(self):
        output = format_markdown(DriftReport(scope_id="empty"))
        assert "No drift items detected" in output
