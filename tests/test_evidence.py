"""Tests for evidence logging."""

import json
import os
import tempfile

from src.evidence import append_evidence, build_evidence_entry, entry_to_json
from src.models import DriftItem, DriftReport, EvidenceEntry


class TestBuildEvidenceEntry:
    def test_from_report(self):
        report = DriftReport(
            scope_id="test-scope",
            items=[
                DriftItem(id="d1", description="x", doc_location="", source_location="", severity="major"),
            ],
        )
        entry = build_evidence_entry(report, "2025-01-09T12:00:00Z")
        assert entry.scope_id == "test-scope"
        assert entry.total_items == 1
        assert entry.overall_severity == "high"
        assert entry.note is None

    def test_with_note(self):
        report = DriftReport(scope_id="test")
        entry = build_evidence_entry(report, "2025-01-09T12:00:00Z", note="pre-release check")
        assert entry.note == "pre-release check"


class TestEntryToJson:
    def test_serialization(self):
        entry = EvidenceEntry(
            timestamp="2025-01-09T12:00:00Z",
            scope_id="test",
            total_items=3,
            overall_severity="moderate",
        )
        line = entry_to_json(entry)
        parsed = json.loads(line)
        assert parsed["scope_id"] == "test"
        assert parsed["total_items"] == 3
        assert "note" not in parsed

    def test_with_note(self):
        entry = EvidenceEntry(
            timestamp="2025-01-09T12:00:00Z",
            scope_id="test",
            total_items=0,
            overall_severity="none",
            note="test note",
        )
        line = entry_to_json(entry)
        parsed = json.loads(line)
        assert parsed["note"] == "test note"


class TestAppendEvidence:
    def test_append_creates_file(self):
        entry = EvidenceEntry(
            timestamp="2025-01-09T12:00:00Z",
            scope_id="test",
            total_items=1,
            overall_severity="low",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "evidence.jsonl")
            append_evidence(entry, log_path)
            assert os.path.exists(log_path)
            with open(log_path) as f:
                lines = f.readlines()
            assert len(lines) == 1
            parsed = json.loads(lines[0])
            assert parsed["scope_id"] == "test"

    def test_append_multiple(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "evidence.jsonl")
            for i in range(3):
                entry = EvidenceEntry(
                    timestamp=f"2025-01-0{i+1}T00:00:00Z",
                    scope_id=f"scope-{i}",
                    total_items=i,
                    overall_severity="none",
                )
                append_evidence(entry, log_path)

            with open(log_path) as f:
                lines = f.readlines()
            assert len(lines) == 3

    def test_creates_parent_dirs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "subdir", "deep", "evidence.jsonl")
            entry = EvidenceEntry(
                timestamp="2025-01-09T12:00:00Z",
                scope_id="test",
                total_items=0,
                overall_severity="none",
            )
            append_evidence(entry, log_path)
            assert os.path.exists(log_path)
