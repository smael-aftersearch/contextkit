"""Tests for the differ."""
import pytest
import json
from pathlib import Path

from contextkit.differ import ContextSnapshotter, ContextSnapshot, FileSnapshot


@pytest.fixture
def snapshotter(tmp_path: Path):
    return ContextSnapshotter(snapshot_dir=tmp_path / "snapshots")


def _make_context_dir(parent: Path, name: str, files: dict) -> Path:
    """Create a context directory with given files."""
    context_dir = parent / name
    context_dir.mkdir(parents=True, exist_ok=True)
    for path, content in files.items():
        full_path = context_dir / path
        full_path.parent.mkdir(parents=True, exist_ok=True)
        full_path.write_text(content)
    return context_dir


def test_take_snapshot(snapshotter, tmp_path: Path):
    """Test taking a snapshot."""
    ctx_dir = _make_context_dir(tmp_path, "context1", {
        "cursor/.cursorrules": "# Rules\n\nUse black",
        "claude/CLAUDE.md": "# Project\n\nPython app",
    })
    snapshot = snapshotter.take_snapshot(ctx_dir)
    assert "cursor/.cursorrules" in snapshot.files
    assert "claude/CLAUDE.md" in snapshot.files


def test_snapshot_hashes(snapshotter, tmp_path: Path):
    """Test that snapshot includes file hashes."""
    ctx_dir = _make_context_dir(tmp_path, "context1", {
        "test.md": "content",
    })
    snapshot = snapshotter.take_snapshot(ctx_dir)
    assert snapshot.files["test.md"].hash
    assert len(snapshot.files["test.md"].hash) == 16


def test_diff_added_files(snapshotter, tmp_path: Path):
    """Test diff detects added files."""
    old_dir = _make_context_dir(tmp_path, "old", {"old.md": "old"})
    new_dir = _make_context_dir(tmp_path, "new", {"old.md": "old", "new.md": "new"})

    old = snapshotter.take_snapshot(old_dir)
    new = snapshotter.take_snapshot(new_dir)

    result = snapshotter.diff(new, old)
    added = [d for d in result.file_diffs if d.status == "added"]
    assert len(added) == 1
    assert added[0].path == "new.md"


def test_diff_removed_files(snapshotter, tmp_path: Path):
    """Test diff detects removed files."""
    old_dir = _make_context_dir(tmp_path, "old", {"old.md": "old", "to_remove.md": "bye"})
    new_dir = _make_context_dir(tmp_path, "new", {"old.md": "old"})

    old = snapshotter.take_snapshot(old_dir)
    new = snapshotter.take_snapshot(new_dir)

    result = snapshotter.diff(new, old)
    removed = [d for d in result.file_diffs if d.status == "removed"]
    assert len(removed) == 1
    assert removed[0].path == "to_remove.md"


def test_diff_modified_files(snapshotter, tmp_path: Path):
    """Test diff detects modified files."""
    old_dir = _make_context_dir(tmp_path, "old", {"file.md": "old content"})
    new_dir = _make_context_dir(tmp_path, "new", {"file.md": "new content"})

    old = snapshotter.take_snapshot(old_dir)
    new = snapshotter.take_snapshot(new_dir)

    result = snapshotter.diff(new, old)
    modified = [d for d in result.file_diffs if d.status == "modified"]
    assert len(modified) == 1
    assert modified[0].path == "file.md"
    assert modified[0].lines_added > 0


def test_diff_unchanged(snapshotter, tmp_path: Path):
    """Test diff detects unchanged files."""
    old_dir = _make_context_dir(tmp_path, "old", {"file.md": "content"})
    new_dir = _make_context_dir(tmp_path, "new", {"file.md": "content"})

    old = snapshotter.take_snapshot(old_dir)
    new = snapshotter.take_snapshot(new_dir)

    result = snapshotter.diff(new, old)
    unchanged = [d for d in result.file_diffs if d.status == "unchanged"]
    assert len(unchanged) == 1


def test_save_and_load_snapshot(snapshotter, tmp_path: Path):
    """Test saving and loading a snapshot."""
    ctx_dir = _make_context_dir(tmp_path, "context1", {"test.md": "content"})
    snapshot = snapshotter.take_snapshot(ctx_dir)

    saved_path = snapshotter.save_snapshot(snapshot, name="test-snap")
    assert saved_path.exists()

    loaded = snapshotter.load_snapshot("test-snap")
    assert loaded is not None
    assert "test.md" in loaded.files


def test_diff_with_no_old_snapshot(snapshotter, tmp_path: Path):
    """Test diff when there's no old snapshot (all files are new)."""
    ctx_dir = _make_context_dir(tmp_path, "context1", {
        "file1.md": "content1",
        "file2.md": "content2",
    })
    new = snapshotter.take_snapshot(ctx_dir)
    result = snapshotter.diff(new, None)

    added = [d for d in result.file_diffs if d.status == "added"]
    assert len(added) == 2


def test_list_snapshots(snapshotter, tmp_path: Path):
    """Test listing snapshots."""
    ctx_dir = _make_context_dir(tmp_path, "context1", {"test.md": "content"})
    snapshot = snapshotter.take_snapshot(ctx_dir)

    snapshotter.save_snapshot(snapshot, name="snap1")
    snapshotter.save_snapshot(snapshot, name="snap2")

    snapshots = snapshotter.list_snapshots()
    assert len(snapshots) == 2
