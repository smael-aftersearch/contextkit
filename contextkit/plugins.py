"""Plugin system for custom rules and extractors."""
from __future__ import annotations

import importlib
import importlib.util
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Protocol

import yaml

from .extractor import ExtractedRule


@dataclass
class PluginMetadata:
    """Metadata for a plugin."""
    name: str
    version: str
    description: str
    author: str = "unknown"
    min_contextkit_version: str = "0.3.0"


class RuleProvider(Protocol):
    """Protocol for plugins that provide custom rules."""

    def get_rules(self, context: Dict) -> List[ExtractedRule]:
        """Return rules based on context (codebase analysis)."""
        ...


class FormatProvider(Protocol):
    """Protocol for plugins that provide new export formats."""

    def format_name(self) -> str:
        """Name of the format (e.g., 'windsurf')."""
        ...

    def export(self, knowledge, output_dir: Path) -> List[str]:
        """Export knowledge to this format. Returns list of created files."""
        ...


@dataclass
class Plugin:
    """A loaded plugin."""
    metadata: PluginMetadata
    path: Path
    rule_provider: Optional[RuleProvider] = None
    format_provider: Optional[FormatProvider] = None
    enabled: bool = True


class PluginManager:
    """Manages loading and lifecycle of plugins."""

    def __init__(self, plugin_dir: Optional[Path] = None):
        self.plugin_dir = plugin_dir or Path(".contextkit/plugins")
        self.plugins: Dict[str, Plugin] = {}

    def discover_plugins(self) -> List[Path]:
        """Discover plugin files in the plugin directory."""
        if not self.plugin_dir.exists():
            return []

        plugins = []
        for item in self.plugin_dir.iterdir():
            if item.is_file() and item.suffix in {".py", ".yml", ".yaml"}:
                plugins.append(item)
            elif item.is_dir():
                init_file = item / "__init__.py"
                manifest = item / "plugin.yml"
                if init_file.exists() or manifest.exists():
                    plugins.append(item)
        return plugins

    def load_plugin(self, path: Path) -> Optional[Plugin]:
        """Load a single plugin from a file or directory."""
        path = Path(path)
        metadata = self._load_metadata(path)

        if metadata is None:
            return None

        plugin = Plugin(metadata=metadata, path=path)

        # If it's a Python file, import it
        if path.is_file() and path.suffix == ".py":
            try:
                spec = importlib.util.spec_from_file_location(
                    f"contextkit_plugin_{metadata.name}",
                    path,
                )
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    sys.modules[spec.name] = module
                    spec.loader.exec_module(module)

                    # Look for plugin classes
                    if hasattr(module, "RuleProvider"):
                        plugin.rule_provider = module.RuleProvider()
                    if hasattr(module, "FormatProvider"):
                        plugin.format_provider = module.FormatProvider()
            except Exception as e:
                return None

        # If it's a YAML manifest, parse rules
        elif path.is_file() and path.suffix in {".yml", ".yaml"}:
            try:
                data = yaml.safe_load(path.read_text(encoding="utf-8"))
                if data and "rules" in data:
                    # Create a YAML-based rule provider
                    plugin.rule_provider = _YAMLRuleProvider(data["rules"])
            except Exception:
                return None

        self.plugins[metadata.name] = plugin
        return plugin

    def _load_metadata(self, path: Path) -> Optional[PluginMetadata]:
        """Load plugin metadata from path or manifest."""
        # Check for manifest file
        manifest_path = None
        if path.is_dir():
            manifest_path = path / "plugin.yml"
        elif path.with_suffix(".yml").exists():
            manifest_path = path.with_suffix(".yml")

        if manifest_path and manifest_path.exists():
            try:
                data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
                return PluginMetadata(
                    name=data.get("name", path.stem),
                    version=data.get("version", "0.0.0"),
                    description=data.get("description", ""),
                    author=data.get("author", "unknown"),
                    min_contextkit_version=data.get("min_contextkit_version", "0.3.0"),
                )
            except Exception:
                pass

        # Default metadata from filename
        name = path.stem
        return PluginMetadata(
            name=name,
            version="0.0.0",
            description=f"Plugin from {path.name}",
        )

    def load_all(self) -> int:
        """Discover and load all plugins. Returns count of loaded plugins."""
        discovered = self.discover_plugins()
        loaded = 0
        for path in discovered:
            if self.load_plugin(path):
                loaded += 1
        return loaded

    def collect_rules(self, context: Dict) -> List[ExtractedRule]:
        """Collect rules from all enabled rule providers."""
        all_rules = []
        for plugin in self.plugins.values():
            if plugin.enabled and plugin.rule_provider:
                try:
                    rules = plugin.rule_provider.get_rules(context)
                    all_rules.extend(rules)
                except Exception:
                    pass
        return all_rules

    def get_format_providers(self) -> List[FormatProvider]:
        """Get all enabled format providers."""
        return [
            p.format_provider
            for p in self.plugins.values()
            if p.enabled and p.format_provider
        ]


class _YAMLRuleProvider:
    """A rule provider that reads rules from a YAML file."""

    def __init__(self, rules_data):
        self.rules_data = rules_data if isinstance(rules_data, list) else [rules_data]

    def get_rules(self, context: Dict) -> List[ExtractedRule]:
        rules = []
        for item in self.rules_data:
            if not isinstance(item, dict):
                continue

            rule_text = item.get("rule") or item.get("text")
            if not rule_text:
                continue

            rules.append(ExtractedRule(
                category=item.get("category", "general"),
                rule=rule_text,
                evidence=item.get("evidence"),
                priority=item.get("priority", 5),
            ))

        return rules


def create_plugin_template(path: Path) -> None:
    """Create a plugin template at the given path."""
    path.parent.mkdir(parents=True, exist_ok=True)

    content = """name: my-custom-rules
version: 1.0.0
description: Custom coding rules for my team
author: Your Name
min_contextkit_version: 0.3.0

rules:
  - category: naming
    rule: "Use descriptive variable names (no single letters except in lambdas)"
    priority: 6
    evidence: "Team convention"

  - category: architecture
    rule: "Keep functions under 50 lines"
    priority: 7
    evidence: "Improves readability"

  - category: style
    rule: "Always use type hints in Python functions"
    priority: 8
    evidence: "Better IDE support and documentation"
"""
    path.write_text(content, encoding="utf-8")


def create_python_plugin_template(path: Path) -> None:
    """Create a Python plugin template at the given path."""
    path.parent.mkdir(parents=True, exist_ok=True)

    content = '''"""Custom contextkit plugin."""
from typing import Dict, List
from contextkit.extractor import ExtractedRule


class RuleProvider:
    """Provides custom rules based on codebase context."""

    def get_rules(self, context: Dict) -> List[ExtractedRule]:
        rules = []

        # Example: add rules based on project size
        total_lines = context.get("total_lines", 0)

        if total_lines > 10000:
            rules.append(ExtractedRule(
                category="architecture",
                rule="For large codebases, organize by feature/vertical slice, not by layer",
                priority=7,
                evidence=f"Codebase has {total_lines:,} lines",
            ))

        # Example: add framework-specific rules
        frameworks = context.get("frameworks", [])
        if "Django" in frameworks:
            rules.append(ExtractedRule(
                category="architecture",
                rule="Use Django class-based views (CBVs) over function-based views (FBVs)",
                priority=7,
                evidence="Django framework detected",
            ))

        return rules


class FormatProvider:
    """Provides a new export format."""

    def format_name(self) -> str:
        return "my-custom-format"

    def export(self, knowledge, output_dir):
        output_dir.mkdir(parents=True, exist_ok=True)
        output_file = output_dir / "custom.md"

        content = f"# Custom format for {knowledge.project_name}\\n\\n"
        content += f"Rules: {len(knowledge.rules.all())}\\n"
        content += f"Docs: {len(knowledge.docs)}\\n"

        output_file.write_text(content)
        return [str(output_file)]
'''
    path.write_text(content, encoding="utf-8")


def print_plugin_list(plugins: Dict[str, Plugin]) -> None:
    """Print list of loaded plugins."""
    from rich.console import Console
    from rich.table import Table

    console = Console()

    if not plugins:
        console.print("[dim]No plugins loaded.[/dim]")
        console.print("[dim]Create one with: contextkit plugin create[/dim]")
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("Name", style="cyan")
    table.add_column("Version", style="magenta")
    table.add_column("Description")
    table.add_column("Enabled", justify="center")

    for plugin in plugins.values():
        status = "✅" if plugin.enabled else "❌"
        table.add_row(
            plugin.metadata.name,
            plugin.metadata.version,
            plugin.metadata.description,
            status,
        )

    console.print(table)