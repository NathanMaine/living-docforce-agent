"""Tests for drift comparison logic."""

from src.comparator import compare_endpoints, compare_flags
from src.extractor import Endpoint, Flag


class TestCompareEndpoints:
    def test_version_mismatch(self):
        code = [Endpoint(method="POST", path="/v2/notify", source_file="code.py")]
        docs = [Endpoint(method="POST", path="/v1/notify", source_file="doc.md")]
        items = compare_endpoints(code, docs)
        assert len(items) >= 1
        assert any("Version mismatch" in item.description for item in items)
        assert any(item.severity == "major" for item in items)

    def test_undocumented_endpoint(self):
        code = [
            Endpoint(method="GET", path="/api/health", source_file="code.py"),
            Endpoint(method="POST", path="/api/data", source_file="code.py"),
        ]
        docs = [Endpoint(method="GET", path="/api/health", source_file="doc.md")]
        items = compare_endpoints(code, docs)
        assert len(items) == 1
        assert "not documented" in items[0].description
        assert items[0].severity == "moderate"

    def test_stale_doc_endpoint(self):
        code = [Endpoint(method="GET", path="/api/health", source_file="code.py")]
        docs = [
            Endpoint(method="GET", path="/api/health", source_file="doc.md"),
            Endpoint(method="DELETE", path="/api/legacy", source_file="doc.md"),
        ]
        items = compare_endpoints(code, docs)
        assert len(items) == 1
        assert "not found in code" in items[0].description

    def test_no_drift(self):
        code = [
            Endpoint(method="GET", path="/api/items", source_file="code.py"),
            Endpoint(method="POST", path="/api/items", source_file="code.py"),
        ]
        docs = [
            Endpoint(method="GET", path="/api/items", source_file="doc.md"),
            Endpoint(method="POST", path="/api/items", source_file="doc.md"),
        ]
        items = compare_endpoints(code, docs)
        assert len(items) == 0

    def test_param_normalization(self):
        code = [Endpoint(method="GET", path="/api/items/<item_id>", source_file="code.py")]
        docs = [Endpoint(method="GET", path="/api/items/<id>", source_file="doc.md")]
        items = compare_endpoints(code, docs)
        assert len(items) == 0


class TestCompareFlags:
    def test_value_mismatch(self):
        config = [Flag(name="enable_dark_mode", value="true", source_file="config.yaml")]
        docs = [Flag(name="enable_dark_mode", value="false", source_file="doc.md")]
        items = compare_flags(config, docs)
        assert len(items) == 1
        assert "true" in items[0].description and "false" in items[0].description
        assert items[0].severity == "moderate"

    def test_undocumented_flag(self):
        config = [
            Flag(name="feature_a", value="true", source_file="config.yaml"),
            Flag(name="feature_b", value="false", source_file="config.yaml"),
        ]
        docs = [Flag(name="feature_a", value="true", source_file="doc.md")]
        items = compare_flags(config, docs)
        assert len(items) == 1
        assert "not documented" in items[0].description

    def test_stale_doc_flag(self):
        config = [Flag(name="feature_a", value="true", source_file="config.yaml")]
        docs = [
            Flag(name="feature_a", value="true", source_file="doc.md"),
            Flag(name="old_feature", value="off", source_file="doc.md"),
        ]
        items = compare_flags(config, docs)
        assert len(items) == 1
        assert "not found in config" in items[0].description

    def test_no_drift(self):
        config = [
            Flag(name="x", value="1", source_file="c.yaml"),
            Flag(name="y", value="true", source_file="c.yaml"),
        ]
        docs = [
            Flag(name="x", value="1", source_file="d.md"),
            Flag(name="y", value="true", source_file="d.md"),
        ]
        items = compare_flags(config, docs)
        assert len(items) == 0

    def test_case_insensitive_values(self):
        config = [Flag(name="flag", value="True", source_file="c.yaml")]
        docs = [Flag(name="flag", value="true", source_file="d.md")]
        items = compare_flags(config, docs)
        assert len(items) == 0
