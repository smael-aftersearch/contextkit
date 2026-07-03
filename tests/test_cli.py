"""Integration tests for the CLI."""
import pytest
from pathlib import Path
from typer.testing import CliRunner

from contextkit.cli import app


runner = CliRunner()


def test_cli_help():
    """Test that --help works."""
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Generate AI context" in result.output


def test_cli_init_creates_files(fastapi_sample: Path, tmp_path: Path):
    """Test that `contextkit init` creates output files."""
    output = tmp_path / "output"
    result = runner.invoke(app, ["init", str(fastapi_sample), "-o", str(output), "--no-llm"])

    assert result.exit_code == 0
    assert output.exists()
    assert (output / "cursor").exists()
    assert (output / "claude").exists()


def test_cli_analyze(fastapi_sample: Path):
    """Test that `contextkit analyze` works."""
    result = runner.invoke(app, ["analyze", str(fastapi_sample)])

    assert result.exit_code == 0
    # Should mention the project name or Python
    assert "Python" in result.output or "fastapi-app" in result.output


def test_cli_estimate(fastapi_sample: Path):
    """Test that `contextkit estimate` works."""
    result = runner.invoke(app, ["estimate", str(fastapi_sample), "--no-llm"])

    assert result.exit_code == 0
    # Should show token statistics
    assert "tokens" in result.output.lower()


def test_cli_init_with_specific_formats(fastapi_sample: Path, tmp_path: Path):
    """Test that --formats option works."""
    output = tmp_path / "output"
    result = runner.invoke(app, [
        "init", str(fastapi_sample),
        "-o", str(output),
        "--formats", "claude,cursor",
        "--no-llm"
    ])

    assert result.exit_code == 0
    assert (output / "claude").exists()
    assert (output / "cursor").exists()
    # Should NOT have copilot or continue
    assert not (output / "copilot").exists()
    assert not (output / "continue").exists()
