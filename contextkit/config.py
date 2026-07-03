"""Configuration system for contextkit.

Supports loading config from `.contextkit.yml` (or `.contextkit.yaml`).
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

import yaml


CONFIG_FILENAMES = [".contextkit.yml", ".contextkit.yaml", "contextkit.yml", "contextkit.yaml"]


@dataclass
class ContextkitConfig:
    """Configuration for contextkit."""

    # Output settings
    output_dir: str = ".ai-context"
    formats: List[str] = field(default_factory=lambda: ["cursor", "claude", "copilot", "continue"])

    # LLM settings
    use_llm: bool = True
    llm_model: str = "claude-sonnet-4-5"
    llm_api_key: Optional[str] = None  # Defaults to ANTHROPIC_API_KEY env var

    # Project info
    project_name: Optional[str] = None
    description: Optional[str] = None

    # Ignored paths (in addition to defaults)
    ignore_paths: List[str] = field(default_factory=list)

    # Watch settings
    watch_debounce_seconds: float = 1.0
    watch_auto_apply: bool = False

    # Rule extraction
    custom_rule_patterns: List[str] = field(default_factory=list)
    excluded_rule_categories: List[str] = field(default_factory=list)

    # Per-format customization
    include_evidence: bool = False
    max_rules: Optional[int] = None

    @classmethod
    def from_dict(cls, data: dict) -> "ContextkitConfig":
        """Create config from a dict (e.g. loaded from YAML)."""
        # Filter out unknown keys
        known_fields = {f for f in cls.__dataclass_fields__}
        filtered = {k: v for k, v in data.items() if k in known_fields}
        return cls(**filtered)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "ContextkitConfig":
        """Load config from a file. If no path, searches current directory.

        Returns default config if no file found.
        """
        if path:
            return cls._load_from_file(path)

        # Search in current directory and parents
        search_dir = Path.cwd()
        for _ in range(5):  # max 5 levels up
            for filename in CONFIG_FILENAMES:
                config_file = search_dir / filename
                if config_file.exists():
                    return cls._load_from_file(config_file)
            if search_dir.parent == search_dir:
                break
            search_dir = search_dir.parent

        return cls()  # defaults

    @classmethod
    def _load_from_file(cls, path: Path) -> "ContextkitConfig":
        """Load config from a specific file."""
        try:
            content = path.read_text(encoding="utf-8")
            data = yaml.safe_load(content) or {}
            if not isinstance(data, dict):
                raise ValueError(f"Config file {path} must be a YAML mapping, got {type(data)}")
            return cls.from_dict(data)
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in {path}: {e}")
        except Exception as e:
            raise ValueError(f"Failed to load config {path}: {e}")

    def get_api_key(self) -> Optional[str]:
        """Get API key from config or environment."""
        return self.llm_api_key or os.environ.get("ANTHROPIC_API_KEY")

    def merge_cli_overrides(
        self,
        output: Optional[str] = None,
        formats: Optional[str] = None,
        no_llm: Optional[bool] = None,
        llm_model: Optional[str] = None,
        project_name: Optional[str] = None,
    ) -> "ContextkitConfig":
        """Create a new config with CLI overrides applied."""
        data = self.to_dict()

        if output is not None:
            data["output_dir"] = output
        if formats is not None:
            data["formats"] = [f.strip() for f in formats.split(",")]
        if no_llm is not None:
            data["use_llm"] = not no_llm
        if llm_model is not None:
            data["llm_model"] = llm_model
        if project_name is not None:
            data["project_name"] = project_name

        return ContextkitConfig.from_dict(data)


def create_default_config(path: Path) -> None:
    """Create a default `.contextkit.yml` file at the given path."""
    config = ContextkitConfig()
    content = """# contextkit configuration
# Documentation: https://github.com/itsurge/contextkit

# Output directory for generated context files
output_dir: .ai-context

# Formats to export (any of: cursor, claude, copilot, continue)
formats:
  - cursor
  - claude
  - copilot
  - continue

# LLM-powered rule extraction (optional, requires ANTHROPIC_API_KEY)
use_llm: true
llm_model: claude-sonnet-4-5

# Additional paths to ignore (regex patterns)
ignore_paths: []

# Watch mode settings
watch:
  debounce_seconds: 1.0
  auto_apply: false

# Custom rule patterns to look for (regex)
custom_rule_patterns: []

# Exclude specific rule categories
excluded_rule_categories: []
"""
    path.write_text(content, encoding="utf-8")
