"""Project structure analysis."""
from __future__ import annotations

from pathlib import Path
from typing import Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from .core import CodebaseAnalysis


# Common test directory/file patterns
TEST_PATTERNS = {
    "tests", "test", "__tests__", "spec", "specs",
    "test_*.py", "*_test.py", "*.test.js", "*.test.ts",
    "*.spec.js", "*.spec.ts", "*Test.java", "*Tests.java",
}

# Common docs paths
DOC_PATTERNS = {
    "docs", "doc", "documentation", "wiki",
    "README.md", "readme.md", "README.rst",
}

# CI configs
CI_PATTERNS = {
    ".github/workflows", ".gitlab-ci.yml", ".circleci",
    "azure-pipelines.yml", "Jenkinsfile", ".travis.yml",
    "bitbucket-pipelines.yml",
}

# Docker patterns
DOCKER_PATTERNS = {
    "Dockerfile", "docker-compose.yml", "docker-compose.yaml",
    "Dockerfile.dev", "Dockerfile.prod",
}


def analyze_structure(root: Path, analysis: CodebaseAnalysis) -> Dict[str, any]:
    """Analyze the project's structure."""
    result = {
        "type": "unknown",
        "has_tests": False,
        "has_docs": False,
        "has_ci": False,
        "has_docker": False,
    }

    # Check for tests
    result["has_tests"] = _has_tests(root)

    # Check for docs
    result["has_docs"] = _has_docs(root)

    # Check for CI
    result["has_ci"] = _has_ci(root)

    # Check for Docker
    result["has_docker"] = _has_docker(root)

    # Determine structure type
    result["type"] = _detect_structure_type(root, analysis)

    return result


def _has_tests(root: Path) -> bool:
    """Detect if the project has a test suite."""
    test_dirs = ["tests", "test", "__tests__", "spec", "specs"]
    for td in test_dirs:
        if (root / td).is_dir():
            return True

    # Check for test files in root
    for pattern in ["test_*.py", "*_test.py"]:
        if list(root.glob(pattern)):
            return True
    for pattern in ["*.test.js", "*.test.ts", "*.spec.js", "*.spec.ts"]:
        if list(root.glob(pattern)):
            return True
    if list(root.glob("*Test.java")) or list(root.glob("*Tests.java")):
        return True

    return False


def _has_docs(root: Path) -> bool:
    """Detect if the project has documentation."""
    doc_dirs = ["docs", "doc", "documentation", "wiki"]
    for dd in doc_dirs:
        if (root / dd).is_dir():
            return True

    for name in ["README.md", "README.rst", "readme.md"]:
        if (root / name).exists():
            return True

    return False


def _has_ci(root: Path) -> bool:
    """Detect if the project has CI/CD config."""
    ci_paths = [
        root / ".github" / "workflows",
        root / ".gitlab-ci.yml",
        root / ".circleci",
        root / "azure-pipelines.yml",
        root / "Jenkinsfile",
        root / ".travis.yml",
    ]
    return any(p.exists() for p in ci_paths)


def _has_docker(root: Path) -> bool:
    """Detect if the project uses Docker."""
    docker_files = ["Dockerfile", "docker-compose.yml", "docker-compose.yaml"]
    return any((root / f).exists() for f in docker_files)


def _detect_structure_type(root: Path, analysis: CodebaseAnalysis) -> str:
    """Detect the structure type of the project."""
    # Monorepo indicators
    monorepo_markers = [
        "packages", "apps", "libs", "services",
        "pnpm-workspace.yaml", "lerna.json", "nx.json",
        "turbo.json", ".gitmodules",
    ]
    for marker in monorepo_markers:
        if (root / marker).exists():
            # Check if it has multiple packages
            if marker in {"packages", "apps", "services"}:
                pkg_dir = root / marker
                if pkg_dir.is_dir() and len([x for x in pkg_dir.iterdir() if x.is_dir()]) > 1:
                    return "monorepo"
            else:
                return "monorepo"

    # Library indicators
    library_indicators = []
    if "Python" in analysis.languages:
        pyproject = root / "pyproject.toml"
        if pyproject.exists():
            try:
                import tomllib
                data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
                if data.get("project", {}).get("name"):
                    library_indicators.append(True)
            except Exception:
                pass

    package_json = root / "package.json"
    if package_json.exists():
        try:
            import json
            data = json.loads(package_json.read_text(encoding="utf-8"))
            if data.get("main") or data.get("module") or data.get("exports"):
                library_indicators.append(True)
        except Exception:
            pass

    cargo_toml = root / "Cargo.toml"
    if cargo_toml.exists():
        try:
            content = cargo_toml.read_text(encoding="utf-8")
            if "[lib]" in content:
                library_indicators.append(True)
        except Exception:
            pass

    if library_indicators and analysis.entry_points:
        return "mixed"  # library + service
    elif library_indicators:
        return "library"

    # Microservice indicators
    if analysis.has_docker and "Dockerfile" in str(list(root.glob("**/Dockerfile"))):
        dockerfiles = list(root.glob("**/Dockerfile"))
        if len(dockerfiles) > 1:
            return "microservice"

    # Default
    return "monolith"
