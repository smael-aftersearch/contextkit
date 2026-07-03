"""Tests for the codebase analyzer."""
import pytest
from pathlib import Path

from contextkit.analyzer import CodebaseAnalyzer


def test_analyzer_detects_python(fastapi_sample: Path):
    """Test that Python is detected as primary language."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert "Python" in analysis.languages
    assert analysis.primary_language == "Python"


def test_analyzer_detects_frameworks(fastapi_sample: Path):
    """Test that FastAPI, Pydantic, SQLAlchemy are detected."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert "FastAPI" in analysis.frameworks
    assert "Pydantic" in analysis.frameworks
    assert "SQLAlchemy" in analysis.frameworks


def test_analyzer_detects_test_dir(fastapi_sample: Path):
    """Test that test directory is detected."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert analysis.has_tests is True


def test_analyzer_detects_formatter(fastapi_sample: Path):
    """Test that Black formatter is detected."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert "Black" in analysis.format_configs


def test_analyzer_detects_typescript(nextjs_sample: Path):
    """Test that TypeScript is detected."""
    analyzer = CodebaseAnalyzer(nextjs_sample)
    analysis = analyzer.analyze()

    assert "TypeScript" in analysis.languages
    assert analysis.primary_language == "TypeScript"


def test_analyzer_detects_nextjs(nextjs_sample: Path):
    """Test that Next.js is detected."""
    analyzer = CodebaseAnalyzer(nextjs_sample)
    analysis = analyzer.analyze()

    assert "Next.js" in analysis.frameworks


def test_analyzer_detects_go(go_sample: Path):
    """Test that Go is detected."""
    analyzer = CodebaseAnalyzer(go_sample)
    analysis = analyzer.analyze()

    assert "Go" in analysis.languages
    assert analysis.primary_language == "Go"


def test_analyzer_detects_gin(go_sample: Path):
    """Test that Gin framework is detected."""
    analyzer = CodebaseAnalyzer(go_sample)
    analysis = analyzer.analyze()

    assert "Gin" in analysis.frameworks


def test_analyzer_counts_files(fastapi_sample: Path):
    """Test that file count is correct."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    # 2 Python files: app/main.py and tests/test_main.py
    assert analysis.total_source_files == 2
    assert analysis.total_files >= 2


def test_analyzer_extracts_description(fastapi_sample: Path):
    """Test that description is extracted from pyproject.toml."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert analysis.description is not None
    assert "test FastAPI" in analysis.description


def test_analyzer_handles_nonexistent_path(tmp_path: Path):
    """Test that missing path raises error."""
    analyzer = CodebaseAnalyzer(tmp_path / "does-not-exist")
    with pytest.raises(FileNotFoundError):
        analyzer.analyze()


def test_analyzer_finds_entry_point(fastapi_sample: Path):
    """Test that entry points are detected."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert any("main.py" in f for f in analysis.entry_points)
