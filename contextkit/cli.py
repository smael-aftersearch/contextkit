"""CLI entry point for contextkit."""
from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich.panel import Panel
from rich.table import Table

from .analyzer import CodebaseAnalyzer
from .extractor import RuleExtractor
from .generator import DocGenerator
from .aggregator import KnowledgeAggregator
from .exporter import MultiFormatExporter
from .analytics import TokenAnalytics
from .config import ContextkitConfig, create_default_config
from .validator import ContextValidator
from .differ import ContextSnapshotter, print_diff_summary
from .doctor import Doctor, print_report as print_doctor_report
from .merger import RuleMerger, print_merge_report
from .plugins import PluginManager, create_plugin_template, create_python_plugin_template, print_plugin_list
from .hooks import generate_pre_commit_config, generate_simple_hook, generate_github_action
from .interactive import prompt_project_setup
from .benchmark import Benchmark, print_benchmark_report
from .share import Sharer
from .server import start_server

app = typer.Typer(
    name="contextkit",
    help="Generate AI context (rules + docs + conventions) from your codebase.",
    no_args_is_help=True,
    add_completion=False,
    rich_markup_mode="rich",
)
console = Console()


def _load_config_or_default(config_path: Optional[Path]) -> ContextkitConfig:
    """Load config from explicit path, or auto-discover, or defaults."""
    if config_path:
        if not config_path.exists():
            console.print(f"[red]❌ Config file not found: {config_path}[/red]")
            raise typer.Exit(1)
        return ContextkitConfig._load_from_file(config_path)
    return ContextkitConfig.load()


@app.command()
def init(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the codebase to analyze",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    output: Optional[str] = typer.Option(
        None,
        "--output",
        "-o",
        help="Output directory for generated context files",
    ),
    formats: Optional[str] = typer.Option(
        None,
        "--formats",
        "-f",
        help="Comma-separated list of formats: cursor,claude,copilot,continue",
    ),
    no_llm: Optional[bool] = typer.Option(
        None,
        "--no-llm",
        help="Skip LLM analysis, use heuristics only",
    ),
    llm_model: Optional[str] = typer.Option(
        None,
        "--llm-model",
        help="LLM model to use for analysis",
    ),
    project_name: Optional[str] = typer.Option(
        None,
        "--name",
        "-n",
        help="Project name (auto-detected if not provided)",
    ),
    config_file: Optional[Path] = typer.Option(
        None,
        "--config",
        "-c",
        help="Path to .contextkit.yml config file",
    ),
    interactive: bool = typer.Option(
        False,
        "--interactive",
        "-i",
        help="Interactive mode with prompts",
    ),
    verbose: bool = typer.Option(
        False,
        "--verbose",
        "-v",
        help="Verbose output",
    ),
) -> None:
    """
    Analyze a codebase and generate AI context files.

    Examples:

        contextkit init .

        contextkit init ~/projects/my-app --formats cursor,claude

        contextkit init . --no-llm

        contextkit init . --interactive
    """
    if interactive:
        # Run interactive setup first
        from .analyzer import CodebaseAnalyzer as CBA
        temp_analyzer = CBA(path, verbose=False)
        temp_analysis = temp_analyzer.analyze()

        choices = prompt_project_setup(temp_analyzer)
        if not choices:
            return

        # Override CLI options with interactive choices
        if "output_dir" in choices:
            output = choices["output_dir"]
        if "formats" in choices:
            formats = ",".join(choices["formats"])
        if "use_llm" in choices:
            no_llm = not choices["use_llm"]
        if "llm_model" in choices:
            llm_model = choices["llm_model"]
        if "project_name" in choices:
            project_name = choices["project_name"]
    try:
        # Load config
        config = _load_config_or_default(config_file)
        config = config.merge_cli_overrides(
            output=output,
            formats=formats,
            no_llm=no_llm,
            llm_model=llm_model,
            project_name=project_name,
        )

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=20),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            # Step 1: Analyze
            task = progress.add_task("🔍 Analyzing codebase...", total=None)
            t0 = time.time()
            analyzer = CodebaseAnalyzer(path, verbose=verbose)
            analysis = analyzer.analyze()
            t1 = time.time()
            progress.update(task, completed=True)

            # Step 2: Extract rules
            task = progress.add_task("📝 Extracting coding rules...", total=None)
            extractor = RuleExtractor(
                analysis,
                use_llm=config.use_llm,
                llm_model=config.llm_model,
                verbose=verbose,
            )
            rules = extractor.extract()
            t2 = time.time()
            progress.update(task, completed=True)

            # Step 3: Generate docs
            task = progress.add_task("📚 Generating documentation...", total=None)
            doc_gen = DocGenerator(analysis, rules, verbose=verbose)
            docs = doc_gen.generate()
            t3 = time.time()
            progress.update(task, completed=True)

            # Step 4: Aggregate
            task = progress.add_task("🧩 Aggregating knowledge...", total=None)
            aggregator = KnowledgeAggregator(analysis, rules, docs, config.project_name)
            knowledge = aggregator.aggregate()
            t4 = time.time()
            progress.update(task, completed=True)

            # Step 5: Export
            task = progress.add_task("💾 Exporting to formats...", total=None)
            output_path = Path(config.output_dir)
            exporter = MultiFormatExporter(knowledge, output_path, config.formats, verbose=verbose)
            exported_files = exporter.export()
            t5 = time.time()
            progress.update(task, completed=True)

            # Step 6: Analytics
            task = progress.add_task("📊 Calculating token analytics...", total=None)
            analytics = TokenAnalytics(analysis, knowledge)
            stats = analytics.calculate()
            t6 = time.time()
            progress.update(task, completed=True)

        # Print summary
        _print_summary(analysis, knowledge, exported_files, stats, output_path, {
            "analyze": t1 - t0,
            "extract": t2 - t1,
            "generate": t3 - t2,
            "aggregate": t4 - t3,
            "export": t5 - t4,
            "analytics": t6 - t5,
            "total": t6 - t0,
        })

    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️  Interrupted by user[/yellow]")
        sys.exit(1)
    except Exception as e:
        console.print(f"\n[red]❌ Error: {e}[/red]")
        if verbose:
            console.print_exception()
        sys.exit(1)


@app.command()
def analyze(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the codebase to analyze",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
) -> None:
    """Analyze a codebase and print a summary (no file output)."""
    analyzer = CodebaseAnalyzer(path, verbose=True)
    analysis = analyzer.analyze()
    analyzer.print_summary(analysis)


@app.command()
def estimate(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the codebase to analyze",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    no_llm: bool = typer.Option(False, "--no-llm", help="Skip LLM analysis"),
) -> None:
    """Estimate token usage before and after contextkit optimization."""
    analyzer = CodebaseAnalyzer(path)
    analysis = analyzer.analyze()

    extractor = RuleExtractor(analysis, use_llm=not no_llm)
    rules = extractor.extract()

    doc_gen = DocGenerator(analysis, rules)
    docs = doc_gen.generate()

    analytics = TokenAnalytics(analysis, None)
    stats = analytics.calculate()

    console.print(Panel(
        f"[bold]📊 Token Estimation[/bold]\n\n"
        f"Without contextkit (raw context): [red]{stats['raw_tokens']:,}[/red] tokens\n"
        f"With contextkit (smart context): [green]{stats['smart_tokens']:,}[/green] tokens\n"
        f"Savings: [bold green]{stats['savings_pct']:.1f}%[/bold green]\n"
        f"Estimated monthly cost reduction (10 devs): [green]${stats['monthly_savings']:,.0f}[/green]",
        title="Token Economics",
        border_style="green",
    ))


@app.command()
def validate(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the project to validate",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show all issues"),
) -> None:
    """
    Validate existing AI context files in a project.

    Checks for completeness, missing sections, and best practices.
    """
    validator = ContextValidator(verbose=verbose)
    result = validator.validate_path(path)
    validator.print_report(result)

    if result.has_errors:
        sys.exit(1)


@app.command()
def watch(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the codebase to watch",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    output: Optional[str] = typer.Option(None, "--output", "-o", help="Output directory"),
    formats: Optional[str] = typer.Option(None, "--formats", "-f", help="Formats to export"),
    no_llm: bool = typer.Option(False, "--no-llm", help="Skip LLM analysis"),
    auto_apply: bool = typer.Option(
        False,
        "--auto-apply",
        help="Automatically apply changes (otherwise just notify)",
    ),
    config_file: Optional[Path] = typer.Option(None, "--config", "-c", help="Config file path"),
) -> None:
    """
    Watch a codebase and auto-regenerate context on file changes.

    Press Ctrl+C to stop watching.
    """
    try:
        config = _load_config_or_default(config_file)
        config = config.merge_cli_overrides(
            output=output,
            formats=formats,
            no_llm=no_llm,
        )

        from .watcher import CodebaseWatcher
        watcher = CodebaseWatcher(
            path=path,
            output_dir=Path(config.output_dir),
            formats=config.formats,
            use_llm=config.use_llm and not no_llm,
            llm_model=config.llm_model,
            debounce=config.watch_debounce_seconds,
            auto_apply=auto_apply or config.watch_auto_apply,
        )
        watcher.start()
    except ImportError as e:
        console.print(f"[red]❌ {e}[/red]")
        sys.exit(1)
    except KeyboardInterrupt:
        console.print("\n[yellow]⏹  Watcher stopped[/yellow]")


@app.command()
def diff(
    path: Path = typer.Argument(
        Path(".ai-context"),
        help="Path to the context directory",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    against: Optional[str] = typer.Option(
        None,
        "--against",
        "-a",
        help="Compare against a specific snapshot (default: last snapshot)",
    ),
    save_snapshot: bool = typer.Option(
        False,
        "--save",
        "-s",
        help="Save current state as a new snapshot before diffing",
    ),
    show_content: bool = typer.Option(
        False,
        "--content",
        help="Show full content diff (not just summary)",
    ),
    list_snapshots_flag: bool = typer.Option(
        False,
        "--list",
        "-l",
        help="List all available snapshots",
    ),
) -> None:
    """
    Show what changed in the context files since the last snapshot.
    """
    snapshotter = ContextSnapshotter()

    if list_snapshots_flag:
        snapshots = snapshotter.list_snapshots()
        if not snapshots:
            console.print("[dim]No snapshots yet. Run `contextkit init .` first.[/dim]")
            return
        console.print("[bold]📸 Available snapshots:[/bold]")
        for snap in snapshots[:20]:
            console.print(f"  [cyan]{snap.stem}[/cyan]")
        return

    # Take current snapshot
    new_snapshot = snapshotter.take_snapshot(path)

    if save_snapshot:
        saved = snapshotter.save_snapshot(new_snapshot)
        console.print(f"[green]💾 Saved snapshot: {saved.name}[/green]")
        if not against:
            return  # Just save, no diff requested

    # Determine old snapshot
    old_snapshot = None
    if against:
        old_snapshot = snapshotter.load_snapshot(against)
        if not old_snapshot:
            console.print(f"[red]❌ Snapshot not found: {against}[/red]")
            sys.exit(1)
    else:
        # Use last snapshot
        snapshots = snapshotter.list_snapshots()
        if snapshots:
            old_snapshot = snapshotter.load_snapshot(snapshots[0].stem)

    # Compute and print diff
    result = snapshotter.diff(new_snapshot, old_snapshot)
    print_diff_summary(result, show_content=show_content)


@app.command()
def config(
    path: Path = typer.Argument(
        Path(".contextkit.yml"),
        help="Path where to create the config file",
    ),
    force: bool = typer.Option(
        False,
        "--force",
        "-f",
        help="Overwrite existing config file",
    ),
) -> None:
    """
    Create a default `.contextkit.yml` configuration file.
    """
    if path.exists() and not force:
        console.print(f"[yellow]⚠️  Config file already exists: {path}[/yellow]")
        console.print("Use --force to overwrite.")
        sys.exit(1)

    create_default_config(path)
    console.print(f"[green]✅ Created config file: {path}[/green]")
    console.print(f"[dim]Edit it to customize contextkit behavior.[/dim]")


@app.command()
def serve(
    path: Path = typer.Argument(
        Path(".ai-context"),
        help="Path to the context directory to serve",
        exists=False,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    port: int = typer.Option(8765, "--port", "-p", help="Port to serve on"),
    no_browser: bool = typer.Option(False, "--no-browser", help="Don't open browser"),
) -> None:
    """
    Start a local web dashboard to browse context files.

    Opens http://127.0.0.1:8765 in your browser by default.
    """
    if not path.exists():
        console.print(f"[red]❌ Path does not exist: {path}[/red]")
        console.print("[dim]Run `contextkit init .` first[/dim]")
        sys.exit(1)

    start_server(path, port=port, open_browser=not no_browser)


@app.command()
def benchmark(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the codebase to benchmark",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    iterations: int = typer.Option(3, "--iterations", "-n", help="Number of iterations"),
) -> None:
    """
    Run performance benchmarks on the pipeline.

    Reports mean, median, min, max, and standard deviation for each step.
    """
    bench = Benchmark(iterations=iterations)
    report = bench.run(path)
    print_benchmark_report(report)


@app.command()
def share(
    path: Path = typer.Argument(
        Path(".ai-context"),
        help="Path to the context directory",
        exists=False,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    target: str = typer.Option(
        "paste",
        "--target",
        "-t",
        help="Share target: paste, gist, clipboard, markdown, stdout",
    ),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file for markdown target"),
    filter_format: Optional[str] = typer.Option(None, "--format", "-f", help="Filter to single format (e.g., cursor, claude)"),
) -> None:
    """
    Share context files via various channels.

    Examples:

        contextkit share --target paste

        contextkit share --target clipboard

        contextkit share --target markdown --output summary.md

        contextkit share --target stdout --format cursor
    """
    if not path.exists():
        console.print(f"[red]❌ Path does not exist: {path}[/red]")
        sys.exit(1)

    sharer = Sharer(verbose=True)
    sharer.share(path, target=target, output=output, format=filter_format)


@app.command()
def doctor(
    path: Path = typer.Argument(
        Path("."),
        help="Path to the project",
        exists=True,
        file_okay=False,
        dir_okay=True,
        resolve_path=True,
    ),
    fix: bool = typer.Option(
        False,
        "--fix",
        help="Auto-fix issues where possible",
    ),
    show_ok: bool = typer.Option(
        False,
        "--all",
        help="Show OK checks too",
    ),
) -> None:
    """
    Run health checks on the project and optionally auto-fix issues.

    Examples:

        contextkit doctor .

        contextkit doctor . --fix
    """
    doc = Doctor(path, auto_fix=fix)

    if fix:
        report = doc.run_and_fix()
    else:
        report = doc.run()

    print_doctor_report(report, show_ok=show_ok)

    if report.error_count > 0:
        sys.exit(1)


@app.command()
def merge(
    sources: list[Path] = typer.Argument(
        ...,
        help="Rule files to merge (e.g., .cursorrules CLAUDE.md copilot-instructions.md)",
    ),
    output: Optional[Path] = typer.Option(
        None,
        "--output",
        "-o",
        help="Save merged rules to a file",
    ),
    dedupe: bool = typer.Option(
        True,
        "--dedupe/--no-dedupe",
        help="Remove duplicate rules",
    ),
) -> None:
    """
    Merge rules from multiple AI tool config files.

    Examples:

        contextkit merge .cursorrules CLAUDE.md

        contextkit merge .cursorrules copilot-instructions.md --output merged.md
    """
    merger = RuleMerger(verbose=True)
    report = merger.merge(sources, dedupe=dedupe)
    print_merge_report(report, output_path=output)

    if output:
        # Build merged output
        from .exporter.cursor import _build_cursorrules
        from .aggregator import Knowledge
        from .generator import GeneratedDoc

        # Create a fake knowledge object for export
        knowledge = Knowledge(
            project_name="merged",
            description="Merged rules from multiple sources",
            analysis=None,
            rules=report.merged_rules,
            docs=[],
        )

        content = _build_cursorrules(knowledge)
        output.write_text(content, encoding="utf-8")
        console.print(f"[green]💾 Saved to {output}[/green]")


plugin_app = typer.Typer(help="Manage contextkit plugins", no_args_is_help=True)


@plugin_app.command("list")
def plugin_list():
    """List loaded plugins."""
    manager = PluginManager()
    manager.load_all()
    print_plugin_list(manager.plugins)


@plugin_app.command("create")
def plugin_create(
    name: str = typer.Argument(..., help="Plugin name"),
    type: str = typer.Option(
        "yaml",
        "--type",
        "-t",
        help="Plugin type: yaml or python",
    ),
    output_dir: Path = typer.Option(
        Path(".contextkit/plugins"),
        "--output",
        "-o",
        help="Where to create the plugin",
    ),
):
    """Create a new plugin template."""
    if type == "yaml":
        path = output_dir / f"{name}.yml"
        create_plugin_template(path)
        console.print(f"[green]✅ Created YAML plugin: {path}[/green]")
    elif type == "python":
        path = output_dir / f"{name}.py"
        create_python_plugin_template(path)
        console.print(f"[green]✅ Created Python plugin: {path}[/green]")
    else:
        console.print(f"[red]❌ Unknown plugin type: {type}[/red]")
        sys.exit(1)

    console.print(f"[dim]Edit the file and reload plugins with: contextkit plugin list[/dim]")


app.add_typer(plugin_app, name="plugin")


hook_app = typer.Typer(help="Generate integration hooks", no_args_is_help=True)


@hook_app.command("pre-commit")
def hook_pre_commit(
    path: Path = typer.Argument(Path("."), help="Project path"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing"),
    simple: bool = typer.Option(False, "--simple", help="Use simple git hook"),
):
    """Generate a pre-commit hook for contextkit."""
    if simple:
        generate_simple_hook(path, force=force)
    else:
        generate_pre_commit_config(path, force=force)


@hook_app.command("github-action")
def hook_github_action(
    path: Path = typer.Argument(Path("."), help="Project path"),
    force: bool = typer.Option(False, "--force", "-f", help="Overwrite existing"),
):
    """Generate a GitHub Actions workflow for contextkit."""
    generate_github_action(path, force=force)


app.add_typer(hook_app, name="hook")


def _print_summary(analysis, knowledge, exported_files, stats, output, timings) -> None:
    """Print a beautiful summary of what was generated."""
    console.print()

    # Stats table
    table = Table(show_header=False, box=None, padding=(0, 2))
    table.add_column(style="cyan", no_wrap=True)
    table.add_column(style="white")

    table.add_row("📦 Project:", knowledge.project_name)
    table.add_row("🔤 Languages:", ", ".join(analysis.languages.keys()) or "none")
    table.add_row("🛠️  Frameworks:", ", ".join(analysis.frameworks) or "none")
    table.add_row("📝 Rules extracted:", f"{knowledge.rule_count}")
    table.add_row("📚 Doc sections:", f"{len(knowledge.docs)}")
    table.add_row("⏱️  Total time:", f"{timings['total']:.2f}s")

    console.print(Panel(
        table,
        title="[bold green]✨ contextkit done[/bold green]",
        border_style="green",
    ))

    # Generated files
    if exported_files:
        console.print()
        console.print(f"[bold]💾 Generated files ({len(exported_files)}):[/bold]")
        for f in exported_files:
            console.print(f"  [dim]•[/dim] {f}")

    # Token savings
    console.print()
    console.print(
        f"[bold]📊 Token savings:[/bold] [green]{stats['savings_pct']:.1f}%[/green] "
        f"({stats['raw_tokens']:,} → {stats['smart_tokens']:,} tokens)"
    )
    console.print(
        f"[bold]💰 Est. monthly savings (10 devs):[/bold] [green]${stats['monthly_savings']:,.0f}[/green]"
    )
    console.print()
    console.print(f"[dim]Output: {output.absolute()}[/dim]")


def _version_callback(value: bool):
    if value:
        from . import __version__
        console.print(f"contextkit v{__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: Optional[bool] = typer.Option(
        None,
        "--version",
        "-V",
        help="Show version and exit",
        callback=_version_callback,
        is_eager=True,
    ),
):
    """contextkit — One source of truth for AI coding context."""


if __name__ == "__main__":
    app()
