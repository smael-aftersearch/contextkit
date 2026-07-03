"""Generate pre-commit hooks for contextkit."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from rich.console import Console

console = Console()


HOOK_CONFIG = """# contextkit pre-commit hook
# Install: pre-commit install
# See: https://pre-commit.com
repos:
  - repo: local
    hooks:
      # Regenerate context files when source changes
      - id: contextkit-regenerate
        name: contextkit regenerate
        description: Regenerate AI context files when source files change
        entry: contextkit init .
        language: system
        pass_filenames: false
        always_run: true
        stages: [pre-commit]

      # Validate context files
      - id: contextkit-validate
        name: contextkit validate
        description: Validate AI context files
        entry: contextkit validate .
        language: system
        pass_filenames: false
        always_run: true
        stages: [pre-commit]

      # Check that context files are up to date (fail if diff exists)
      - id: contextkit-check
        name: contextkit check
        description: Check if AI context is out of date
        entry: bash -c 'contextkit diff .ai-context --save > /dev/null && git diff --exit-code .ai-context || (echo "⚠️ AI context is out of date. Run: contextkit init ."; exit 1)'
        language: system
        pass_filenames: false
        always_run: true
        stages: [pre-commit]
"""


SIMPLE_HOOK = """#!/bin/sh
# contextkit simple pre-commit hook
# Regenerate AI context files if outdated

if command -v contextkit >/dev/null 2>&1; then
    contextkit init . --no-llm > /dev/null 2>&1
    # Add any newly created files
    git add .ai-context/ 2>/dev/null || true
fi
"""


def generate_pre_commit_config(path: Path, force: bool = False) -> bool:
    """Generate a .pre-commit-config.yaml file."""
    target = path / ".pre-commit-config.yaml"

    if target.exists() and not force:
        console.print(f"[yellow]⚠️  {target} already exists. Use --force to overwrite.[/yellow]")
        return False

    target.write_text(HOOK_CONFIG, encoding="utf-8")
    console.print(f"[green]✅ Created {target}[/green]")
    console.print("[dim]Install with: pip install pre-commit && pre-commit install[/dim]")
    return True


def generate_simple_hook(path: Path, force: bool = False) -> bool:
    """Generate a simple pre-commit hook script."""
    hooks_dir = path / ".git" / "hooks"
    if not hooks_dir.exists():
        console.print("[red]❌ Not a git repository (.git/hooks not found)[/red]")
        return False

    target = hooks_dir / "pre-commit"

    if target.exists() and not force:
        console.print(f"[yellow]⚠️  {target} already exists. Use --force to overwrite.[/yellow]")
        return False

    target.write_text(SIMPLE_HOOK, encoding="utf-8")
    target.chmod(0o755)
    console.print(f"[green]✅ Created {target}[/green]")
    console.print("[dim]This hook will regenerate context files on every commit.[/dim]")
    return True


def generate_github_action(path: Path, force: bool = False) -> bool:
    """Generate a GitHub Actions workflow for contextkit."""
    workflows_dir = path / ".github" / "workflows"
    workflows_dir.mkdir(parents=True, exist_ok=True)

    target = workflows_dir / "contextkit.yml"

    if target.exists() and not force:
        console.print(f"[yellow]⚠️  {target} already exists. Use --force to overwrite.[/yellow]")
        return False

    action_content = """name: contextkit

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  validate:
    name: Validate AI Context
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install contextkit
        run: pip install contextkit

      - name: Generate context
        run: contextkit init . --no-llm

      - name: Validate
        run: contextkit validate .

      - name: Check for drift
        run: |
          if [ -n "$(git diff .ai-context/)" ]; then
            echo "❌ AI context is out of date. Please run: contextkit init ."
            git diff .ai-context/ | head -100
            exit 1
          fi
          echo "✅ AI context is up to date"
"""
    target.write_text(action_content, encoding="utf-8")
    console.print(f"[green]✅ Created {target}[/green]")
    console.print("[dim]This workflow runs on every push and PR to main.[/dim]")
    return True