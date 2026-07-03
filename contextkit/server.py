"""Local web dashboard for contextkit."""
from __future__ import annotations

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Optional

from rich.console import Console

console = Console()


DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>contextkit Dashboard</title>
  <style>
    * { margin: 0; padding: 0; box-sizing: border-box; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
      background: #0a0a0f;
      color: #e5e7eb;
      line-height: 1.6;
      padding: 40px 20px;
    }
    .container { max-width: 1100px; margin: 0 auto; }
    header {
      display: flex;
      align-items: center;
      gap: 16px;
      margin-bottom: 40px;
      padding-bottom: 24px;
      border-bottom: 1px solid #1f1f2e;
    }
    .logo {
      width: 48px;
      height: 48px;
      background: linear-gradient(135deg, #6366f1, #8b5cf6);
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: bold;
      color: white;
    }
    h1 {
      font-size: 28px;
      background: linear-gradient(90deg, #a78bfa, #60a5fa);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .subtitle { color: #71717a; font-size: 14px; }

    .stats {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 32px;
    }
    .stat {
      background: #11111a;
      border: 1px solid #1f1f2e;
      border-radius: 12px;
      padding: 24px;
    }
    .stat-label {
      color: #71717a;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 8px;
    }
    .stat-value {
      font-size: 28px;
      font-weight: 800;
      background: linear-gradient(90deg, #a78bfa, #60a5fa);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .section {
      background: #11111a;
      border: 1px solid #1f1f2e;
      border-radius: 12px;
      padding: 24px;
      margin-bottom: 16px;
    }
    .section h2 {
      font-size: 18px;
      margin-bottom: 16px;
      color: #fafafa;
    }

    .file-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
      gap: 12px;
    }
    .file-card {
      background: #0a0a0f;
      border: 1px solid #1f1f2e;
      border-radius: 8px;
      padding: 14px;
      cursor: pointer;
      transition: all 0.2s;
    }
    .file-card:hover {
      background: #1f1f2e;
      border-color: #8b5cf6;
    }
    .file-path {
      font-family: monospace;
      font-size: 13px;
      color: #a78bfa;
      margin-bottom: 6px;
      word-break: break-all;
    }
    .file-meta {
      display: flex;
      justify-content: space-between;
      font-size: 11px;
      color: #71717a;
    }
    .file-format {
      background: rgba(139, 92, 246, 0.2);
      padding: 2px 6px;
      border-radius: 4px;
    }

    .toolbar {
      display: flex;
      gap: 8px;
      margin-bottom: 16px;
    }
    button {
      padding: 8px 14px;
      background: #1f1f2e;
      color: #e5e7eb;
      border: 1px solid #2f2f3e;
      border-radius: 6px;
      cursor: pointer;
      font-size: 13px;
      transition: all 0.2s;
    }
    button:hover { background: #2f2f3e; }
    button.primary {
      background: linear-gradient(90deg, #6366f1, #8b5cf6);
      border: none;
      color: white;
    }

    .preview {
      background: #0a0a0f;
      border: 1px solid #1f1f2e;
      border-radius: 8px;
      padding: 16px;
      margin-top: 16px;
      max-height: 500px;
      overflow: auto;
    }
    .preview pre {
      font-family: monospace;
      font-size: 13px;
      color: #d1d5db;
      white-space: pre-wrap;
      word-break: break-word;
    }

    .empty {
      text-align: center;
      padding: 40px;
      color: #71717a;
    }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="logo">C</div>
      <div>
        <h1>contextkit Dashboard</h1>
        <div class="subtitle">Local web UI for browsing AI context files</div>
      </div>
    </header>

    <div class="stats" id="stats">
      <div class="stat">
        <div class="stat-label">Files</div>
        <div class="stat-value" id="stat-files">0</div>
      </div>
      <div class="stat">
        <div class="stat-label">Total Size</div>
        <div class="stat-value" id="stat-size">0 KB</div>
      </div>
      <div class="stat">
        <div class="stat-label">Formats</div>
        <div class="stat-value" id="stat-formats">0</div>
      </div>
      <div class="stat">
        <div class="stat-label">Path</div>
        <div class="stat-value" style="font-size: 14px; word-break: break-all;" id="stat-path">-</div>
      </div>
    </div>

    <div class="section">
      <div class="toolbar">
        <button class="primary" onclick="loadFiles()">🔄 Refresh</button>
        <button onclick="exportAll()">💾 Export All</button>
        <button onclick="copyAll()">📋 Copy All</button>
      </div>
      <h2>📁 Context Files</h2>
      <div class="file-grid" id="file-grid">
        <div class="empty">Loading...</div>
      </div>
    </div>

    <div class="section" id="preview-section" style="display:none">
      <h2>📄 Preview: <span id="preview-name"></span></h2>
      <div class="preview">
        <pre id="preview-content"></pre>
      </div>
    </div>
  </div>

  <script>
    let currentFiles = [];

    async function loadFiles() {
      try {
        const res = await fetch('/api/files');
        const data = await res.json();
        currentFiles = data.files;
        renderFiles(data);
      } catch (err) {
        console.error(err);
      }
    }

    function renderFiles(data) {
      // Update stats
      document.getElementById('stat-files').textContent = data.files.length;
      document.getElementById('stat-size').textContent = formatSize(data.total_size);
      document.getElementById('stat-formats').textContent = new Set(data.files.map(f => f.format)).size;
      document.getElementById('stat-path').textContent = data.path;

      // Render file grid
      const grid = document.getElementById('file-grid');
      if (data.files.length === 0) {
        grid.innerHTML = '<div class="empty">No context files found</div>';
        return;
      }
      grid.innerHTML = data.files.map(f => `
        <div class="file-card" onclick="loadFile('${f.path}')">
          <div class="file-path">${f.path}</div>
          <div class="file-meta">
            <span class="file-format">${f.format}</span>
            <span>${formatSize(f.size)}</span>
          </div>
        </div>
      `).join('');
    }

    async function loadFile(path) {
      try {
        const res = await fetch('/api/file?path=' + encodeURIComponent(path));
        const data = await res.json();
        document.getElementById('preview-section').style.display = 'block';
        document.getElementById('preview-name').textContent = path;
        document.getElementById('preview-content').textContent = data.content;
      } catch (err) {
        console.error(err);
      }
    }

    async function exportAll() {
      try {
        const res = await fetch('/api/export');
        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'context-bundle.md';
        a.click();
      } catch (err) {
        console.error(err);
      }
    }

    async function copyAll() {
      try {
        const res = await fetch('/api/combined');
        const data = await res.json();
        await navigator.clipboard.writeText(data.content);
        alert('Copied to clipboard!');
      } catch (err) {
        console.error(err);
      }
    }

    function formatSize(bytes) {
      if (bytes < 1024) return bytes + ' B';
      if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
      return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
    }

    // Initial load
    loadFiles();
  </script>
</body>
</html>
"""


class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP handler for the dashboard."""

    # Set by start_server
    context_dir: Path = Path(".")

    def log_message(self, format, *args):
        """Override to suppress default logging."""
        pass

    def do_GET(self):
        """Handle GET requests."""
        if self.path == "/" or self.path == "/index.html":
            self._serve_dashboard()
        elif self.path == "/api/files":
            self._serve_files_list()
        elif self.path.startswith("/api/file"):
            self._serve_file_content()
        elif self.path == "/api/export":
            self._serve_export()
        elif self.path == "/api/combined":
            self._serve_combined()
        else:
            self.send_error(404)

    def _serve_dashboard(self):
        """Serve the dashboard HTML."""
        content = DASHBOARD_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _serve_files_list(self):
        """List all context files."""
        files = []
        total_size = 0

        if self.context_dir.exists():
            for file_path in sorted(self.context_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if ".git" in file_path.parts or "__pycache__" in file_path.parts:
                    continue

                rel_path = str(file_path.relative_to(self.context_dir))
                size = file_path.stat().st_size
                total_size += size

                fmt = self._detect_format(file_path)
                files.append({
                    "path": rel_path,
                    "format": fmt,
                    "size": size,
                })

        data = {
            "path": str(self.context_dir),
            "files": files,
            "total_size": total_size,
        }

        content = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content)

    def _serve_file_content(self):
        """Serve a single file's content."""
        from urllib.parse import urlparse, parse_qs
        query = parse_qs(urlparse(self.path).query)
        path = query.get("path", [""])[0]

        if not path:
            self.send_error(400, "Missing path")
            return

        file_path = self.context_dir / path
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "File not found")
            return

        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            self.send_error(500, "Could not read file")
            return

        data = {"path": path, "content": content}
        content_bytes = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content_bytes)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content_bytes)

    def _serve_combined(self):
        """Serve combined content of all files."""
        lines = ["# AI Context Bundle", ""]

        if self.context_dir.exists():
            for file_path in sorted(self.context_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if ".git" in file_path.parts or "__pycache__" in file_path.parts:
                    continue

                rel_path = file_path.relative_to(self.context_dir)
                lines.append(f"---\n## File: `{rel_path}`\n---")
                try:
                    lines.append(file_path.read_text(encoding="utf-8", errors="ignore"))
                except Exception:
                    pass
                lines.append("")

        data = {"content": "\n".join(lines)}
        content_bytes = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content_bytes)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(content_bytes)

    def _serve_export(self):
        """Serve a downloadable bundle."""
        from urllib.parse import urlparse, parse_qs

        lines = ["# AI Context Bundle", ""]

        if self.context_dir.exists():
            for file_path in sorted(self.context_dir.rglob("*")):
                if not file_path.is_file():
                    continue
                if ".git" in file_path.parts or "__pycache__" in file_path.parts:
                    continue

                rel_path = file_path.relative_to(self.context_dir)
                lines.append(f"---\n## File: `{rel_path}`\n---")
                try:
                    lines.append(file_path.read_text(encoding="utf-8", errors="ignore"))
                except Exception:
                    pass
                lines.append("")

        content = "\n".join(lines).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/markdown")
        self.send_header("Content-Disposition", 'attachment; filename="context-bundle.md"')
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _detect_format(self, file_path: Path) -> str:
        """Detect format of a file."""
        name = file_path.name.lower()
        if name == ".cursorrules":
            return "cursor"
        if name == "claude.md":
            return "claude"
        if "copilot-instructions" in name:
            return "copilot"
        if ".continue" in str(file_path):
            return "continue"
        if file_path.suffix == ".md":
            return "markdown"
        return "unknown"


def start_server(context_dir: Path, port: int = 8765, open_browser: bool = True) -> None:
    """Start the local web dashboard server."""
    DashboardHandler.context_dir = context_dir

    server = HTTPServer(("127.0.0.1", port), DashboardHandler)

    console.print()
    console.print(f"[green]🚀 Dashboard running at:[/green] [cyan]http://127.0.0.1:{port}[/cyan]")
    console.print(f"[dim]Serving: {context_dir.absolute()}[/dim]")
    console.print(f"[dim]Press Ctrl+C to stop[/dim]")
    console.print()

    if open_browser:
        def open_browser_delayed():
            import time
            time.sleep(1)
            try:
                webbrowser.open(f"http://127.0.0.1:{port}")
            except Exception:
                pass

        threading.Thread(target=open_browser_delayed, daemon=True).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        console.print("\n[yellow]⏹  Server stopped[/yellow]")
        server.shutdown()