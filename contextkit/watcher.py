"""Watch mode - auto-regenerate context when source files change."""
from __future__ import annotations

import asyncio
import signal
import sys
import time
from pathlib import Path
from typing import Optional, Set

from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.spinner import Spinner
from rich.text import Text

try:
    from watchdog.events import FileSystemEventHandler, FileSystemEvent
    from watchdog.observers import Observer
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False

from .analyzer import CodebaseAnalyzer
from .extractor import RuleExtractor
from .generator import DocGenerator
from .aggregator import KnowledgeAggregator
from .exporter import MultiFormatExporter

console = Console()


# Default patterns to ignore
IGNORE_PATTERNS = {
    ".git", ".ai-context", "__pycache__", "node_modules",
    "venv", ".venv", "env", "dist", "build", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "target", "out",
}


class ContextRegenerator:
    """Regenerates context files from a codebase."""

    def __init__(
        self,
        path: Path,
        output_dir: Path,
        formats: list,
        use_llm: bool = True,
        llm_model: str = "claude-sonnet-4-5",
        debounce: float = 1.0,
        verbose: bool = False,
    ):
        self.path = path
        self.output_dir = output_dir
        self.formats = formats
        self.use_llm = use_llm
        self.llm_model = llm_model
        self.debounce = debounce
        self.verbose = verbose
        self.is_running = False

    def regenerate(self) -> tuple:
        """Run the full pipeline. Returns (files_generated, time_taken)."""
        start = time.time()
        try:
            analyzer = CodebaseAnalyzer(self.path, verbose=False)
            analysis = analyzer.analyze()

            extractor = RuleExtractor(
                analysis,
                use_llm=self.use_llm,
                llm_model=self.llm_model,
                verbose=False,
            )
            rules = extractor.extract()

            doc_gen = DocGenerator(analysis, rules, verbose=False)
            docs = doc_gen.generate()

            aggregator = KnowledgeAggregator(analysis, rules, docs)
            knowledge = aggregator.aggregate()

            exporter = MultiFormatExporter(
                knowledge, self.output_dir, self.formats, verbose=False
            )
            files = exporter.export()

            elapsed = time.time() - start
            return files, elapsed
        except Exception as e:
            console.print(f"[red]Error during regeneration: {e}[/red]")
            return [], 0


class CodebaseWatcher:
    """Watches a codebase for changes and regenerates context."""

    def __init__(
        self,
        path: Path,
        output_dir: Path,
        formats: list,
        use_llm: bool = True,
        llm_model: str = "claude-sonnet-4-5",
        debounce: float = 1.0,
        auto_apply: bool = False,
        verbose: bool = False,
    ):
        self.path = path
        self.output_dir = output_dir
        self.formats = formats
        self.debounce = debounce
        self.auto_apply = auto_apply
        self.verbose = verbose
        self.regenerator = ContextRegenerator(
            path, output_dir, formats, use_llm, llm_model, debounce, verbose
        )
        self.last_change_time: Optional[float] = None
        self.pending_task: Optional[asyncio.Task] = None
        self.running = True

        if not WATCHDOG_AVAILABLE:
            raise ImportError(
                "watchdog is required for watch mode. Install with: pip install watchdog"
            )

    def _should_ignore(self, path: str) -> bool:
        """Check if a path should be ignored."""
        parts = Path(path).parts
        return any(p in IGNORE_PATTERNS for p in parts)

    def _is_relevant(self, event) -> bool:
        """Check if a file change is relevant for context regeneration."""
        if event.is_directory:
            return False
        path = str(event.src_path)
        if self._should_ignore(path):
            return False

        # Only watch code/config files
        relevant_extensions = {
            ".py", ".js", ".jsx", ".ts", ".tsx", ".go", ".rs",
            ".java", ".kt", ".rb", ".php", ".cs", ".cpp", ".c", ".h",
            ".swift", ".scala", ".r", ".lua", ".dart", ".ex", ".exs",
            ".toml", ".json", ".yaml", ".yml", ".md",
        }
        ext = Path(path).suffix.lower()
        return ext in relevant_extensions

    async def _delayed_regenerate(self) -> None:
        """Wait for debounce period then regenerate."""
        await asyncio.sleep(self.debounce)
        if not self.running:
            return

        self.last_change_time = None
        files, elapsed = self.regenerator.regenerate()

        if self.auto_apply:
            console.print(
                f"[green]✅ Regenerated {len(files)} files in {elapsed:.2f}s[/green]"
            )
        else:
            console.print(
                f"[cyan]💡 {len(files)} files would be updated ({elapsed:.2f}s)[/cyan]"
            )
            console.print(
                "[dim]Run `contextkit init .` to apply, or set watch.auto_apply: true[/dim]"
            )

    def _on_change(self, event) -> None:
        """Handle a file change event."""
        if not self._is_relevant(event):
            return

        now = time.time()
        self.last_change_time = now

        if self.verbose:
            console.print(f"[dim]Change detected: {event.src_path}[/dim]")

        # Cancel any pending task
        if self.pending_task and not self.pending_task.done():
            self.pending_task.cancel()

        # Schedule new regeneration
        try:
            loop = asyncio.get_event_loop()
            self.pending_task = loop.create_task(self._delayed_regenerate())
        except RuntimeError:
            # No event loop in this thread
            pass

    def start(self) -> None:
        """Start watching the codebase."""
        event_handler = _ChangeHandler(self)
        observer = Observer()
        observer.schedule(event_handler, str(self.path), recursive=True)
        observer.start()

        console.print(
            Panel(
                f"[bold]👀 Watching[/bold] [cyan]{self.path}[/cyan]\n"
                f"[dim]Output: {self.output_dir.absolute()}[/dim]\n"
                f"[dim]Formats: {', '.join(self.formats)}[/dim]\n"
                f"[dim]Press Ctrl+C to stop[/dim]",
                title="contextkit watch",
                border_style="cyan",
            )
        )

        # Initial generation
        console.print("\n[cyan]🔄 Initial generation...[/cyan]")
        files, elapsed = self.regenerator.regenerate()
        console.print(f"[green]✅ Generated {len(files)} files in {elapsed:.2f}s[/green]\n")

        # Handle signals
        def signal_handler(sig, frame):
            console.print("\n[yellow]⏹  Stopping watcher...[/yellow]")
            self.running = False
            observer.stop()
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        try:
            while self.running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            pass
        finally:
            observer.stop()
            observer.join()


class _ChangeHandler(FileSystemEventHandler):
    """Watchdog event handler that delegates to CodebaseWatcher."""

    def __init__(self, watcher: CodebaseWatcher):
        self.watcher = watcher

    def on_modified(self, event: FileSystemEvent) -> None:
        self.watcher._on_change(event)

    def on_created(self, event: FileSystemEvent) -> None:
        self.watcher._on_change(event)

    def on_deleted(self, event: FileSystemEvent) -> None:
        self.watcher._on_change(event)

    def on_moved(self, event: FileSystemEvent) -> None:
        self.watcher._on_change(event)
