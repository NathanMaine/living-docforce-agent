"""Data models for the Documentation Drift Monitor."""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class ScopeConfig:
    """Defines the scope of a drift check: which files and what focus area."""

    scope_id: str
    code_paths: List[str] = field(default_factory=list)
    config_paths: List[str] = field(default_factory=list)
    doc_paths: List[str] = field(default_factory=list)
    focus: str = "endpoints"  # "endpoints" or "flags"

    def validate(self) -> List[str]:
        """Return a list of validation errors (empty if valid)."""
        errors = []
        if not self.scope_id:
            errors.append("scope_id is required")
        if not self.code_paths and not self.config_paths:
            errors.append("at least one code_path or config_path is required")
        if not self.doc_paths:
            errors.append("at least one doc_path is required")
        if self.focus not in ("endpoints", "flags"):
            errors.append(f"focus must be 'endpoints' or 'flags', got '{self.focus}'")
        return errors


@dataclass
class DriftItem:
    """A single suspected drift between documentation and implementation."""

    id: str
    description: str
    doc_location: str
    source_location: str
    severity: str  # "minor", "moderate", "major"


@dataclass
class DriftReport:
    """The full drift report for a scope check."""

    scope_id: str
    items: List[DriftItem] = field(default_factory=list)

    @property
    def total_items(self) -> int:
        return len(self.items)

    @property
    def overall_severity(self) -> str:
        """Compute worst-case severity across all items."""
        if not self.items:
            return "none"
        severity_rank = {"minor": 1, "moderate": 2, "major": 3}
        max_rank = max(severity_rank.get(item.severity, 0) for item in self.items)
        rank_to_label = {0: "none", 1: "low", 2: "moderate", 3: "high"}
        return rank_to_label.get(max_rank, "none")


@dataclass
class EvidenceEntry:
    """A log entry recording that a drift check was performed."""

    timestamp: str
    scope_id: str
    total_items: int
    overall_severity: str
    note: Optional[str] = None
