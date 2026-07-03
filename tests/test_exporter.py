"""Tests for the multi-format exporter."""
import pytest
from pathlib import Path

from contextkit.analyzer import CodebaseAnalyzer
from contextkit.extractor import RuleExtractor
from contextkit.generator import DocGenerator
from contextkit.aggregator import KnowledgeAggregator
from contextkit.exporter import MultiFormatExporter


@pytest.fixture
def knowledge_fastapi(fastapi_sample: Path):
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()
    extractor = RuleExtractor(analysis, use_llm=False)
    rules = extractor.extract()
    doc_gen = DocGenerator(analysis, rules)
    docs = doc_gen.generate()
    aggregator = KnowledgeAggregator(analysis, rules, docs)
    return aggregator.aggregate()


def test_exporter_creates_cursor_files(knowledge_fastapi, tmp_path: Path):
    """Test that .cursorrules is created."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["cursor"])
    files = exporter.export()

    assert any(".cursorrules" in f for f in files)


def test_exporter_creates_cursor_rules_dir(knowledge_fastapi, tmp_path: Path):
    """Test that .cursor/rules/ directory is created."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["cursor"])
    files = exporter.export()

    assert any(".cursor/rules" in f for f in files)


def test_exporter_creates_claude_md(knowledge_fastapi, tmp_path: Path):
    """Test that CLAUDE.md is created."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["claude"])
    files = exporter.export()

    assert any("CLAUDE.md" in f for f in files)


def test_exporter_creates_copilot_instructions(knowledge_fastapi, tmp_path: Path):
    """Test that copilot-instructions.md is created."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["copilot"])
    files = exporter.export()

    assert any("copilot-instructions.md" in f for f in files)


def test_exporter_creates_continue_rules(knowledge_fastapi, tmp_path: Path):
    """Test that Continue rules are created."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["continue"])
    files = exporter.export()

    assert any(".continue/rules" in f for f in files)


def test_exporter_all_formats(knowledge_fastapi, tmp_path: Path):
    """Test that all 4 formats are created together."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["cursor", "claude", "copilot", "continue"])
    files = exporter.export()

    # Should have at least 10 files (some for cursor, claude, copilot, continue)
    assert len(files) >= 10


def test_exporter_invalid_format(knowledge_fastapi, tmp_path: Path):
    """Test that invalid format raises error."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["invalid_format"])
    with pytest.raises(ValueError, match="Unsupported format"):
        exporter.export()


def test_exporter_cursorrules_content(knowledge_fastapi, tmp_path: Path):
    """Test that .cursorrules contains expected content."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["cursor"])
    exporter.export()

    cursorrules = (tmp_path / "cursor" / ".cursorrules").read_text()
    assert "##" in cursorrules  # Has markdown headers
    assert "Project Context" in cursorrules or "Tech Stack" in cursorrules or "Code Style" in cursorrules


def test_exporter_claude_md_content(knowledge_fastapi, tmp_path: Path):
    """Test that CLAUDE.md contains expected content."""
    exporter = MultiFormatExporter(knowledge_fastapi, tmp_path, ["claude"])
    exporter.export()

    claude_md = (tmp_path / "claude" / "CLAUDE.md").read_text()
    assert "##" in claude_md
    assert "Project Overview" in claude_md or "Tech Stack" in claude_md
