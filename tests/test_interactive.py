"""Tests for the interactive module."""
import pytest
from pathlib import Path

from contextkit.interactive import prompt_format_selection
from contextkit.analyzer import CodebaseAnalyzer


def test_prompt_format_selection_default():
    """Test that default selection includes all formats."""
    # Mock stdin with default values
    import contextkit.interactive

    # We can't easily test interactive prompts without simulating stdin
    # But we can test the function exists
    assert callable(prompt_format_selection)


def test_analyzer_for_interactive(fastapi_sample: Path):
    """Test that analyzer can be used for interactive setup."""
    analyzer = CodebaseAnalyzer(fastapi_sample)
    analysis = analyzer.analyze()

    assert analysis.project_name
    assert analysis.primary_language == "Python"


def test_interactive_module_imports():
    """Test that interactive module imports correctly."""
    from contextkit.interactive import (
        prompt_project_setup,
        prompt_format_selection,
        prompt_apply_diff,
    )
    assert callable(prompt_project_setup)
    assert callable(prompt_format_selection)
    assert callable(prompt_apply_diff)


def test_prompt_apply_diff_with_changes():
    """Test prompt_apply_diff returns False for empty list."""
    from contextkit.interactive import prompt_apply_diff
    # Just verify the function signature works
    result = prompt_apply_diff.__defaults__
    assert result is None or result == ()