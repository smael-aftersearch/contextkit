"""Main codebase analyzer - orchestrates language, framework, and structure detection."""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, List, Optional

from rich.console import Console
from rich.table import Table

from .languages import detect_languages
from .frameworks import detect_frameworks
from .structure import analyze_structure
from .linters import detect_lint_configs

console = Console()


@dataclass
class CodebaseAnalysis:
    """Complete analysis result for a codebase."""

    # Path info
    root_path: str
    project_name: str
    description: Optional[str] = None

    # Languages
    languages: Dict[str, int] = field(default_factory=dict)  # {ext: file_count}
    primary_language: Optional[str] = None

    # Frameworks
    frameworks: List[str] = field(default_factory=list)

    # Structure
    structure_type: str = "unknown"  # monorepo, monolith, microservice, library
    has_tests: bool = False
    has_docs: bool = False
    has_ci: bool = False
    has_docker: bool = False

    # Configs detected
    lint_configs: List[str] = field(default_factory=list)
    format_configs: List[str] = field(default_factory=list)
    package_managers: List[str] = field(default_factory=list)

    # Source code metrics
    total_files: int = 0
    total_source_files: int = 0
    total_lines: int = 0

    # Important files found
    entry_points: List[str] = field(default_factory=list)
    config_files: List[str] = field(default_factory=list)
    doc_files: List[str] = field(default_factory=list)

    # Raw data for later processing
    directory_tree: List[str] = field(default_factory=list)
    readme_content: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)


class CodebaseAnalyzer:
    """Analyzes a codebase to extract its characteristics."""

    # Directories to ignore
    IGNORE_DIRS = {
        "node_modules", "venv", ".venv", "env", ".env",
        "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "dist", "build", "target", "out", "bin", "obj",
        ".git", ".svn", ".hg",
        ".idea", ".vscode", ".vs",
        "vendor", "third_party", "thirdparty",
        ".ai-context",  # Don't re-analyze our output
    }

    # File extensions by language
    LANGUAGE_EXTENSIONS = {
        ".py": "Python",
        ".js": "JavaScript",
        ".jsx": "JavaScript",
        ".ts": "TypeScript",
        ".tsx": "TypeScript",
        ".go": "Go",
        ".rs": "Rust",
        ".java": "Java",
        ".kt": "Kotlin",
        ".rb": "Ruby",
        ".php": "PHP",
        ".cs": "C#",
        ".cpp": "C++",
        ".cc": "C++",
        ".cxx": "C++",
        ".c": "C",
        ".h": "C",
        ".hpp": "C++",
        ".swift": "Swift",
        ".m": "Objective-C",
        ".scala": "Scala",
        ".r": "R",
        ".lua": "Lua",
        ".dart": "Dart",
        ".ex": "Elixir",
        ".exs": "Elixir",
        ".clj": "Clojure",
        ".sh": "Shell",
        ".bash": "Shell",
        ".zsh": "Shell",
        ".sql": "SQL",
    }

    def __init__(self, path: Path, verbose: bool = False):
        self.path = Path(path).resolve()
        self.verbose = verbose

    def analyze(self) -> CodebaseAnalysis:
        """Run the full analysis pipeline."""
        if self.verbose:
            console.print(f"[dim]Analyzing: {self.path}[/dim]")

        if not self.path.exists():
            raise FileNotFoundError(f"Path does not exist: {self.path}")

        if not self.path.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {self.path}")

        analysis = CodebaseAnalysis(
            root_path=str(self.path),
            project_name=self.path.name,
        )

        # Step 1: Walk the directory tree
        self._walk_tree(analysis)

        # Step 2: Detect languages
        analysis.languages = detect_languages(analysis.directory_tree)
        if analysis.languages:
            analysis.primary_language = max(
                analysis.languages.items(), key=lambda x: x[1]
            )[0]

        # Step 3: Detect frameworks
        analysis.frameworks = detect_frameworks(self.path, analysis)

        # Step 4: Analyze structure
        structure_info = analyze_structure(self.path, analysis)
        analysis.structure_type = structure_info["type"]
        analysis.has_tests = structure_info["has_tests"]
        analysis.has_docs = structure_info["has_docs"]
        analysis.has_ci = structure_info["has_ci"]
        analysis.has_docker = structure_info["has_docker"]

        # Step 5: Detect lint/format configs
        lint_info = detect_lint_configs(self.path, analysis)
        analysis.lint_configs = lint_info["linters"]
        analysis.format_configs = lint_info["formatters"]
        analysis.package_managers = lint_info["package_managers"]

        # Step 6: Read README if exists
        analysis.readme_content = self._read_readme()

        # Step 7: Description from README or auto
        analysis.description = self._extract_description(analysis)

        return analysis

    def _walk_tree(self, analysis: CodebaseAnalysis) -> None:
        """Walk the directory tree and collect file information."""
        all_files: List[str] = []
        source_files: List[str] = []
        total_lines = 0

        for item in self.path.rglob("*"):
            if not item.is_file():
                continue

            # Check if any parent dir is in IGNORE_DIRS
            try:
                rel_parts = item.relative_to(self.path).parts
                if any(part in self.IGNORE_DIRS for part in rel_parts):
                    continue
            except ValueError:
                continue

            rel_path = str(item.relative_to(self.path))
            all_files.append(rel_path)

            # Count source lines
            ext = item.suffix.lower()
            if ext in self.LANGUAGE_EXTENSIONS:
                source_files.append(rel_path)
                try:
                    with open(item, "r", encoding="utf-8", errors="ignore") as f:
                        total_lines += sum(1 for _ in f)
                except Exception:
                    pass

            # Categorize files
            rel_lower = rel_path.lower()
            name = item.name.lower()

            # Entry points
            if name in {
                "main.py", "app.py", "server.py", "index.js", "index.ts",
                "main.go", "main.rs", "main.java", "App.java", "Program.cs",
                "index.php", "manage.py",
            }:
                analysis.entry_points.append(rel_path)

            # Config files
            if name in {
                "package.json", "pyproject.toml", "go.mod", "cargo.toml",
                "pom.xml", "build.gradle", "build.gradle.kts",
                "composer.json", "gemfile", ".csproj",
            }:
                analysis.config_files.append(rel_path)

            # Doc files
            if name.endswith(".md") or name.endswith(".rst") or name.endswith(".txt"):
                analysis.doc_files.append(rel_path)

        analysis.total_files = len(all_files)
        analysis.total_source_files = len(source_files)
        analysis.total_lines = total_lines
        analysis.directory_tree = sorted(source_files)[:500]  # Cap for performance

    def _read_readme(self) -> Optional[str]:
        """Find and read README file."""
        readme_names = ["README.md", "README.rst", "README.txt", "README", "readme.md"]
        for name in readme_names:
            readme = self.path / name
            if readme.exists() and readme.is_file():
                try:
                    content = readme.read_text(encoding="utf-8", errors="ignore")
                    # Limit size
                    return content[:5000]
                except Exception:
                    pass
        return None

    def _extract_description(self, analysis: CodebaseAnalysis) -> Optional[str]:
        """Extract a short description from README or package metadata."""
        # Try pyproject.toml first
        pyproject = self.path / "pyproject.toml"
        if pyproject.exists():
            try:
                import tomllib
                data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
                desc = data.get("project", {}).get("description")
                if desc:
                    return desc
            except Exception:
                pass

        # Try package.json
        package_json = self.path / "package.json"
        if package_json.exists():
            try:
                data = json.loads(package_json.read_text(encoding="utf-8"))
                desc = data.get("description")
                if desc:
                    return desc
            except Exception:
                pass

        # Try README first paragraph
        if analysis.readme_content:
            lines = analysis.readme_content.split("\n")
            for line in lines:
                line = line.strip()
                if line and not line.startswith("#") and not line.startswith("!["):
                    if len(line) > 20:
                        return line[:300]
        return None

    def print_summary(self, analysis: CodebaseAnalysis) -> None:
        """Print a rich summary table of the analysis."""
        table = Table(title=f"📦 {analysis.project_name}", show_header=True)
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Root", str(analysis.root_path))
        table.add_row("Description", analysis.description or "[dim]none[/dim]")
        table.add_row("Primary language", analysis.primary_language or "[dim]none[/dim]")
        table.add_row("All languages", ", ".join(analysis.languages.keys()) or "[dim]none[/dim]")
        table.add_row("Frameworks", ", ".join(analysis.frameworks) or "[dim]none[/dim]")
        table.add_row("Structure", analysis.structure_type)
        table.add_row("Source files", str(analysis.total_source_files))
        table.add_row("Total lines", f"{analysis.total_lines:,}")
        table.add_row("Has tests", "✅" if analysis.has_tests else "❌")
        table.add_row("Has docs", "✅" if analysis.has_docs else "❌")
        table.add_row("Has CI", "✅" if analysis.has_ci else "❌")
        table.add_row("Has Docker", "✅" if analysis.has_docker else "❌")
        table.add_row("Linters", ", ".join(analysis.lint_configs) or "[dim]none[/dim]")
        table.add_row("Formatters", ", ".join(analysis.format_configs) or "[dim]none[/dim]")
        table.add_row("Package managers", ", ".join(analysis.package_managers) or "[dim]none[/dim]")

        console.print(table)
