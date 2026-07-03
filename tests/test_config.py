"""Tests for the config system."""
import pytest
from pathlib import Path

from contextkit.config import ContextkitConfig, create_default_config


def test_default_config():
    """Test default config has sensible defaults."""
    config = ContextkitConfig()
    assert config.output_dir == ".ai-context"
    assert "cursor" in config.formats
    assert config.use_llm is True
    assert config.llm_model == "claude-sonnet-4-5"


def test_config_from_dict():
    """Test creating config from dict."""
    config = ContextkitConfig.from_dict({
        "output_dir": "custom",
        "use_llm": False,
        "formats": ["claude"],
    })
    assert config.output_dir == "custom"
    assert config.use_llm is False
    assert config.formats == ["claude"]


def test_config_from_dict_filters_unknown_keys():
    """Test that unknown keys are filtered out."""
    config = ContextkitConfig.from_dict({
        "output_dir": "custom",
        "unknown_key": "should be ignored",
    })
    assert config.output_dir == "custom"
    assert not hasattr(config, "unknown_key")


def test_config_load_from_file(tmp_path: Path):
    """Test loading config from YAML file."""
    config_file = tmp_path / ".contextkit.yml"
    config_file.write_text("""
output_dir: my-context
use_llm: false
formats:
  - cursor
  - claude
""")
    config = ContextkitConfig._load_from_file(config_file)
    assert config.output_dir == "my-context"
    assert config.use_llm is False
    assert config.formats == ["cursor", "claude"]


def test_config_load_searches_parents(tmp_path: Path, monkeypatch):
    """Test that config load searches parent directories."""
    config_file = tmp_path / ".contextkit.yml"
    config_file.write_text("output_dir: parent-config\n")

    subdir = tmp_path / "subdir"
    subdir.mkdir()

    # Change to subdir and load
    monkeypatch.chdir(subdir)
    config = ContextkitConfig.load()
    assert config.output_dir == "parent-config"


def test_config_load_returns_defaults_when_not_found(monkeypatch, tmp_path: Path):
    """Test that load returns defaults if no config file found."""
    monkeypatch.chdir(tmp_path)
    config = ContextkitConfig.load()
    assert config.output_dir == ".ai-context"  # default


def test_config_merge_cli_overrides():
    """Test that CLI overrides work correctly."""
    config = ContextkitConfig()
    merged = config.merge_cli_overrides(
        output="cli-output",
        formats="cursor,claude",
        no_llm=True,
        project_name="my-project",
    )
    assert merged.output_dir == "cli-output"
    assert merged.formats == ["cursor", "claude"]
    assert merged.use_llm is False
    assert merged.project_name == "my-project"


def test_config_get_api_key_from_env(monkeypatch):
    """Test that API key can be retrieved from env."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    config = ContextkitConfig()
    assert config.get_api_key() == "test-key"


def test_config_get_api_key_from_config():
    """Test that API key from config overrides env."""
    config = ContextkitConfig(llm_api_key="config-key")
    assert config.get_api_key() == "config-key"


def test_create_default_config(tmp_path: Path):
    """Test creating a default config file."""
    config_file = tmp_path / ".contextkit.yml"
    create_default_config(config_file)
    assert config_file.exists()
    content = config_file.read_text()
    assert "output_dir" in content
    assert "formats" in content
    assert "use_llm" in content


def test_config_invalid_yaml_raises(tmp_path: Path):
    """Test that invalid YAML raises ValueError."""
    config_file = tmp_path / ".contextkit.yml"
    config_file.write_text("invalid: yaml: : :")
    with pytest.raises(ValueError, match="Invalid YAML"):
        ContextkitConfig._load_from_file(config_file)
