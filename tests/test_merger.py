"""Tests for the merger module."""
import pytest
from pathlib import Path

from contextkit.merger import RuleMerger, MergeReport


def test_merger_detects_cursor_format(tmp_path: Path):
    """Test that .cursorrules format is detected."""
    (tmp_path / ".cursorrules").write_text("# Project\n")
    merger = RuleMerger()
    fmt = merger.detect_format(tmp_path / ".cursorrules")
    assert fmt == "cursor"


def test_merger_detects_claude_format(tmp_path: Path):
    """Test that CLAUDE.md format is detected."""
    (tmp_path / "CLAUDE.md").write_text("# Project\n")
    merger = RuleMerger()
    fmt = merger.detect_format(tmp_path / "CLAUDE.md")
    assert fmt == "claude"


def test_merger_detects_copilot_format(tmp_path: Path):
    """Test that copilot-instructions.md format is detected."""
    (tmp_path / "copilot-instructions.md").write_text("# Project\n")
    merger = RuleMerger()
    fmt = merger.detect_format(tmp_path / "copilot-instructions.md")
    assert fmt == "copilot"


def test_merger_parses_cursorrules(tmp_path: Path):
    """Test parsing rules from .cursorrules."""
    (tmp_path / ".cursorrules").write_text("""# Project

## Naming Conventions
- Use snake_case for Python functions
- Use PascalCase for classes

## Code Style
- Use black for formatting

## Architecture
- Use FastAPI for APIs
""")
    merger = RuleMerger()
    rules = merger.parse_file(tmp_path / ".cursorrules")
    assert len(rules) == 4
    # Check categories
    categories = {r.category for r in rules}
    assert "naming" in categories
    assert "style" in categories
    assert "architecture" in categories


def test_merger_parses_claude_md(tmp_path: Path):
    """Test parsing rules from CLAUDE.md."""
    (tmp_path / "CLAUDE.md").write_text("""# Project

## Coding Rules
- Always use type hints
- Use async/await for I/O
""")
    merger = RuleMerger()
    rules = merger.parse_file(tmp_path / "CLAUDE.md")
    assert len(rules) == 2


def test_merger_combines_multiple_files(tmp_path: Path):
    """Test merging rules from multiple files."""
    (tmp_path / ".cursorrules").write_text("""## Style
- Use black
""")
    (tmp_path / "CLAUDE.md").write_text("""## Style
- Use type hints
""")
    merger = RuleMerger()
    report = merger.merge([tmp_path / ".cursorrules", tmp_path / "CLAUDE.md"])
    assert report.total_sources == 2
    assert len(report.merged_rules) == 2


def test_merger_deduplicates(tmp_path: Path):
    """Test that duplicate rules are removed."""
    (tmp_path / ".cursorrules").write_text("""## Style
- Use black for formatting
- Use type hints
""")
    (tmp_path / "CLAUDE.md").write_text("""## Style
- Use black for formatting
- Use async/await
""")
    merger = RuleMerger()
    report = merger.merge(
        [tmp_path / ".cursorrules", tmp_path / "CLAUDE.md"],
        dedupe=True,
    )
    # "Use black for formatting" appears twice, should be deduped
    assert len(report.merged_rules) == 3
    assert report.duplicates_removed == 1


def test_merger_handles_missing_files(tmp_path: Path):
    """Test that missing files are skipped gracefully."""
    merger = RuleMerger()
    report = merger.merge([tmp_path / "nonexistent.md"])
    assert report.total_sources == 0


def test_merger_handles_empty_files(tmp_path: Path):
    """Test that empty files produce no rules."""
    (tmp_path / ".cursorrules").write_text("")
    merger = RuleMerger()
    rules = merger.parse_file(tmp_path / ".cursorrules")
    assert rules == []