"""Tests for the CLI entry point."""

import json
import os
import tempfile

from click.testing import CliRunner

from src.cli import drift


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "..", "fixtures")


class TestCLI:
    def test_endpoints_json(self):
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", os.path.join(FIXTURES_DIR, "scope.yaml"),
            "--format", "json",
        ])
        assert result.exit_code == 0
        assert "notifications-service-endpoints" in result.output

    def test_endpoints_markdown(self):
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", os.path.join(FIXTURES_DIR, "scope.yaml"),
            "--format", "markdown",
        ])
        assert result.exit_code == 0
        assert "# Drift Report" in result.output

    def test_flags_scope(self):
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", os.path.join(FIXTURES_DIR, "scope_flags.yaml"),
            "--format", "json",
        ])
        assert result.exit_code == 0
        assert "feature-flags-check" in result.output

    def test_write_output_file(self):
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "report.json")
            result = runner.invoke(drift, [
                "--scope", os.path.join(FIXTURES_DIR, "scope.yaml"),
                "--out", out_path,
            ])
            assert result.exit_code == 0
            assert os.path.exists(out_path)
            with open(out_path) as f:
                parsed = json.loads(f.read())
            assert parsed["scope_id"] == "notifications-service-endpoints"

    def test_evidence_log(self):
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "evidence.jsonl")
            result = runner.invoke(drift, [
                "--scope", os.path.join(FIXTURES_DIR, "scope.yaml"),
                "--log", log_path,
            ])
            assert result.exit_code == 0
            assert os.path.exists(log_path)
            with open(log_path) as f:
                lines = f.readlines()
            assert len(lines) == 1
            parsed = json.loads(lines[0])
            assert parsed["scope_id"] == "notifications-service-endpoints"

    def test_missing_scope(self):
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", "/nonexistent/scope.yaml",
        ])
        assert result.exit_code != 0

    def test_detects_endpoint_drift(self):
        """Verify the endpoint fixture produces actual drift items."""
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", os.path.join(FIXTURES_DIR, "scope.yaml"),
            "--format", "json",
        ])
        assert result.exit_code == 0
        # Find the JSON in the output (skip the status lines)
        lines = result.output.strip().split("\n")
        json_start = None
        for i, line in enumerate(lines):
            if line.strip().startswith("{"):
                json_start = i
                break
        assert json_start is not None
        json_str = "\n".join(lines[json_start:])
        # Find where the JSON object ends
        brace_count = 0
        json_end = 0
        for i, ch in enumerate(json_str):
            if ch == "{":
                brace_count += 1
            elif ch == "}":
                brace_count -= 1
                if brace_count == 0:
                    json_end = i + 1
                    break
        parsed = json.loads(json_str[:json_end])
        assert parsed["summary"]["total_items"] > 0
        assert parsed["summary"]["overall_severity"] != "none"

    def test_detects_flag_drift(self):
        """Verify the flags fixture produces actual drift items."""
        runner = CliRunner()
        result = runner.invoke(drift, [
            "--scope", os.path.join(FIXTURES_DIR, "scope_flags.yaml"),
            "--format", "json",
        ])
        assert result.exit_code == 0
        lines = result.output.strip().split("\n")
        json_start = None
        for i, line in enumerate(lines):
            if line.strip().startswith("{"):
                json_start = i
                break
        assert json_start is not None
        json_str = "\n".join(lines[json_start:])
        brace_count = 0
        json_end = 0
        for i, ch in enumerate(json_str):
            if ch == "{":
                brace_count += 1
            elif ch == "}":
                brace_count -= 1
                if brace_count == 0:
                    json_end = i + 1
                    break
        parsed = json.loads(json_str[:json_end])
        assert parsed["summary"]["total_items"] > 0
