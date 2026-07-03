"""Tests for the plugin system."""
import pytest
from pathlib import Path

from contextkit.plugins import PluginManager, create_plugin_template


def test_plugin_manager_creates_default_dir():
    """Test that PluginManager creates a default plugin dir."""
    manager = PluginManager()
    assert manager.plugin_dir == Path(".contextkit/plugins")


def test_plugin_manager_discovers_empty_dir(tmp_path: Path):
    """Test that empty plugin dir returns no plugins."""
    manager = PluginManager(plugin_dir=tmp_path / "plugins")
    manager.plugin_dir.mkdir()
    plugins = manager.discover_plugins()
    assert plugins == []


def test_plugin_manager_discovers_yaml(tmp_path: Path):
    """Test that YAML plugins are discovered."""
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "test.yml").write_text("name: test\nversion: 1.0.0\n")

    manager = PluginManager(plugin_dir=plugins_dir)
    plugins = manager.discover_plugins()
    assert len(plugins) == 1


def test_plugin_manager_discovers_python(tmp_path: Path):
    """Test that Python plugins are discovered."""
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "test.py").write_text("# test plugin\n")

    manager = PluginManager(plugin_dir=plugins_dir)
    plugins = manager.discover_plugins()
    assert len(plugins) == 1


def test_plugin_manager_loads_yaml_plugin(tmp_path: Path):
    """Test that YAML plugins are loaded with rules."""
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "test.yml").write_text("""
name: test-plugin
version: 1.0.0
description: Test plugin

rules:
  - category: style
    rule: "Use type hints"
    priority: 8
  - category: naming
    rule: "Use descriptive names"
    priority: 7
""")
    manager = PluginManager(plugin_dir=plugins_dir)
    plugin = manager.load_plugin(plugins_dir / "test.yml")
    assert plugin is not None
    assert plugin.metadata.name == "test-plugin"
    assert plugin.rule_provider is not None

    # Check that rules can be extracted
    rules = manager.collect_rules({})
    assert len(rules) == 2


def test_create_plugin_template(tmp_path: Path):
    """Test creating a plugin template."""
    template_path = tmp_path / "my-plugin.yml"
    create_plugin_template(template_path)
    assert template_path.exists()
    content = template_path.read_text()
    assert "name:" in content
    assert "rules:" in content