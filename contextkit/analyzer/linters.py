"""Lint, format, and package manager detection."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, TYPE_CHECKING

if TYPE_CHECKING:
    from .core import CodebaseAnalysis


def detect_lint_configs(root: Path, analysis: CodebaseAnalysis) -> Dict[str, List[str]]:
    """Detect lint, format, and package manager configurations."""
    result = {
        "linters": [],
        "formatters": [],
        "package_managers": [],
    }

    # Linters
    linter_files = {
        ".eslintrc": "ESLint",
        ".eslintrc.js": "ESLint",
        ".eslintrc.json": "ESLint",
        ".eslintrc.yaml": "ESLint",
        ".eslintrc.yml": "ESLint",
        "eslint.config.js": "ESLint",
        "eslint.config.mjs": "ESLint",
        ".pylintrc": "Pylint",
        "pylintrc": "Pylint",
        ".flake8": "Flake8",
        "setup.cfg": "Flake8",  # can contain flake8 config
        "ruff.toml": "Ruff",
        ".ruff.toml": "Ruff",
        "biome.json": "Biome",
        ".rubocop.yml": "RuboCop",
        ".golangci.yml": "golangci-lint",
        ".golangci.yaml": "golangci-lint",
        "clippy.toml": "Clippy",
        ".shellcheckrc": "ShellCheck",
        "phpcs.xml": "PHP_CodeSniffer",
    }

    for filename, linter_name in linter_files.items():
        if (root / filename).exists():
            result["linters"].append(linter_name)

    # Formatters
    formatter_files = {
        ".prettierrc": "Prettier",
        ".prettierrc.json": "Prettier",
        ".prettierrc.js": "Prettier",
        ".prettierrc.yaml": "Prettier",
        "prettier.config.js": "Prettier",
        "prettier.config.mjs": "Prettier",
        ".black": "Black",
        "pyproject.toml": "Black",  # often contains black config
        ".isort.cfg": "isort",
        "biome.json": "Biome",
        "rustfmt.toml": "rustfmt",
        ".rustfmt.toml": "rustfmt",
        ".gofmt": "gofmt",
        ".editorconfig": "EditorConfig",
    }

    for filename, formatter_name in formatter_files.items():
        if (root / filename).exists():
            if formatter_name not in result["formatters"]:
                result["formatters"].append(formatter_name)

    # Special: pyproject.toml can have black/isort config
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        try:
            import tomllib
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            tool = data.get("tool", {})

            if "black" in tool and "Black" not in result["formatters"]:
                result["formatters"].append("Black")
            if "isort" in tool and "isort" not in result["formatters"]:
                result["formatters"].append("isort")
            if "ruff" in tool and "Ruff" not in result["linters"]:
                result["linters"].append("Ruff")
            if "mypy" in tool and "mypy" not in result["linters"]:
                result["linters"].append("mypy")
        except Exception:
            pass

    # Package managers
    pkg_files = {
        "package-lock.json": "npm",
        "yarn.lock": "Yarn",
        "pnpm-lock.yaml": "pnpm",
        "bun.lockb": "Bun",
        "Cargo.lock": "Cargo",
        "go.sum": "Go modules",
        "Pipfile.lock": "Pipenv",
        "poetry.lock": "Poetry",
        "uv.lock": "uv",
        "composer.lock": "Composer",
        "Gemfile.lock": "Bundler",
    }

    for filename, pm_name in pkg_files.items():
        if (root / filename).exists():
            result["package_managers"].append(pm_name)

    # Also check for package.json manifest itself
    if (root / "package.json").exists() and not result["package_managers"]:
        result["package_managers"].append("npm")

    # Deduplicate
    result["linters"] = sorted(set(result["linters"]))
    result["formatters"] = sorted(set(result["formatters"]))
    result["package_managers"] = sorted(set(result["package_managers"]))

    return result
