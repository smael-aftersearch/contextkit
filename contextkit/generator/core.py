"""Generate documentation from codebase analysis."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, TYPE_CHECKING

from rich.console import Console

if TYPE_CHECKING:
    from ..analyzer import CodebaseAnalysis
    from ..extractor import ExtractedRules

console = Console()


@dataclass
class GeneratedDoc:
    """A single generated documentation section."""
    title: str
    content: str
    category: str  # 'overview', 'architecture', 'api', 'setup', 'conventions'


class DocGenerator:
    """Generates structured documentation from codebase analysis."""

    def __init__(self, analysis: CodebaseAnalysis, rules: ExtractedRules, verbose: bool = False):
        self.analysis = analysis
        self.rules = rules
        self.verbose = verbose

    def generate(self) -> List[GeneratedDoc]:
        """Generate all documentation sections."""
        docs: List[GeneratedDoc] = []

        # 1. Project overview
        docs.append(self._generate_overview())

        # 2. Architecture
        docs.append(self._generate_architecture())

        # 3. Setup instructions
        docs.append(self._generate_setup())

        # 4. Tech stack
        docs.append(self._generate_tech_stack())

        # 5. Conventions (from extracted rules)
        docs.append(self._generate_conventions())

        # 6. API surface (if detectable)
        api_doc = self._generate_api_surface()
        if api_doc:
            docs.append(api_doc)

        return docs

    def _generate_overview(self) -> GeneratedDoc:
        """Generate project overview."""
        content = f"""# {self.analysis.project_name}

{self.analysis.description or 'A software project.'}

## Quick Stats

- **Primary language:** {self.analysis.primary_language or 'N/A'}
- **Source files:** {self.analysis.total_source_files}
- **Total lines:** {self.analysis.total_lines:,}
- **Project type:** {self.analysis.structure_type}
- **Has tests:** {'✅' if self.analysis.has_tests else '❌'}
- **Has CI/CD:** {'✅' if self.analysis.has_ci else '❌'}
- **Has Docker:** {'✅' if self.analysis.has_docker else '❌'}
"""
        return GeneratedDoc(
            title="Project Overview",
            content=content,
            category="overview",
        )

    def _generate_architecture(self) -> GeneratedDoc:
        """Generate architecture documentation."""
        content = f"""# Architecture

## Structure Type

This is a **{self.analysis.structure_type}** project.

## Languages

"""
        if self.analysis.languages:
            for lang, count in list(self.analysis.languages.items())[:10]:
                content += f"- {lang}: {count} files\n"
        else:
            content += "No languages detected.\n"

        content += "\n## Frameworks & Libraries\n\n"
        if self.analysis.frameworks:
            for fw in self.analysis.frameworks:
                content += f"- {fw}\n"
        else:
            content += "No frameworks detected.\n"

        content += "\n## Directory Layout\n\n"
        content += "Key files and directories:\n\n"
        for f in self.analysis.entry_points[:5]:
            content += f"- `{f}` (entry point)\n"
        for f in self.analysis.config_files[:5]:
            content += f"- `{f}` (config)\n"
        if self.analysis.has_tests:
            content += "- `tests/` (test suite)\n"
        if self.analysis.has_docs:
            content += "- `docs/` (documentation)\n"
        if self.analysis.has_docker:
            content += "- `Dockerfile` (container config)\n"
        if self.analysis.has_ci:
            content += "- `.github/workflows/` (CI/CD)\n"

        return GeneratedDoc(
            title="Architecture",
            content=content,
            category="architecture",
        )

    def _generate_setup(self) -> GeneratedDoc:
        """Generate setup instructions."""
        content = "# Setup & Development\n\n"

        # Detect package manager
        if "uv" in self.analysis.package_managers:
            content += "## Python (uv)\n\n"
            content += "```bash\n"
            content += "uv venv\n"
            content += "uv pip install -e .\n"
            content += "```\n\n"
        elif "Poetry" in self.analysis.package_managers:
            content += "## Python (Poetry)\n\n"
            content += "```bash\n"
            content += "poetry install\n"
            content += "poetry shell\n"
            content += "```\n\n"
        elif "Pipenv" in self.analysis.package_managers:
            content += "## Python (Pipenv)\n\n"
            content += "```bash\n"
            content += "pipenv install\n"
            content += "pipenv shell\n"
            content += "```\n\n"
        elif "Python" in self.analysis.languages:
            content += "## Python\n\n"
            content += "```bash\n"
            content += "python -m venv venv\n"
            content += "source venv/bin/activate  # or `venv\\Scripts\\activate` on Windows\n"
            content += "pip install -r requirements.txt\n"
            content += "```\n\n"

        if "pnpm" in self.analysis.package_managers:
            content += "## Node.js (pnpm)\n\n"
            content += "```bash\n"
            content += "pnpm install\n"
            content += "pnpm dev\n"
            content += "```\n\n"
        elif "Yarn" in self.analysis.package_managers:
            content += "## Node.js (Yarn)\n\n"
            content += "```bash\n"
            content += "yarn install\n"
            content += "yarn dev\n"
            content += "```\n\n"
        elif "npm" in self.analysis.package_managers:
            content += "## Node.js (npm)\n\n"
            content += "```bash\n"
            content += "npm install\n"
            content += "npm run dev\n"
            content += "```\n\n"

        if "Go modules" in self.analysis.package_managers:
            content += "## Go\n\n"
            content += "```bash\n"
            content += "go mod download\n"
            content += "go run main.go\n"
            content += "```\n\n"

        if "Cargo" in self.analysis.package_managers:
            content += "## Rust (Cargo)\n\n"
            content += "```bash\n"
            content += "cargo build\n"
            content += "cargo run\n"
            content += "```\n\n"

        if self.analysis.has_docker:
            content += "## Docker\n\n"
            content += "```bash\n"
            if (Path(self.analysis.root_path) / "docker-compose.yml").exists() or \
               (Path(self.analysis.root_path) / "docker-compose.yaml").exists():
                content += "docker-compose up\n"
            else:
                content += "docker build -t " + self.analysis.project_name.lower().replace(" ", "-") + " .\n"
                content += "docker run -p 8000:8000 " + self.analysis.project_name.lower().replace(" ", "-") + "\n"
            content += "```\n\n"

        # Test command
        if self.analysis.has_tests:
            content += "## Testing\n\n"
            if "pytest" in self.analysis.frameworks or "Python" in self.analysis.languages:
                content += "```bash\npytest\n```\n\n"
            if "Jest" in self.analysis.frameworks or "Vitest" in self.analysis.frameworks:
                content += "```bash\nnpm test\n```\n\n"
            if "Go" in self.analysis.languages:
                content += "```bash\ngo test ./...\n```\n\n"

        return GeneratedDoc(
            title="Setup & Development",
            content=content,
            category="setup",
        )

    def _generate_tech_stack(self) -> GeneratedDoc:
        """Generate tech stack summary."""
        content = "# Tech Stack\n\n"

        if self.analysis.languages:
            content += "## Languages\n\n"
            for lang, count in self.analysis.languages.items():
                content += f"- **{lang}** ({count} files)\n"
            content += "\n"

        if self.analysis.frameworks:
            content += "## Frameworks & Major Libraries\n\n"
            for fw in self.analysis.frameworks:
                content += f"- {fw}\n"
            content += "\n"

        if self.analysis.lint_configs:
            content += "## Linters\n\n"
            for linter in self.analysis.lint_configs:
                content += f"- {linter}\n"
            content += "\n"

        if self.analysis.format_configs:
            content += "## Formatters\n\n"
            for fmt in self.analysis.format_configs:
                content += f"- {fmt}\n"
            content += "\n"

        if self.analysis.package_managers:
            content += "## Package Managers\n\n"
            for pm in self.analysis.package_managers:
                content += f"- {pm}\n"
            content += "\n"

        return GeneratedDoc(
            title="Tech Stack",
            content=content,
            category="architecture",
        )

    def _generate_conventions(self) -> GeneratedDoc:
        """Generate coding conventions from extracted rules."""
        content = "# Coding Conventions\n\n"
        content += "These rules are auto-detected from the codebase. Follow them when writing or modifying code.\n\n"

        # Group by category
        by_cat: Dict[str, List] = {}
        for rule in self.rules.all():
            by_cat.setdefault(rule.category, []).append(rule)

        category_titles = {
            "naming": "## Naming Conventions",
            "style": "## Code Style",
            "architecture": "## Architecture",
            "error_handling": "## Error Handling",
            "testing": "## Testing",
            "imports": "## Imports",
            "documentation": "## Documentation",
        }

        category_order = [
            "naming", "style", "architecture", "error_handling",
            "testing", "imports", "documentation",
        ]

        for cat in category_order:
            if cat in by_cat:
                content += category_titles.get(cat, f"## {cat.title()}") + "\n\n"
                for rule in by_cat[cat]:
                    content += f"- {rule.rule}"
                    if rule.evidence:
                        content += f" _{rule.evidence}_"
                    content += "\n"
                content += "\n"

        return GeneratedDoc(
            title="Coding Conventions",
            content=content,
            category="conventions",
        )

    def _generate_api_surface(self) -> Optional[GeneratedDoc]:
        """Try to detect API surface (FastAPI, Express, etc.)."""
        # FastAPI
        if "FastAPI" in self.analysis.frameworks:
            routes = self._extract_fastapi_routes()
            if routes:
                content = "# API Endpoints\n\n"
                content += "Detected FastAPI routes:\n\n"
                content += "| Method | Path | File |\n"
                content += "|--------|------|------|\n"
                for method, path, file in routes[:50]:
                    content += f"| {method} | `{path}` | `{file}` |\n"
                return GeneratedDoc(
                    title="API Endpoints",
                    content=content,
                    category="api",
                )

        # Express
        if "Express" in self.analysis.frameworks or "Fastify" in self.analysis.frameworks:
            routes = self._extract_express_routes()
            if routes:
                content = "# API Endpoints\n\n"
                content += "Detected Express/Fastify routes:\n\n"
                content += "| Method | Path | File |\n"
                content += "|--------|------|------|\n"
                for method, path, file in routes[:50]:
                    content += f"| {method} | `{path}` | `{file}` |\n"
                return GeneratedDoc(
                    title="API Endpoints",
                    content=content,
                    category="api",
                )

        return None

    def _extract_fastapi_routes(self) -> List[tuple]:
        """Extract FastAPI routes from source files."""
        routes = []
        root = Path(self.analysis.root_path)

        for file_path in self.analysis.directory_tree:
            if not file_path.endswith(".py"):
                continue
            full_path = root / file_path
            if not full_path.exists():
                continue
            try:
                content = full_path.read_text(encoding="utf-8", errors="ignore")
                # Match @app.get("/path"), @router.post("/path"), etc.
                pattern = r'@(?:\w+)\.(get|post|put|delete|patch|head|options)\(\s*["\']([^"\']+)["\']'
                for match in re.finditer(pattern, content, re.IGNORECASE):
                    method = match.group(1).upper()
                    path = match.group(2)
                    routes.append((method, path, file_path))
            except Exception:
                pass

        return routes

    def _extract_express_routes(self) -> List[tuple]:
        """Extract Express routes from source files."""
        routes = []
        root = Path(self.analysis.root_path)

        for file_path in self.analysis.directory_tree:
            if not file_path.endswith((".js", ".ts")):
                continue
            full_path = root / file_path
            if not full_path.exists():
                continue
            try:
                content = full_path.read_text(encoding="utf-8", errors="ignore")
                # Match app.get("/path", ...) or router.post("/path", ...)
                pattern = r'\.(get|post|put|delete|patch)\(\s*["\']([^"\']+)["\']'
                for match in re.finditer(pattern, content, re.IGNORECASE):
                    method = match.group(1).upper()
                    path = match.group(2)
                    routes.append((method, path, file_path))
            except Exception:
                pass

        return routes
