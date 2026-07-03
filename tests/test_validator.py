"""Tests for the validator."""
import pytest
from pathlib import Path

from contextkit.validator import ContextValidator


def test_validator_finds_no_files(tmp_path: Path):
    """Test validator reports error when no context files found."""
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.files_checked == 0
    assert result.has_errors
    assert result.score == 0


def test_validator_validates_cursorrules(tmp_path: Path):
    """Test validation of a .cursorrules file."""
    (tmp_path / ".cursorrules").write_text("""# My project

## Project Context
This is a test project.

## Code Style
- Use black for formatting

## Architecture
- FastAPI

## Error Handling
- Use HTTPException

## Testing
- Use pytest
""")
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.files_checked == 1
    assert not result.has_errors


def test_validator_flags_short_cursorrules(tmp_path: Path):
    """Test that short .cursorrules raises warning."""
    (tmp_path / ".cursorrules").write_text("## Short file")
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.has_warnings


def test_validator_flags_missing_sections(tmp_path: Path):
    """Test that missing recommended sections are flagged."""
    (tmp_path / ".cursorrules").write_text("""# Project
Just some text without proper sections.
""")
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    # Should have info messages for missing sections
    assert any("Missing recommended section" in i.message for i in result.issues)


def test_validator_detects_placeholders(tmp_path: Path):
    """Test that TODO/FIXME/XXX are detected."""
    (tmp_path / ".cursorrules").write_text("""# Project

## Project Context
TODO: write this section

## Code Style
Use black
""")
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert any("placeholder" in i.message.lower() for i in result.issues)


def test_validator_validates_claude_md(tmp_path: Path):
    """Test validation of a CLAUDE.md file."""
    (tmp_path / "CLAUDE.md").write_text("""# Project

## Project Overview
This is a test project.

## Tech Stack
- Python

## Setup
```bash
pip install -r requirements.txt
```

## Coding Rules
- Use snake_case
""")
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.files_checked == 1


def test_validator_validates_cursor_modular(tmp_path: Path):
    """Test validation of .cursor/rules/ directory."""
    rules_dir = tmp_path / ".cursor" / "rules"
    rules_dir.mkdir(parents=True)
    (rules_dir / "00-project.md").write_text("# Project")
    (rules_dir / "02-conventions.md").write_text("# Conventions")

    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.files_checked == 2


def test_validator_score_calculation(tmp_path: Path):
    """Test that score decreases with issues."""
    (tmp_path / ".cursorrules").write_text("TODO: write this\n" * 5)
    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.score < 100


def test_validator_nonexistent_path(tmp_path: Path):
    """Test that nonexistent path gives error."""
    fake_path = tmp_path / "does-not-exist"
    validator = ContextValidator()
    result = validator.validate_path(fake_path)
    assert result.has_errors
    assert result.score == 0


def test_validator_finds_files_in_ai_context_subdir(tmp_path: Path):
    """Test that validator can find files inside .ai-context/ directory."""
    # Create files in .ai-context/ subdir
    ai_context = tmp_path / ".ai-context"
    cursor_dir = ai_context / "cursor"
    cursor_dir.mkdir(parents=True)
    (cursor_dir / ".cursorrules").write_text("""# Project

## Project Context
A test project.

## Code Style
- Use black

## Architecture
- FastAPI

## Error Handling
- Use HTTPException

## Testing
- Use pytest
""")

    validator = ContextValidator()
    result = validator.validate_path(tmp_path)
    assert result.files_checked >= 1
    assert not result.has_errors
