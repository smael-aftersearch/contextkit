"""Tests for the server/dashboard module."""
import json
import pytest
from pathlib import Path
from urllib.parse import urlencode

from contextkit.server import DashboardHandler, start_server


def test_dashboard_handler_serves_html():
    """Test that the dashboard serves HTML."""
    # Just verify the HTML template exists
    from contextkit.server import DASHBOARD_HTML
    assert "<html" in DASHBOARD_HTML
    assert "contextkit Dashboard" in DASHBOARD_HTML


def test_dashboard_detects_format(tmp_path: Path):
    """Test format detection in dashboard."""
    from contextkit.server import DashboardHandler

    # Create a temporary context dir
    DashboardHandler.context_dir = tmp_path
    handler = DashboardHandler.__new__(DashboardHandler)

    assert handler._detect_format(tmp_path / ".cursorrules") == "cursor"
    assert handler._detect_format(tmp_path / "CLAUDE.md") == "claude"
    assert handler._detect_format(tmp_path / "copilot-instructions.md") == "copilot"
    assert handler._detect_format(tmp_path / "test.md") == "markdown"


def test_server_can_be_imported():
    """Test that start_server function is importable."""
    assert callable(start_server)


def test_dashboard_html_has_features():
    """Test that dashboard HTML has required features."""
    from contextkit.server import DASHBOARD_HTML

    assert "loadFiles" in DASHBOARD_HTML
    assert "loadFile" in DASHBOARD_HTML
    assert "exportAll" in DASHBOARD_HTML
    assert "copyAll" in DASHBOARD_HTML
    assert "gradient" in DASHBOARD_HTML.lower()