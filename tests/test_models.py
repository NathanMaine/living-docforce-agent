"""Tests for data models."""

from src.models import DriftItem, DriftReport, EvidenceEntry, ScopeConfig


class TestScopeConfig:
    def test_valid_config(self):
        config = ScopeConfig(
            scope_id="test-scope",
            code_paths=["src/app.py"],
            doc_paths=["docs/api.md"],
            focus="endpoints",
        )
        assert config.validate() == []

    def test_missing_scope_id(self):
        config = ScopeConfig(scope_id="", code_paths=["a.py"], doc_paths=["b.md"])
        errors = config.validate()
        assert any("scope_id" in e for e in errors)

    def test_missing_source_paths(self):
        config = ScopeConfig(scope_id="test", code_paths=[], config_paths=[], doc_paths=["b.md"])
        errors = config.validate()
        assert any("code_path or config_path" in e for e in errors)

    def test_missing_doc_paths(self):
        config = ScopeConfig(scope_id="test", code_paths=["a.py"], doc_paths=[])
        errors = config.validate()
        assert any("doc_path" in e for e in errors)

    def test_invalid_focus(self):
        config = ScopeConfig(
            scope_id="test", code_paths=["a.py"], doc_paths=["b.md"], focus="unknown"
        )
        errors = config.validate()
        assert any("focus" in e for e in errors)

    def test_config_paths_sufficient(self):
        config = ScopeConfig(
            scope_id="test",
            code_paths=[],
            config_paths=["config.yaml"],
            doc_paths=["b.md"],
        )
        assert config.validate() == []


class TestDriftReport:
    def test_empty_report(self):
        report = DriftReport(scope_id="test")
        assert report.total_items == 0
        assert report.overall_severity == "none"

    def test_single_minor_item(self):
        report = DriftReport(
            scope_id="test",
            items=[
                DriftItem(
                    id="d1",
                    description="test",
                    doc_location="doc.md",
                    source_location="src.py",
                    severity="minor",
                )
            ],
        )
        assert report.total_items == 1
        assert report.overall_severity == "low"

    def test_mixed_severity(self):
        report = DriftReport(
            scope_id="test",
            items=[
                DriftItem(id="d1", description="a", doc_location="", source_location="", severity="minor"),
                DriftItem(id="d2", description="b", doc_location="", source_location="", severity="major"),
                DriftItem(id="d3", description="c", doc_location="", source_location="", severity="moderate"),
            ],
        )
        assert report.total_items == 3
        assert report.overall_severity == "high"

    def test_moderate_only(self):
        report = DriftReport(
            scope_id="test",
            items=[
                DriftItem(id="d1", description="a", doc_location="", source_location="", severity="moderate"),
            ],
        )
        assert report.overall_severity == "moderate"


class TestEvidenceEntry:
    def test_create_entry(self):
        entry = EvidenceEntry(
            timestamp="2025-01-09T14:22:00Z",
            scope_id="test-scope",
            total_items=2,
            overall_severity="moderate",
            note="spot check",
        )
        assert entry.timestamp == "2025-01-09T14:22:00Z"
        assert entry.scope_id == "test-scope"
        assert entry.total_items == 2
        assert entry.note == "spot check"

    def test_optional_note(self):
        entry = EvidenceEntry(
            timestamp="2025-01-09T14:22:00Z",
            scope_id="test",
            total_items=0,
            overall_severity="none",
        )
        assert entry.note is None
