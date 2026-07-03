"""Health check + auto-fix for contextkit projects."""
from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Callable, Dict, List, Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from .config import ContextkitConfig

console = Console()


class HealthStatus(Enum):
    """Status of a health check."""
    OK = "ok"
    WARNING = "warning"
    ERROR = "error"
    FIXED = "fixed"


@dataclass
class CheckResult:
    """Result of a single health check."""
    name: str
    status: HealthStatus
    message: str
    fix_action: Optional[Callable] = None
    fix_description: Optional[str] = None


@dataclass
class DoctorReport:
    """Full report from doctor."""
    checks: List[CheckResult] = field(default_factory=list)

    @property
    def ok_count(self) -> int:
        return sum(1 for c in self.checks if c.status == HealthStatus.OK)

    @property
    def warning_count(self) -> int:
        return sum(1 for c in self.checks if c.status == HealthStatus.WARNING)

    @property
    def error_count(self) -> int:
        return sum(1 for c in self.checks if c.status == HealthStatus.ERROR)

    @property
    def fixed_count(self) -> int:
        return sum(1 for c in self.checks if c.status == HealthStatus.FIXED)

    @property
    def healthy(self) -> bool:
        return self.error_count == 0


class Doctor:
    """Runs health checks on a project and can auto-fix issues."""

    def __init__(self, project_path: Path, auto_fix: bool = False):
        self.project_path = Path(project_path).resolve()
        self.auto_fix = auto_fix
        self.config = ContextkitConfig.load()

    def run(self) -> DoctorReport:
        """Run all health checks."""
        report = DoctorReport()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
            transient=True,
        ) as progress:
            checks = [
                ("Python version", self._check_python_version),
                ("Contextkit version", self._check_contextkit_version),
                ("Config file", self._check_config_file),
                ("Output directory", self._check_output_dir),
                ("Context files", self._check_context_files),
                ("Gitignore", self._check_gitignore),
                ("Token efficiency", self._check_token_efficiency),
                ("Config file format", self._check_config_format),
                (".ai-context in version control", self._check_ai_context_in_vc),
            ]

            for name, check_fn in checks:
                task = progress.add_task(f"Checking {name}...", total=None)
                try:
                    result = check_fn()
                    report.checks.append(result)
                except Exception as e:
                    report.checks.append(CheckResult(
                        name=name,
                        status=HealthStatus.ERROR,
                        message=f"Check failed: {e}",
                    ))
                progress.update(task, completed=True)

        return report

    def run_and_fix(self) -> DoctorReport:
        """Run checks and apply auto-fixes for fixable issues."""
        report = self.run()

        fixable = [c for c in report.checks if c.fix_action is not None]
        if not fixable:
            return report

        console.print(f"\n[cyan]🔧 Found {len(fixable)} fixable issue(s)[/cyan]\n")

        for check in fixable:
            if check.status == HealthStatus.ERROR or check.status == HealthStatus.WARNING:
                try:
                    if check.fix_action:
                        check.fix_action()
                        check.status = HealthStatus.FIXED
                        console.print(f"[green]✅ Fixed:[/green] {check.name}")
                except Exception as e:
                    console.print(f"[red]❌ Failed to fix {check.name}: {e}[/red]")

        return report

    # ============================================
    # Individual checks
    # ============================================

    def _check_python_version(self) -> CheckResult:
        """Check Python version is supported."""
        import sys
        version = sys.version_info
        if version >= (3, 10):
            return CheckResult(
                name="Python version",
                status=HealthStatus.OK,
                message=f"Python {version.major}.{version.minor}.{version.micro}",
            )
        return CheckResult(
            name="Python version",
            status=HealthStatus.ERROR,
            message=f"Python {version.major}.{version.minor}.{version.micro} (need 3.10+)",
        )

    def _check_contextkit_version(self) -> CheckResult:
        """Check contextkit version."""
        try:
            from . import __version__
            return CheckResult(
                name="contextkit version",
                status=HealthStatus.OK,
                message=f"v{__version__}",
            )
        except ImportError:
            return CheckResult(
                name="contextkit version",
                status=HealthStatus.ERROR,
                message="contextkit not importable",
            )

    def _check_config_file(self) -> CheckResult:
        """Check for config file."""
        for filename in [".contextkit.yml", ".contextkit.yaml"]:
            if (self.project_path / filename).exists():
                return CheckResult(
                    name="Config file",
                    status=HealthStatus.OK,
                    message=f"Found {filename}",
                )
        return CheckResult(
            name="Config file",
            status=HealthStatus.WARNING,
            message="No .contextkit.yml found (using defaults)",
            fix_action=self._create_config,
            fix_description="Create .contextkit.yml with defaults",
        )

    def _check_output_dir(self) -> CheckResult:
        """Check output directory exists."""
        output_path = self.project_path / self.config.output_dir
        if output_path.exists() and output_path.is_dir():
            file_count = sum(1 for _ in output_path.rglob("*") if _.is_file())
            return CheckResult(
                name="Output directory",
                status=HealthStatus.OK,
                message=f"{self.config.output_dir}/ ({file_count} files)",
            )
        return CheckResult(
            name="Output directory",
            status=HealthStatus.WARNING,
            message=f"{self.config.output_dir}/ not found",
            fix_action=self._generate_context,
            fix_description="Run contextkit init to generate",
        )

    def _check_context_files(self) -> CheckResult:
        """Check context files are present and non-empty."""
        output_path = self.project_path / self.config.output_dir
        if not output_path.exists():
            return CheckResult(
                name="Context files",
                status=HealthStatus.WARNING,
                message=f"{self.config.output_dir}/ not found",
                fix_action=self._generate_context,
            )

        files = list(output_path.rglob("*"))
        files = [f for f in files if f.is_file()]

        if not files:
            return CheckResult(
                name="Context files",
                status=HealthStatus.WARNING,
                message="No files in output directory",
                fix_action=self._generate_context,
            )

        # Check for empty files
        empty = [f for f in files if f.stat().st_size == 0]
        if empty:
            return CheckResult(
                name="Context files",
                status=HealthStatus.WARNING,
                message=f"{len(empty)} empty file(s) found",
            )

        return CheckResult(
            name="Context files",
            status=HealthStatus.OK,
            message=f"{len(files)} files generated",
        )

    def _check_gitignore(self) -> CheckResult:
        """Check if .ai-context is in .gitignore (it usually shouldn't be)."""
        gitignore = self.project_path / ".gitignore"
        if not gitignore.exists():
            return CheckResult(
                name="Gitignore",
                status=HealthStatus.OK,
                message="No .gitignore (not a git repo or fresh)",
            )

        content = gitignore.read_text(encoding="utf-8", errors="ignore")
        # .ai-context should usually NOT be ignored (it's checked in)
        if ".ai-context" in content or "ai-context" in content:
            return CheckResult(
                name="Gitignore",
                status=HealthStatus.WARNING,
                message=".ai-context is in .gitignore (usually you want it checked in)",
            )
        return CheckResult(
            name="Gitignore",
            status=HealthStatus.OK,
            message=".ai-context is tracked in git",
        )

    def _check_token_efficiency(self) -> CheckResult:
        """Check if generated context is reasonably efficient."""
        output_path = self.project_path / self.config.output_dir
        if not output_path.exists():
            return CheckResult(
                name="Token efficiency",
                status=HealthStatus.WARNING,
                message="No context to analyze",
            )

        total_size = sum(
            f.stat().st_size for f in output_path.rglob("*") if f.is_file()
        )

        # Rough heuristic: should be < 50KB for typical projects
        if total_size > 100_000:  # 100KB
            return CheckResult(
                name="Token efficiency",
                status=HealthStatus.WARNING,
                message=f"Context is large ({total_size / 1000:.1f}KB). Consider more concise rules.",
            )
        return CheckResult(
            name="Token efficiency",
            status=HealthStatus.OK,
            message=f"Context size: {total_size / 1000:.1f}KB",
        )

    def _check_config_format(self) -> CheckResult:
        """Check config file is valid YAML and has correct format."""
        for filename in [".contextkit.yml", ".contextkit.yaml"]:
            path = self.project_path / filename
            if path.exists():
                try:
                    import yaml
                    with open(path) as f:
                        data = yaml.safe_load(f)
                    if not isinstance(data, dict):
                        return CheckResult(
                            name="Config file format",
                            status=HealthStatus.ERROR,
                            message=f"{filename} must be a YAML mapping",
                        )
                    return CheckResult(
                        name="Config file format",
                        status=HealthStatus.OK,
                        message=f"{filename} is valid",
                    )
                except yaml.YAMLError as e:
                    return CheckResult(
                        name="Config file format",
                        status=HealthStatus.ERROR,
                        message=f"Invalid YAML: {e}",
                    )
        return CheckResult(
            name="Config file format",
            status=HealthStatus.OK,
            message="No config file (defaults used)",
        )

    def _check_ai_context_in_vc(self) -> CheckResult:
        """Check if .ai-context is in version control."""
        if not (self.project_path / ".git").exists():
            return CheckResult(
                name=".ai-context in version control",
                status=HealthStatus.OK,
                message="Not a git repo",
            )

        try:
            result = subprocess.run(
                ["git", "ls-files", self.config.output_dir],
                cwd=self.project_path,
                capture_output=True,
                text=True,
                timeout=5,
            )
            files = [f for f in result.stdout.strip().split("\n") if f]
            if files:
                return CheckResult(
                    name=".ai-context in version control",
                    status=HealthStatus.OK,
                    message=f"{len(files)} file(s) tracked",
                )
            return CheckResult(
                name=".ai-context in version control",
                status=HealthStatus.WARNING,
                message=f"No files from {self.config.output_dir}/ are tracked",
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return CheckResult(
                name=".ai-context in version control",
                status=HealthStatus.OK,
                message="Could not check (git not available)",
            )

    # ============================================
    # Fix actions
    # ============================================

    def _create_config(self) -> None:
        """Create a default config file."""
        from .config import create_default_config
        config_path = self.project_path / ".contextkit.yml"
        create_default_config(config_path)

    def _generate_context(self) -> None:
        """Generate context files."""
        from .analyzer import CodebaseAnalyzer
        from .extractor import RuleExtractor
        from .generator import DocGenerator
        from .aggregator import KnowledgeAggregator
        from .exporter import MultiFormatExporter

        analyzer = CodebaseAnalyzer(self.project_path, verbose=False)
        analysis = analyzer.analyze()

        extractor = RuleExtractor(analysis, use_llm=False, verbose=False)
        rules = extractor.extract()

        doc_gen = DocGenerator(analysis, rules, verbose=False)
        docs = doc_gen.generate()

        aggregator = KnowledgeAggregator(analysis, rules, docs)
        knowledge = aggregator.aggregate()

        output_path = self.project_path / self.config.output_dir
        exporter = MultiFormatExporter(
            knowledge, output_path, self.config.formats, verbose=False
        )
        exporter.export()


def print_report(report: DoctorReport, show_ok: bool = False) -> None:
    """Print a doctor report."""
    console.print()
    console.print(Panel(
        f"[bold]🏥 contextkit Doctor[/bold]\n\n"
        f"[green]✅ {report.ok_count} OK[/green]  "
        f"[yellow]⚠️  {report.warning_count} warnings[/yellow]  "
        f"[red]❌ {report.error_count} errors[/red]  "
        f"[cyan]🔧 {report.fixed_count} fixed[/cyan]",
        border_style="green" if report.healthy else "yellow",
    ))

    table = Table(show_header=True, header_style="bold", box=None, padding=(0, 2))
    table.add_column("Status", width=6)
    table.add_column("Check", width=24)
    table.add_column("Message")

    status_emoji = {
        HealthStatus.OK: ("✅", "green"),
        HealthStatus.WARNING: ("⚠️ ", "yellow"),
        HealthStatus.ERROR: ("❌", "red"),
        HealthStatus.FIXED: ("🔧", "cyan"),
    }

    for check in report.checks:
        if check.status == HealthStatus.OK and not show_ok:
            continue

        emoji, color = status_emoji[check.status]
        table.add_row(
            f"[{color}]{emoji}[/{color}]",
            check.name,
            check.message,
        )

    console.print(table)
    console.print()

    if report.error_count > 0:
        console.print(f"[red]❌ Found {report.error_count} error(s)[/red]")
        console.print("[dim]Run with --fix to auto-repair[/dim]")
    elif report.warning_count > 0 and report.fixed_count == 0:
        console.print(f"[yellow]⚠️  Found {report.warning_count} warning(s)[/yellow]")
        console.print("[dim]Run with --fix to auto-repair[/dim]")
    elif report.healthy or report.fixed_count > 0:
        console.print("[green]✨ Project is healthy![/green]")
    console.print()