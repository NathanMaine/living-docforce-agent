"""Tests for entity extraction from code and docs."""

import os

from src.extractor import (
    extract_endpoints_from_code,
    extract_endpoints_from_docs,
    extract_flags_from_config,
    extract_flags_from_docs,
)
from src.loader import read_file


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")


class TestEndpointExtractionFromCode:
    def test_flask_routes(self):
        content = read_file("fixtures/code/notifications.py", os.path.join(FIXTURES_DIR, ".."))
        endpoints = extract_endpoints_from_code(content, source_file="notifications.py")
        keys = {ep.key for ep in endpoints}
        assert "POST /v2/notify" in keys
        assert "GET /v2/notify/<notification_id>" in keys
        assert "DELETE /v2/notify/<notification_id>" in keys
        assert "GET /v2/channels" in keys

    def test_express_routes(self):
        code = '''
        app.get("/api/users")
        router.post("/api/orders")
        app.delete("/api/orders/:id")
        '''
        endpoints = extract_endpoints_from_code(code)
        keys = {ep.key for ep in endpoints}
        assert "GET /api/users" in keys
        assert "POST /api/orders" in keys
        assert "DELETE /api/orders/:id" in keys

    def test_no_endpoints(self):
        code = "x = 1 + 2\nprint(x)"
        endpoints = extract_endpoints_from_code(code)
        assert endpoints == []


class TestEndpointExtractionFromDocs:
    def test_doc_endpoints(self):
        content = read_file("fixtures/docs/notifications-api.md", os.path.join(FIXTURES_DIR, ".."))
        endpoints = extract_endpoints_from_docs(content, source_file="notifications-api.md")
        keys = {ep.key for ep in endpoints}
        assert "POST /v1/notify" in keys
        assert "GET /v1/notify/<id>" in keys
        assert "GET /v1/channels" in keys

    def test_various_formats(self):
        doc = """
        - **GET** `/api/health`
        - POST /api/data
        - **DELETE** `/api/items/:id`
        """
        endpoints = extract_endpoints_from_docs(doc)
        keys = {ep.key for ep in endpoints}
        assert "GET /api/health" in keys
        assert "POST /api/data" in keys
        assert "DELETE /api/items/<id>" in keys

    def test_no_endpoints(self):
        doc = "This is a plain document with no endpoints."
        endpoints = extract_endpoints_from_docs(doc)
        assert endpoints == []


class TestFlagExtractionFromConfig:
    def test_config_flags(self):
        content = read_file("fixtures/config/flags.yaml", os.path.join(FIXTURES_DIR, ".."))
        flags = extract_flags_from_config(content, source_file="flags.yaml")
        names = {f.name for f in flags}
        assert "enable_dark_mode" in names
        assert "enable_export_csv" in names
        assert "enable_notifications" in names
        assert "max_upload_size_mb" in names
        assert "default_page_size" in names
        assert "enable_beta_dashboard" in names

    def test_values_parsed(self):
        content = read_file("fixtures/config/flags.yaml", os.path.join(FIXTURES_DIR, ".."))
        flags = extract_flags_from_config(content, source_file="flags.yaml")
        flag_map = {f.name: f.value for f in flags}
        assert flag_map["enable_dark_mode"] == "true"
        assert flag_map["max_upload_size_mb"] == "50"

    def test_empty_config(self):
        flags = extract_flags_from_config("")
        assert flags == []


class TestFlagExtractionFromDocs:
    def test_doc_flags_table(self):
        content = read_file("fixtures/docs/flags.md", os.path.join(FIXTURES_DIR, ".."))
        flags = extract_flags_from_docs(content, source_file="flags.md")
        names = {f.name for f in flags}
        assert "enable_dark_mode" in names
        assert "enable_export_csv" in names
        assert "enable_notifications" in names
        assert "max_upload_size_mb" in names
        assert "default_page_size" in names

    def test_doc_flags_values(self):
        content = read_file("fixtures/docs/flags.md", os.path.join(FIXTURES_DIR, ".."))
        flags = extract_flags_from_docs(content, source_file="flags.md")
        flag_map = {f.name: f.value for f in flags}
        assert flag_map["enable_dark_mode"] == "false"
        assert flag_map["max_upload_size_mb"] == "25"

    def test_empty_doc(self):
        flags = extract_flags_from_docs("No flags here.")
        assert flags == []
