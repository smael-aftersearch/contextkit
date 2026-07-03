"""Tests for the share module."""
import pytest
from pathlib import Path

from contextkit.share import Sharer


def test_sharer_to_single_file(tmp_path: Path):
    """Test combining all files into one."""
    # Create some context files
    (tmp_path / ".cursorrules").write_text("## Style\n- Use black\n")
    (tmp_path / "CLAUDE.md").write_text("# Project\n\nPython app\n")

    sharer = Sharer()
    content = sharer.to_single_file(tmp_path)

    assert "## File: `.cursorrules`" in content
    assert "## File: `CLAUDE.md`" in content
    assert "Use black" in content


def test_sharer_to_markdown_summary(tmp_path: Path):
    """Test markdown summary generation."""
    (tmp_path / ".cursorrules").write_text("## Style\n- Use black\n")
    (tmp_path / "README.md").write_text("# Project\n\nSome content\n")

    sharer = Sharer()
    summary = sharer.to_markdown_summary(tmp_path)

    assert "# AI Context Summary" in summary
    assert "## Files" in summary
    assert ".cursorrules" in summary


def test_sharer_to_markdown_truncates_long_files(tmp_path: Path):
    """Test that long files are truncated in markdown summary."""
    long_content = "x" * 5000
    (tmp_path / "long.md").write_text(long_content)

    sharer = Sharer()
    summary = sharer.to_markdown_summary(tmp_path)

    # Should be truncated to ~2000 chars
    assert "truncated" in summary


def test_sharer_handles_empty_dir(tmp_path: Path):
    """Test that empty directory is handled."""
    sharer = Sharer()
    content = sharer.to_single_file(tmp_path)
    assert "# AI Context Bundle" in content


def test_sharer_share_markdown(tmp_path: Path):
    """Test sharing to markdown file."""
    (tmp_path / ".cursorrules").write_text("## Style\n- Use black\n")

    output = tmp_path / "summary.md"
    sharer = Sharer()
    sharer.share(tmp_path, target="markdown", output=output)

    assert output.exists()
    assert "Use black" in output.read_text()


def test_sharer_share_stdout(tmp_path: Path, capsys):
    """Test sharing to stdout."""
    (tmp_path / ".cursorrules").write_text("## Style\n- Use black\n")

    sharer = Sharer()
    sharer.share(tmp_path, target="stdout")

    captured = capsys.readouterr()
    assert "Use black" in captured.out


def test_sharer_share_unknown_target(tmp_path: Path):
    """Test that unknown target is handled."""
    sharer = Sharer()
    # Should not raise, just print error
    sharer.share(tmp_path, target="unknown_target")