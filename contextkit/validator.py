"""Validate existing AI context files."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console
from rich.table import Table

console = Console()


@dataclass
class ValidationIssue:
    """A single validation issue."""
    severity: str  # 'error', 'warning', 'info'
    file: str
    line: Optional[int]
    message: str
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of validating context files."""
    files_checked: int = 0
    issues: List[ValidationIssue] = field(default_factory=list)
    score: float = 100.0  # 0-100

    @property
    def has_errors(self) -> bool:
        return any(i.severity == "error" for i in self.issues)

    @property
    def has_warnings(self) -> bool:
        return any(i.severity == "warning" for i in self.issues)


class ContextValidator:
    """Validates existing AI context files."""

    # Minimum recommended sizes (in characters)
    MIN_RULES_LENGTH = 200
    MIN_CONTEXT_LENGTH = 500

    # Required sections in a good .cursorrules
    RECOMMENDED_CURSOR_SECTIONS = [
        "Project Context",
        "Code Style",
        "Architecture",
        "Error Handling",
        "Testing",
    ]

    # Required sections in a good CLAUDE.md
    RECOMMENDED_CLAUDE_SECTIONS = [
        "Project Overview",
        "Tech Stack",
        "Setup",
        "Coding Rules",
    ]

    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def validate_path(self, path: Path) -> ValidationResult:
        """Validate context files at a path. Detects which tools are used."""
        result = ValidationResult()

        if not path.exists():
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(path),
                line=None,
                message=f"Path does not exist: {path}",
            ))
            result.score = 0
            return result

        # Search in both project root AND in .ai-context/ subdirectory
        search_paths = [path]
        if (path / ".ai-context").exists():
            # Search in .ai-context/cursor/, .ai-context/claude/, etc.
            ai_context = path / ".ai-context"
            for tool_dir in ai_context.iterdir():
                if tool_dir.is_dir():
                    search_paths.append(tool_dir)
            # Also search .ai-context/ itself
            search_paths.append(ai_context)

        any_found = False
        for search_path in search_paths:
            # Check for various context files
            checks = [
                (search_path / ".cursorrules", self._validate_cursor),
                (search_path / "CLAUDE.md", self._validate_claude),
                (search_path / ".github" / "copilot-instructions.md", self._validate_copilot),
                (search_path / ".continue" / "rules" / "project.md", self._validate_continue),
            ]

            for file_path, validator_fn in checks:
                if file_path.exists():
                    any_found = True
                    result.files_checked += 1
                    validator_fn(file_path, result)

            # Check for .cursor/rules/ directory
            cursor_rules_dir = search_path / ".cursor" / "rules"
            if cursor_rules_dir.exists() and cursor_rules_dir.is_dir():
                rule_files = list(cursor_rules_dir.glob("*.md"))
                if rule_files:
                    any_found = True
                    result.files_checked += len(rule_files)
                    self._validate_cursor_modular(cursor_rules_dir, rule_files, result)

        if not any_found:
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(path),
                line=None,
                message="No AI context files found",
                suggestion="Run `contextkit init .` to generate them",
            ))
            result.score = 0
        else:
            result.score = self._calculate_score(result)

        return result

    def _validate_cursor(self, file_path: Path, result: ValidationResult) -> None:
        """Validate a .cursorrules file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(file_path),
                line=None,
                message=f"Cannot read file: {e}",
            ))
            return

        # Check size
        if len(content) < self.MIN_RULES_LENGTH:
            result.issues.append(ValidationIssue(
                severity="warning",
                file=str(file_path),
                line=None,
                message=f"File is very short ({len(content)} chars). Consider adding more rules.",
            ))

        # Check for recommended sections
        for section in self.RECOMMENDED_CURSOR_SECTIONS:
            if section.lower() not in content.lower():
                result.issues.append(ValidationIssue(
                    severity="info",
                    file=str(file_path),
                    line=None,
                    message=f"Missing recommended section: '{section}'",
                    suggestion=f"Add a '{section}' section to your .cursorrules",
                ))

        # Check for placeholder content
        if re.search(r"TODO|FIXME|XXX|placeholder", content, re.IGNORECASE):
            for match in re.finditer(r"(TODO|FIXME|XXX|placeholder)", content, re.IGNORECASE):
                line_no = content[:match.start()].count("\n") + 1
                result.issues.append(ValidationIssue(
                    severity="warning",
                    file=str(file_path),
                    line=line_no,
                    message=f"Found placeholder: '{match.group()}'",
                    suggestion="Replace placeholders with actual content",
                ))

    def _validate_claude(self, file_path: Path, result: ValidationResult) -> None:
        """Validate a CLAUDE.md file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(file_path),
                line=None,
                message=f"Cannot read file: {e}",
            ))
            return

        if len(content) < self.MIN_CONTEXT_LENGTH:
            result.issues.append(ValidationIssue(
                severity="warning",
                file=str(file_path),
                line=None,
                message=f"CLAUDE.md is very short ({len(content)} chars)",
            ))

        for section in self.RECOMMENDED_CLAUDE_SECTIONS:
            if section.lower() not in content.lower():
                result.issues.append(ValidationIssue(
                    severity="info",
                    file=str(file_path),
                    line=None,
                    message=f"Missing recommended section: '{section}'",
                ))

    def _validate_copilot(self, file_path: Path, result: ValidationResult) -> None:
        """Validate a copilot-instructions.md file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(file_path),
                line=None,
                message=f"Cannot read file: {e}",
            ))
            return

        if "##" not in content:
            result.issues.append(ValidationIssue(
                severity="warning",
                file=str(file_path),
                line=None,
                message="No markdown sections found",
                suggestion="Add sections like '## Coding Guidelines'",
            ))

        if len(content) < 300:
            result.issues.append(ValidationIssue(
                severity="info",
                file=str(file_path),
                line=None,
                message="File is very short. Copilot works best with detailed instructions.",
            ))

    def _validate_continue(self, file_path: Path, result: ValidationResult) -> None:
        """Validate a Continue.dev project.md file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            result.issues.append(ValidationIssue(
                severity="error",
                file=str(file_path),
                line=None,
                message=f"Cannot read file: {e}",
            ))
            return

        if "##" not in content:
            result.issues.append(ValidationIssue(
                severity="warning",
                file=str(file_path),
                line=None,
                message="No markdown sections found",
            ))

    def _validate_cursor_modular(
        self, dir_path: Path, files: List[Path], result: ValidationResult
    ) -> None:
        """Validate the .cursor/rules/ directory."""
        if not files:
            result.issues.append(ValidationIssue(
                severity="info",
                file=str(dir_path),
                line=None,
                message="No .md files in .cursor/rules/",
            ))

        # Check for essential rule files
        names = [f.name for f in files]
        for essential in ["00-project.md", "02-conventions.md"]:
            if essential not in names:
                result.issues.append(ValidationIssue(
                    severity="info",
                    file=str(dir_path),
                    line=None,
                    message=f"Consider adding '{essential}' for better Cursor support",
                ))

    def _calculate_score(self, result: ValidationResult) -> float:
        """Calculate a quality score 0-100 based on issues."""
        score = 100.0
        for issue in result.issues:
            if issue.severity == "error":
                score -= 25
            elif issue.severity == "warning":
                score -= 10
            elif issue.severity == "info":
                score -= 2
        return max(0.0, min(100.0, score))

    def print_report(self, result: ValidationResult) -> None:
        """Print a rich report of validation results."""
        # Score with color
        if result.score >= 80:
            score_color = "green"
            score_emoji = "✅"
        elif result.score >= 50:
            score_color = "yellow"
            score_emoji = "⚠️"
        else:
            score_color = "red"
            score_emoji = "❌"

        console.print()
        console.print(f"[bold]📋 Context Validation Report[/bold]")
        console.print(f"Files checked: {result.files_checked}")
        console.print(
            f"Score: [{score_color}]{score_emoji} {result.score:.0f}/100[/{score_color}]"
        )
        console.print()

        if not result.issues:
            console.print("[green]✨ No issues found! Your context files look great.[/green]")
            return

        # Group by severity
        errors = [i for i in result.issues if i.severity == "error"]
        warnings = [i for i in result.issues if i.severity == "warning"]
        infos = [i for i in result.issues if i.severity == "info"]

        if errors:
            console.print(f"[red]❌ {len(errors)} error(s):[/red]")
            for issue in errors:
                self._print_issue(issue, "red")
            console.print()

        if warnings:
            console.print(f"[yellow]⚠️  {len(warnings)} warning(s):[/yellow]")
            for issue in warnings:
                self._print_issue(issue, "yellow")
            console.print()

        if infos:
            console.print(f"[blue]ℹ️  {len(infos)} suggestion(s):[/blue]")
            for issue in infos:
                self._print_issue(issue, "blue")
            console.print()

    def _print_issue(self, issue: ValidationIssue, color: str) -> None:
        """Print a single issue."""
        location = f"{issue.file}"
        if issue.line:
            location += f":{issue.line}"
        console.print(f"  [{color}]•[/{color}] {location}")
        console.print(f"    {issue.message}")
        if issue.suggestion:
            console.print(f"    [dim]→ {issue.suggestion}[/dim]")
