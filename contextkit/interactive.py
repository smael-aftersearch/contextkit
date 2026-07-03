"""Interactive prompts for contextkit."""
from __future__ import annotations

from pathlib import Path
from typing import List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm, IntPrompt, Prompt
from rich.table import Table

from .analyzer import CodebaseAnalyzer

console = Console()


def prompt_project_setup(analysis: CodebaseAnalyzer) -> dict:
    """Prompt user for project setup choices."""
    console.print()
    console.print(Panel(
        f"[bold]🛠️  contextkit Setup[/bold]\n\n"
        f"Detected project: [cyan]{analysis.project_name}[/cyan]\n"
        f"Primary language: [cyan]{analysis.primary_language or 'unknown'}[/cyan]\n"
        f"Frameworks: [cyan]{', '.join(analysis.frameworks) or 'none'}[/cyan]",
        border_style="cyan",
    ))
    console.print()

    choices = {}

    # Project name
    default_name = analysis.project_name
    project_name = Prompt.ask(
        "[cyan]Project name[/cyan]",
        default=default_name,
    )
    choices["project_name"] = project_name

    # Description
    if analysis.description:
        use_existing = Confirm.ask(
            f"Use detected description? '[dim]{analysis.description}[/dim]'",
            default=True,
        )
        if use_existing:
            choices["description"] = analysis.description
        else:
            description = Prompt.ask("[cyan]Description[/cyan]", default="")
            choices["description"] = description
    else:
        description = Prompt.ask(
            "[cyan]Project description[/cyan] (optional)",
            default="",
        )
        choices["description"] = description

    # Output directory
    output_dir = Prompt.ask(
        "[cyan]Output directory[/cyan]",
        default=".ai-context",
    )
    choices["output_dir"] = output_dir

    # Formats
    console.print()
    console.print("[cyan]Which AI tools do you want to export to?[/cyan]")
    console.print("[dim](Use comma-separated numbers, e.g., '1,2,3')[/dim]")

    formats_options = [
        ("cursor", "Cursor (.cursorrules)"),
        ("claude", "Claude Code (CLAUDE.md)"),
        ("copilot", "GitHub Copilot (copilot-instructions.md)"),
        ("continue", "Continue.dev (.continue/rules/)"),
    ]

    for i, (key, desc) in enumerate(formats_options, 1):
        console.print(f"  [bold]{i}[/bold]. {desc}")

    selected = Prompt.ask(
        "[cyan]Select formats[/cyan]",
        default="1,2,3,4",
    )

    try:
        indices = [int(x.strip()) - 1 for x in selected.split(",")]
        formats = [formats_options[i][0] for i in indices if 0 <= i < len(formats_options)]
    except (ValueError, IndexError):
        formats = ["cursor", "claude", "copilot", "continue"]

    choices["formats"] = formats
    console.print(f"[green]✓ Selected: {', '.join(formats)}[/green]")

    # LLM mode
    console.print()
    use_llm = Confirm.ask(
        "[cyan]Use LLM for deeper rule extraction?[/cyan] "
        "[dim](requires ANTHROPIC_API_KEY)[/dim]",
        default=False,
    )
    choices["use_llm"] = use_llm

    if use_llm:
        llm_model = Prompt.ask(
            "[cyan]LLM model[/cyan]",
            default="claude-sonnet-4-5",
        )
        choices["llm_model"] = llm_model

    # Ignored paths
    console.print()
    add_ignores = Confirm.ask(
        "[cyan]Add custom ignore paths?[/cyan]",
        default=False,
    )
    if add_ignores:
        ignore_input = Prompt.ask(
            "[cyan]Patterns to ignore[/cyan] [dim](comma-separated, e.g., '**/tests/**,**/docs/**')[/dim]",
            default="",
        )
        choices["ignore_paths"] = [p.strip() for p in ignore_input.split(",") if p.strip()]
    else:
        choices["ignore_paths"] = []

    # Confirm
    console.print()
    console.print(Panel(
        f"[bold]📋 Configuration Summary[/bold]\n\n"
        f"Project: [cyan]{choices.get('project_name')}[/cyan]\n"
        f"Description: [cyan]{choices.get('description', '(none)')}[/cyan]\n"
        f"Output: [cyan]{choices.get('output_dir')}/[/cyan]\n"
        f"Formats: [cyan]{', '.join(choices.get('formats', []))}[/cyan]\n"
        f"LLM mode: [cyan]{'Yes' if choices.get('use_llm') else 'No'}[/cyan]\n"
        f"Ignore patterns: [cyan]{', '.join(choices.get('ignore_paths', [])) or '(none)'}[/cyan]",
        border_style="green",
    ))

    if not Confirm.ask("\n[cyan]Proceed with this configuration?[/cyan]", default=True):
        console.print("[yellow]Setup cancelled[/yellow]")
        return {}

    return choices


def prompt_format_selection() -> List[str]:
    """Prompt user to select export formats."""
    formats_options = [
        ("cursor", "Cursor (.cursorrules)"),
        ("claude", "Claude Code (CLAUDE.md)"),
        ("copilot", "GitHub Copilot (copilot-instructions.md)"),
        ("continue", "Continue.dev (.continue/rules/)"),
    ]

    console.print("[cyan]Which formats do you want to export?[/cyan]")
    for i, (key, desc) in enumerate(formats_options, 1):
        console.print(f"  [bold]{i}[/bold]. {desc}")

    selected = Prompt.ask(
        "[cyan]Select formats[/cyan] [dim](comma-separated)[/dim]",
        default="1,2,3,4",
    )

    try:
        indices = [int(x.strip()) - 1 for x in selected.split(",")]
        return [formats_options[i][0] for i in indices if 0 <= i < len(formats_options)]
    except (ValueError, IndexError):
        return ["cursor", "claude", "copilot", "continue"]


def prompt_apply_diff(changes: List[str]) -> bool:
    """Prompt user to apply changes from a diff."""
    if not changes:
        return False

    console.print()
    console.print(f"[cyan]📝 {len(changes)} file(s) would be modified:[/cyan]")
    for change in changes[:10]:
        console.print(f"  • {change}")
    if len(changes) > 10:
        console.print(f"  [dim]... and {len(changes) - 10} more[/dim]")

    return Confirm.ask("\n[cyan]Apply these changes?[/cyan]", default=True)