"""Merge existing rule files into a unified context."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .extractor import ExtractedRule, ExtractedRules

console = Console()


@dataclass
class MergeSource:
    """Source file for merging."""
    path: Path
    format: str  # 'cursor', 'claude', 'copilot', 'continue', 'markdown', 'unknown'
    rules: List[ExtractedRule] = field(default_factory=list)


@dataclass
class MergeReport:
    """Report of a merge operation."""
    sources: List[MergeSource] = field(default_factory=list)
    merged_rules: List[ExtractedRule] = field(default_factory=list)
    duplicates_removed: int = 0
    new_rules_added: int = 0

    @property
    def total_sources(self) -> int:
        return len(self.sources)

    @property
    def total_extracted(self) -> int:
        return sum(len(s.rules) for s in self.sources)


class RuleMerger:
    """Merges existing rule files from multiple AI tools."""

    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def detect_format(self, path: Path) -> str:
        """Detect the format of a rule file."""
        name = path.name.lower()

        if name == ".cursorrules":
            return "cursor"
        if name == "claude.md":
            return "claude"
        if "copilot-instructions" in name:
            return "copilot"
        if ".continue" in str(path) and "rules" in str(path):
            return "continue"
        if name.endswith(".mdc"):  # Cursor modular rule file
            return "cursor"
        if path.suffix in {".md", ".markdown", ".rst", ".txt"}:
            return "markdown"
        return "unknown"

    def parse_file(self, path: Path, format: Optional[str] = None) -> List[ExtractedRule]:
        """Parse rules from a file."""
        if format is None:
            format = self.detect_format(path)

        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return []

        rules: List[ExtractedRule] = []

        if format == "cursor":
            rules = self._parse_cursor(content)
        elif format == "claude":
            rules = self._parse_claude(content)
        elif format == "copilot":
            rules = self._parse_copilot(content)
        elif format == "continue":
            rules = self._parse_continue(content)
        elif format == "markdown":
            rules = self._parse_markdown(content)
        else:
            rules = self._parse_generic(content)

        # Filter out very short "rules"
        rules = [r for r in rules if len(r.rule) > 3]

        return rules

    def _parse_cursor(self, content: str) -> List[ExtractedRule]:
        """Parse .cursorrules format."""
        rules = []
        current_category = "general"

        for line in content.split("\n"):
            line = line.strip()

            # Category headers (## Naming Conventions, etc.)
            if line.startswith("## "):
                cat_name = line[3:].strip().lower()
                if "naming" in cat_name:
                    current_category = "naming"
                elif "style" in cat_name or "code style" in cat_name:
                    current_category = "style"
                elif "architect" in cat_name:
                    current_category = "architecture"
                elif "error" in cat_name:
                    current_category = "error_handling"
                elif "test" in cat_name:
                    current_category = "testing"
                elif "import" in cat_name:
                    current_category = "imports"
                elif "doc" in cat_name:
                    current_category = "documentation"
                else:
                    current_category = "general"
                continue

            # List items (rules)
            if line.startswith("- ") and len(line) > 5:
                rule_text = line[2:].strip()
                # Remove italic markers
                rule_text = re.sub(r"^_*(.*?)_*$", r"\1", rule_text)
                # Remove inline code backticks
                rule_text = re.sub(r"`([^`]+)`", r"\1", rule_text)

                if rule_text and not rule_text.startswith("Auto-generated"):
                    rules.append(ExtractedRule(
                        category=current_category,
                        rule=rule_text,
                        priority=5,
                    ))

        return rules

    def _parse_claude(self, content: str) -> List[ExtractedRule]:
        """Parse CLAUDE.md format."""
        return self._parse_cursor(content)  # Similar markdown structure

    def _parse_copilot(self, content: str) -> List[ExtractedRule]:
        """Parse GitHub Copilot instructions."""
        return self._parse_cursor(content)

    def _parse_continue(self, content: str) -> List[ExtractedRule]:
        """Parse Continue.dev rules."""
        return self._parse_cursor(content)

    def _parse_markdown(self, content: str) -> List[ExtractedRule]:
        """Generic markdown parser."""
        return self._parse_cursor(content)

    def _parse_generic(self, content: str) -> List[ExtractedRule]:
        """Best-effort generic parser."""
        rules = []
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith(("- ", "* ", "• ")) and len(line) > 10:
                rules.append(ExtractedRule(
                    category="general",
                    rule=line[2:].strip(),
                    priority=3,
                ))
        return rules

    def merge(
        self,
        sources: List[Path],
        dedupe: bool = True,
    ) -> MergeReport:
        """Merge rules from multiple files."""
        report = MergeReport()

        for source_path in sources:
            if not source_path.exists():
                continue

            format = self.detect_format(source_path)
            rules = self.parse_file(source_path, format)

            report.sources.append(MergeSource(
                path=source_path,
                format=format,
                rules=rules,
            ))

        # Combine all rules
        all_rules: List[ExtractedRule] = []
        for source in report.sources:
            all_rules.extend(source.rules)

        # Deduplicate
        if dedupe:
            unique, dup_count = _dedupe_rules(all_rules)
            report.merged_rules = unique
            report.duplicates_removed = dup_count
        else:
            report.merged_rules = all_rules

        report.new_rules_added = len(report.merged_rules)

        return report


def _dedupe_rules(rules: List[ExtractedRule]) -> tuple:
    """Remove duplicate rules. Returns (unique_rules, duplicate_count)."""
    seen_normalized: Set[str] = set()
    unique: List[ExtractedRule] = []
    duplicates = 0

    for rule in rules:
        # Normalize: lowercase, strip whitespace, remove punctuation
        normalized = re.sub(r"[^\w\s]", "", rule.rule.lower()).strip()
        # Remove common words
        normalized = re.sub(r"\b(use|the|a|an|for|to|of|in|on|with)\b", "", normalized)
        normalized = re.sub(r"\s+", " ", normalized).strip()

        if not normalized:
            continue

        if normalized in seen_normalized:
            duplicates += 1
            continue

        seen_normalized.add(normalized)
        unique.append(rule)

    # Sort by category then priority
    unique.sort(key=lambda r: (r.category, -r.priority, r.rule))

    return unique, duplicates


def print_merge_report(report: MergeReport, output_path: Optional[Path] = None) -> None:
    """Print a merge report."""
    console.print()
    console.print(Panel(
        f"[bold]🔀 Rule Merge Report[/bold]\n\n"
        f"[cyan]Sources:[/cyan] {report.total_sources}\n"
        f"[cyan]Total rules extracted:[/cyan] {report.total_extracted}\n"
        f"[green]Unique rules:[/green] {len(report.merged_rules)}\n"
        f"[yellow]Duplicates removed:[/yellow] {report.duplicates_removed}",
        title="Merge Summary",
        border_style="cyan",
    ))

    if report.sources:
        console.print()
        table = Table(show_header=True, header_style="bold")
        table.add_column("Source", style="cyan")
        table.add_column("Format", style="magenta")
        table.add_column("Rules", justify="right")

        for source in report.sources:
            rel_path = source.path
            try:
                rel_path = source.path.relative_to(Path.cwd())
            except ValueError:
                pass
            table.add_row(
                str(rel_path),
                source.format,
                str(len(source.rules)),
            )

        console.print(table)

    if output_path:
        console.print(f"\n[green]💾 Merged rules saved to: {output_path}[/green]")

    console.print()