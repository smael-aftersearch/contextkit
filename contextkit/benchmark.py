"""Benchmark suite for contextkit."""
from __future__ import annotations

import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List

from rich.console import Console
from rich.table import Table

from .analyzer import CodebaseAnalyzer
from .extractor import RuleExtractor
from .generator import DocGenerator
from .aggregator import KnowledgeAggregator
from .exporter import MultiFormatExporter
from .analytics import TokenAnalytics

console = Console()


@dataclass
class BenchmarkResult:
    """Result of a benchmark run."""
    name: str
    iterations: int
    durations: Dict[str, List[float]] = field(default_factory=dict)
    metadata: Dict = field(default_factory=dict)


@dataclass
class BenchmarkReport:
    """Full benchmark report."""
    results: List[BenchmarkResult] = field(default_factory=list)
    raw_tokens: int = 0
    smart_tokens: int = 0
    savings_pct: float = 0.0

    def total_time(self) -> float:
        total = 0.0
        for result in self.results:
            for durations in result.durations.values():
                if durations:
                    total += sum(durations)
        return total


class Benchmark:
    """Runs performance benchmarks on contextkit."""

    def __init__(self, iterations: int = 3):
        self.iterations = iterations

    def run(self, path: Path) -> BenchmarkReport:
        """Run benchmarks on a codebase."""
        report = BenchmarkReport()

        console.print(f"[cyan]🏃 Running benchmarks ({self.iterations} iterations)...[/cyan]\n")

        # Warm-up run
        console.print("  Warming up...")
        self._run_pipeline(path, warm=True)

        # Actual benchmarks
        console.print("  Benchmarking...")
        for i in range(self.iterations):
            console.print(f"  [dim]Iteration {i + 1}/{self.iterations}[/dim]")
            result = self._run_pipeline(path)
            report.results.append(result)

        # Token economics
        console.print("  Calculating token economics...")
        analyzer = CodebaseAnalyzer(path)
        analysis = analyzer.analyze()
        extractor = RuleExtractor(analysis, use_llm=False)
        rules = extractor.extract()
        doc_gen = DocGenerator(analysis, rules)
        docs = doc_gen.generate()

        analytics = TokenAnalytics(analysis, None)
        stats = analytics.calculate()

        report.raw_tokens = stats["raw_tokens"]
        report.smart_tokens = stats["smart_tokens"]
        report.savings_pct = stats["savings_pct"]

        return report

    def _run_pipeline(self, path: Path, warm: bool = False) -> BenchmarkResult:
        """Run a single pipeline iteration."""
        result = BenchmarkResult(
            name="full-pipeline",
            iterations=1,
            metadata={"path": str(path), "warm": warm},
        )

        timings = {
            "analyze": [],
            "extract": [],
            "generate": [],
            "aggregate": [],
            "export": [],
        }

        # Analyze
        t0 = time.perf_counter()
        analyzer = CodebaseAnalyzer(path, verbose=False)
        analysis = analyzer.analyze()
        t1 = time.perf_counter()
        timings["analyze"].append(t1 - t0)

        # Extract
        t0 = time.perf_counter()
        extractor = RuleExtractor(analysis, use_llm=False, verbose=False)
        rules = extractor.extract()
        t1 = time.perf_counter()
        timings["extract"].append(t1 - t0)

        # Generate
        t0 = time.perf_counter()
        doc_gen = DocGenerator(analysis, rules, verbose=False)
        docs = doc_gen.generate()
        t1 = time.perf_counter()
        timings["generate"].append(t1 - t0)

        # Aggregate
        t0 = time.perf_counter()
        aggregator = KnowledgeAggregator(analysis, rules, docs)
        knowledge = aggregator.aggregate()
        t1 = time.perf_counter()
        timings["aggregate"].append(t1 - t0)

        # Export
        t0 = time.perf_counter()
        output_path = path / ".ai-context-benchmark"
        exporter = MultiFormatExporter(knowledge, output_path, ["cursor", "claude", "copilot", "continue"], verbose=False)
        exporter.export()
        t1 = time.perf_counter()
        timings["export"].append(t1 - t0)

        result.durations = timings
        return result


def print_benchmark_report(report: BenchmarkReport) -> None:
    """Print a formatted benchmark report."""
    console.print()
    console.print("[bold]📊 Benchmark Results[/bold]\n")

    if not report.results:
        console.print("[yellow]No results to display[/yellow]")
        return

    # Aggregate timings across iterations
    all_timings: Dict[str, List[float]] = {}
    for result in report.results:
        for step, durations in result.durations.items():
            all_timings.setdefault(step, []).extend(durations)

    table = Table(show_header=True, header_style="bold")
    table.add_column("Step", style="cyan")
    table.add_column("Mean", justify="right")
    table.add_column("Median", justify="right")
    table.add_column("Min", justify="right")
    table.add_column("Max", justify="right")
    table.add_column("Std Dev", justify="right")

    step_order = ["analyze", "extract", "generate", "aggregate", "export"]

    for step in step_order:
        durations = all_timings.get(step, [])
        if not durations:
            continue

        mean = statistics.mean(durations)
        median = statistics.median(durations)
        min_val = min(durations)
        max_val = max(durations)
        std_dev = statistics.stdev(durations) if len(durations) > 1 else 0

        table.add_row(
            step.title(),
            f"{mean * 1000:.1f}ms",
            f"{median * 1000:.1f}ms",
            f"{min_val * 1000:.1f}ms",
            f"{max_val * 1000:.1f}ms",
            f"{std_dev * 1000:.1f}ms",
        )

    # Total row
    total_durations = []
    for result in report.results:
        total = 0.0
        for step_durations in result.durations.values():
            if step_durations:
                total += step_durations[0]  # First iteration
        total_durations.append(total)

    table.add_row(
        "[bold]Total[/bold]",
        f"[bold]{statistics.mean(total_durations) * 1000:.1f}ms[/bold]",
        f"[bold]{statistics.median(total_durations) * 1000:.1f}ms[/bold]",
        f"[bold]{min(total_durations) * 1000:.1f}ms[/bold]",
        f"[bold]{max(total_durations) * 1000:.1f}ms[/bold]",
        "",
    )

    console.print(table)

    # Token economics
    console.print()
    console.print("[bold]💰 Token Economics[/bold]")
    console.print(f"  Raw context:   [red]{report.raw_tokens:,}[/red] tokens")
    console.print(f"  Smart context: [green]{report.smart_tokens:,}[/green] tokens")
    console.print(f"  Savings:       [bold green]{report.savings_pct:.1f}%[/bold green]")
    console.print()


def compare_benchmarks(reports: List[BenchmarkReport]) -> None:
    """Compare multiple benchmark reports."""
    if len(reports) < 2:
        console.print("[yellow]Need at least 2 reports to compare[/yellow]")
        return

    console.print("\n[bold]📊 Benchmark Comparison[/bold]\n")

    table = Table(show_header=True, header_style="bold")
    table.add_column("Project", style="cyan")

    # Collect all unique step names
    all_steps = set()
    for report in reports:
        for result in report.results:
            all_steps.update(result.durations.keys())

    step_order = ["analyze", "extract", "generate", "aggregate", "export"]
    for step in step_order:
        if step in all_steps:
            table.add_column(step.title(), justify="right")

    table.add_column("Total", justify="right")

    for i, report in enumerate(reports, 1):
        row = [f"Report {i}"]
        all_timings = {}
        for result in report.results:
            for step, durations in result.durations.items():
                all_timings.setdefault(step, []).extend(durations)

        total = 0
        for step in step_order:
            if step in all_timings:
                mean = statistics.mean(all_timings[step])
                row.append(f"{mean * 1000:.1f}ms")
                total += mean

        row.append(f"[bold]{total * 1000:.1f}ms[/bold]")
        table.add_row(*row)

    console.print(table)