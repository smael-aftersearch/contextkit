"""Multi-format exporter - generates context files for various AI tools."""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import List

from rich.console import Console

from ..aggregator import Knowledge
from .cursor import export_cursor
from .claude import export_claude
from .copilot import export_copilot
from .continue_dev import export_continue

console = Console()


class MultiFormatExporter:
    """Exports knowledge to multiple AI tool formats."""

    SUPPORTED_FORMATS = {"cursor", "claude", "copilot", "continue"}

    def __init__(
        self,
        knowledge: Knowledge,
        output_dir: Path,
        formats: List[str],
        verbose: bool = False,
    ):
        self.knowledge = knowledge
        self.output_dir = Path(output_dir)
        self.formats = [f.lower().strip() for f in formats]
        self.verbose = verbose

    def export(self) -> List[str]:
        """Export to all requested formats. Returns list of generated file paths."""
        # Validate formats
        invalid = set(self.formats) - self.SUPPORTED_FORMATS
        if invalid:
            raise ValueError(
                f"Unsupported format(s): {', '.join(invalid)}. "
                f"Supported: {', '.join(self.SUPPORTED_FORMATS)}"
            )

        # Clean output dir
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        generated_files: List[str] = []

        # Export each format
        if "cursor" in self.formats:
            files = export_cursor(self.knowledge, self.output_dir, self.verbose)
            generated_files.extend(files)

        if "claude" in self.formats:
            files = export_claude(self.knowledge, self.output_dir, self.verbose)
            generated_files.extend(files)

        if "copilot" in self.formats:
            files = export_copilot(self.knowledge, self.output_dir, self.verbose)
            generated_files.extend(files)

        if "continue" in self.formats:
            files = export_continue(self.knowledge, self.output_dir, self.verbose)
            generated_files.extend(files)

        return generated_files
