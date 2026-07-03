"""Compare context files between versions."""
from __future__ import annotations

import difflib
import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console
from rich.table import Table

console = Console()


@dataclass
class FileSnapshot:
    """Snapshot of a file at a point in time."""
    path: str
    content: str
    hash: str
    size: int


@dataclass
class ContextSnapshot:
    """A complete snapshot of context files."""
    timestamp: str
    files: Dict[str, FileSnapshot] = field(default_factory=dict)
    metadata: Dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "files": {k: asdict_dict(v) for k, v in self.files.items()},
            "metadata": self.metadata,
        }


def asdict_dict(obj) -> dict:
    """Convert dataclass to dict (manual since we don't want to import asdict everywhere)."""
    if hasattr(obj, "__dataclass_fields__"):
        from dataclasses import asdict
        return asdict(obj)
    return obj


@dataclass
class FileDiff:
    """Diff of a single file between two snapshots."""
    path: str
    status: str  # 'added', 'removed', 'modified', 'unchanged'
    old_content: Optional[str] = None
    new_content: Optional[str] = None
    lines_added: int = 0
    lines_removed: int = 0


@dataclass
class DiffResult:
    """Result of comparing two snapshots."""
    old_snapshot: Optional[ContextSnapshot]
    new_snapshot: ContextSnapshot
    file_diffs: List[FileDiff] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return any(d.status != "unchanged" for d in self.file_diffs)


class ContextSnapshotter:
    """Takes and compares snapshots of context files."""

    DEFAULT_OUTPUT = ".contextkit/snapshots"

    def __init__(self, snapshot_dir: Optional[Path] = None):
        self.snapshot_dir = snapshot_dir or Path(self.DEFAULT_OUTPUT)
        self.snapshot_dir.mkdir(parents=True, exist_ok=True)

    def take_snapshot(
        self,
        context_dir: Path,
        metadata: Optional[Dict] = None,
    ) -> ContextSnapshot:
        """Take a snapshot of all files in a context directory."""
        snapshot = ContextSnapshot(
            timestamp=datetime.utcnow().isoformat() + "Z",
            metadata=metadata or {},
        )

        if not context_dir.exists():
            return snapshot

        for file_path in sorted(context_dir.rglob("*")):
            if not file_path.is_file():
                continue
            if ".git" in file_path.parts or "__pycache__" in file_path.parts:
                continue

            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                rel_path = str(file_path.relative_to(context_dir))
                snapshot.files[rel_path] = FileSnapshot(
                    path=rel_path,
                    content=content,
                    hash=hashlib.sha256(content.encode("utf-8")).hexdigest()[:16],
                    size=len(content),
                )
            except Exception:
                pass

        return snapshot

    def save_snapshot(self, snapshot: ContextSnapshot, name: Optional[str] = None) -> Path:
        """Save snapshot to disk."""
        if name is None:
            name = datetime.utcnow().strftime("%Y%m%d-%H%M%S")

        snapshot_file = self.snapshot_dir / f"{name}.json"
        snapshot_file.write_text(
            json.dumps(snapshot.to_dict(), indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return snapshot_file

    def load_snapshot(self, name: str) -> Optional[ContextSnapshot]:
        """Load a snapshot from disk."""
        snapshot_file = self.snapshot_dir / f"{name}.json"
        if not snapshot_file.exists():
            return None

        try:
            data = json.loads(snapshot_file.read_text(encoding="utf-8"))
            files = {}
            for k, v in data.get("files", {}).items():
                files[k] = FileSnapshot(**v)
            return ContextSnapshot(
                timestamp=data["timestamp"],
                files=files,
                metadata=data.get("metadata", {}),
            )
        except Exception as e:
            console.print(f"[red]Failed to load snapshot: {e}[/red]")
            return None

    def list_snapshots(self) -> List[Path]:
        """List all available snapshots, newest first."""
        if not self.snapshot_dir.exists():
            return []
        return sorted(self.snapshot_dir.glob("*.json"), reverse=True)

    def diff(
        self,
        new_snapshot: ContextSnapshot,
        old_snapshot: Optional[ContextSnapshot] = None,
    ) -> DiffResult:
        """Compute diff between two snapshots."""
        result = DiffResult(old_snapshot=old_snapshot, new_snapshot=new_snapshot)

        old_files = old_snapshot.files if old_snapshot else {}
        new_files = new_snapshot.files

        all_paths = set(old_files.keys()) | set(new_files.keys())

        for path in sorted(all_paths):
            old_file = old_files.get(path)
            new_file = new_files.get(path)

            if old_file and not new_file:
                # Removed
                result.file_diffs.append(FileDiff(
                    path=path,
                    status="removed",
                    old_content=old_file.content,
                ))
            elif not old_file and new_file:
                # Added
                result.file_diffs.append(FileDiff(
                    path=path,
                    status="added",
                    new_content=new_file.content,
                ))
            elif old_file and new_file:
                if old_file.hash == new_file.hash:
                    # Unchanged
                    result.file_diffs.append(FileDiff(
                        path=path,
                        status="unchanged",
                        old_content=old_file.content,
                        new_content=new_file.content,
                    ))
                else:
                    # Modified
                    added, removed = _count_line_changes(old_file.content, new_file.content)
                    result.file_diffs.append(FileDiff(
                        path=path,
                        status="modified",
                        old_content=old_file.content,
                        new_content=new_file.content,
                        lines_added=added,
                        lines_removed=removed,
                    ))

        return result


def _count_line_changes(old: str, new: str) -> tuple:
    """Count lines added/removed between two strings."""
    old_lines = old.splitlines(keepends=True)
    new_lines = new.splitlines(keepends=True)

    diff = list(difflib.unified_diff(old_lines, new_lines, lineterm=""))
    added = sum(1 for line in diff if line.startswith("+") and not line.startswith("+++"))
    removed = sum(1 for line in diff if line.startswith("-") and not line.startswith("---"))
    return added, removed


def print_diff_summary(result: DiffResult, show_content: bool = False) -> None:
    """Print a rich summary of the diff."""
    if not result.has_changes:
        console.print("\n[green]✨ No changes since last snapshot[/green]\n")
        return

    console.print()
    console.print("[bold]📊 Context Diff Report[/bold]")
    console.print(f"Snapshot: {result.new_snapshot.timestamp}")
    if result.old_snapshot:
        console.print(f"Compared to: {result.old_snapshot.timestamp}")
    console.print()

    # Summary table
    table = Table(show_header=True, header_style="bold")
    table.add_column("Status", width=10)
    table.add_column("File", width=60)
    table.add_column("Changes", width=15)

    for diff in result.file_diffs:
        if diff.status == "unchanged":
            continue

        if diff.status == "added":
            status_emoji = "🟢"
            status_color = "green"
            changes = f"+{len(diff.new_content.splitlines())} lines"
        elif diff.status == "removed":
            status_emoji = "🔴"
            status_color = "red"
            changes = f"-{len(diff.old_content.splitlines())} lines"
        elif diff.status == "modified":
            status_emoji = "🟡"
            status_color = "yellow"
            changes = f"+{diff.lines_added} -{diff.lines_removed}"
        else:
            status_emoji = "⚪"
            status_color = "white"
            changes = ""

        table.add_row(
            f"[{status_color}]{status_emoji} {diff.status}[/{status_color}]",
            diff.path,
            changes,
        )

    console.print(table)
    console.print()

    # Optionally show content diff
    if show_content:
        for diff in result.file_diffs:
            if diff.status in ("added", "modified", "removed"):
                console.print(f"\n[bold]{'=' * 60}[/bold]")
                console.print(f"[bold]{diff.path}[/bold]  ({diff.status})")
                console.print(f"[bold]{'=' * 60}[/bold]\n")
                _print_unified_diff(
                    diff.old_content or "",
                    diff.new_content or "",
                    diff.path,
                )


def _print_unified_diff(old: str, new: str, path: str) -> None:
    """Print a unified diff with colors."""
    diff = difflib.unified_diff(
        old.splitlines(keepends=True),
        new.splitlines(keepends=True),
        fromfile=f"a/{path}",
        tofile=f"b/{path}",
        lineterm="",
    )
    for line in diff:
        if line.startswith("+++") or line.startswith("---"):
            console.print(f"[bold]{line.rstrip()}[/bold]")
        elif line.startswith("+"):
            console.print(f"[green]{line.rstrip()}[/green]")
        elif line.startswith("-"):
            console.print(f"[red]{line.rstrip()}[/red]")
        elif line.startswith("@@"):
            console.print(f"[cyan]{line.rstrip()}[/cyan]")
        else:
            console.print(line.rstrip())
