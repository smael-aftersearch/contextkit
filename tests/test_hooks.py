"""Tests for hook generators."""
import pytest
from pathlib import Path

from contextkit.hooks import (
    generate_pre_commit_config,
    generate_github_action,
    HOOK_CONFIG,
)


def test_generate_pre_commit_config_creates_file(tmp_path: Path):
    """Test that pre-commit config is created."""
    result = generate_pre_commit_config(tmp_path, force=False)
    assert result is True
    assert (tmp_path / ".pre-commit-config.yaml").exists()


def test_generate_pre_commit_config_skips_existing(tmp_path: Path):
    """Test that existing config is not overwritten without --force."""
    (tmp_path / ".pre-commit-config.yaml").write_text("existing")
    result = generate_pre_commit_config(tmp_path, force=False)
    assert result is False
    assert (tmp_path / ".pre-commit-config.yaml").read_text() == "existing"


def test_generate_pre_commit_config_force_overwrites(tmp_path: Path):
    """Test that --force overwrites existing config."""
    (tmp_path / ".pre-commit-config.yaml").write_text("existing")
    result = generate_pre_commit_config(tmp_path, force=True)
    assert result is True
    assert "contextkit" in (tmp_path / ".pre-commit-config.yaml").read_text()


def test_generate_github_action(tmp_path: Path):
    """Test that GitHub Action is created."""
    result = generate_github_action(tmp_path, force=False)
    assert result is True
    action_file = tmp_path / ".github" / "workflows" / "contextkit.yml"
    assert action_file.exists()
    content = action_file.read_text()
    assert "contextkit" in content
    assert "validate" in content


def test_hook_config_has_required_hooks():
    """Test that HOOK_CONFIG has all required hooks."""
    assert "contextkit-regenerate" in HOOK_CONFIG
    assert "contextkit-validate" in HOOK_CONFIG
    assert "contextkit-check" in HOOK_CONFIG