"""Main rule extractor - extracts coding rules using heuristics + optional LLM."""
from __future__ import annotations

import os
import re
import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, TYPE_CHECKING

from rich.console import Console

if TYPE_CHECKING:
    from ..analyzer import CodebaseAnalysis

console = Console()


@dataclass
class ExtractedRule:
    """A single extracted rule."""
    category: str  # 'naming', 'style', 'architecture', 'error_handling', etc.
    rule: str
    evidence: Optional[str] = None  # Why we extracted this rule
    priority: int = 5  # 1-10, higher = more important


@dataclass
class ExtractedRules:
    """Container for all extracted rules."""
    rules: List[ExtractedRule] = field(default_factory=list)

    # Categories
    naming_conventions: List[ExtractedRule] = field(default_factory=list)
    code_style: List[ExtractedRule] = field(default_factory=list)
    architecture: List[ExtractedRule] = field(default_factory=list)
    error_handling: List[ExtractedRule] = field(default_factory=list)
    testing: List[ExtractedRule] = field(default_factory=list)
    imports: List[ExtractedRule] = field(default_factory=list)
    documentation: List[ExtractedRule] = field(default_factory=list)

    def all(self) -> List[ExtractedRule]:
        return self.rules

    def by_category(self, category: str) -> List[ExtractedRule]:
        return [r for r in self.rules if r.category == category]


class RuleExtractor:
    """Extracts coding rules from a codebase analysis."""

    def __init__(
        self,
        analysis: CodebaseAnalysis,
        use_llm: bool = True,
        llm_model: str = "claude-sonnet-4-5",
        verbose: bool = False,
    ):
        self.analysis = analysis
        self.use_llm = use_llm
        self.llm_model = llm_model
        self.verbose = verbose
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")

    def extract(self) -> ExtractedRules:
        """Run rule extraction pipeline."""
        rules = ExtractedRules()

        # 1. Heuristic-based extraction (always runs)
        rules.naming_conventions = self._extract_naming_conventions()
        rules.code_style = self._extract_code_style()
        rules.architecture = self._extract_architecture_rules()
        rules.error_handling = self._extract_error_handling()
        rules.testing = self._extract_testing_rules()
        rules.imports = self._extract_import_rules()
        rules.documentation = self._extract_documentation_rules()

        # 2. LLM-based extraction (if enabled and available)
        if self.use_llm and self.api_key:
            try:
                llm_rules = self._extract_with_llm()
                rules.rules.extend(llm_rules)
            except Exception as e:
                if self.verbose:
                    console.print(f"[yellow]⚠️  LLM extraction failed: {e}[/yellow]")
        elif self.use_llm and not self.api_key and self.verbose:
            console.print(
                "[dim]ℹ️  ANTHROPIC_API_KEY not set, skipping LLM analysis "
                "(use --no-llm to suppress this message)[/dim]"
            )

        # Combine all
        rules.rules = (
            rules.naming_conventions
            + rules.code_style
            + rules.architecture
            + rules.error_handling
            + rules.testing
            + rules.imports
            + rules.documentation
        )

        # Deduplicate
        rules.rules = _deduplicate_rules(rules.rules)

        return rules

    def _extract_naming_conventions(self) -> List[ExtractedRule]:
        """Detect naming conventions from codebase."""
        rules = []
        root = Path(self.analysis.root_path)

        if self.analysis.primary_language == "Python":
            # Analyze Python files
            py_files = [
                f for f in self.analysis.directory_tree if f.endswith(".py")
            ][:20]  # Sample

            snake_count = 0
            camel_count = 0
            for py_file in py_files:
                full_path = root / py_file
                if not full_path.exists():
                    continue
                try:
                    tree = ast.parse(full_path.read_text(encoding="utf-8", errors="ignore"))
                    for node in ast.walk(tree):
                        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                            if re.match(r"^[a-z_][a-z0-9_]*$", node.name):
                                snake_count += 1
                            elif re.match(r"^[A-Z][a-zA-Z0-9]*$", node.name):
                                camel_count += 1
                except Exception:
                    pass

            if snake_count > camel_count * 2:
                rules.append(ExtractedRule(
                    category="naming",
                    rule="Use `snake_case` for functions and variables in Python",
                    evidence=f"Detected {snake_count} snake_case vs {camel_count} CamelCase in functions/classes",
                    priority=8,
                ))
                rules.append(ExtractedRule(
                    category="naming",
                    rule="Use `PascalCase` for Python classes",
                    evidence="Standard Python convention (PEP 8)",
                    priority=8,
                ))

        if "TypeScript" in self.analysis.languages or "JavaScript" in self.analysis.languages:
            # Look for existing configs
            if "ESLint" in self.analysis.lint_configs:
                rules.append(ExtractedRule(
                    category="naming",
                    rule="Follow ESLint configuration for naming conventions",
                    evidence="ESLint config detected in project",
                    priority=7,
                ))

            rules.append(ExtractedRule(
                category="naming",
                rule="Use `camelCase` for variables and functions, `PascalCase` for components and classes",
                evidence="JavaScript/TypeScript standard convention",
                priority=8,
            ))

        if "Go" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="naming",
                rule="Use `PascalCase` for exported types and functions, `camelCase` for unexported",
                evidence="Go standard convention (Effective Go)",
                priority=8,
            ))

        return rules

    def _extract_code_style(self) -> List[ExtractedRule]:
        """Extract code style rules from formatter/linter configs."""
        rules = []
        root = Path(self.analysis.root_path)

        # Formatters
        if "Black" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Format Python code with `black` (line length 88, double quotes)",
                evidence="black configuration detected in pyproject.toml",
                priority=9,
            ))

        if "Ruff" in self.analysis.lint_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Use `ruff` for Python linting and formatting (line length 88 by default)",
                evidence="Ruff configuration detected",
                priority=9,
            ))

        if "Prettier" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Format JS/TS/CSS with `prettier`",
                evidence="Prettier configuration detected",
                priority=9,
            ))

        if "ESLint" in self.analysis.lint_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Follow ESLint rules defined in project configuration",
                evidence="ESLint config file detected",
                priority=8,
            ))

        if "EditorConfig" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Follow `.editorconfig` settings for indentation and line endings",
                evidence=".editorconfig file detected",
                priority=7,
            ))

        if "gofmt" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Format Go code with `gofmt`",
                evidence="Go standard formatter",
                priority=9,
            ))

        if "rustfmt" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="style",
                rule="Format Rust code with `rustfmt`",
                evidence="rustfmt configuration detected",
                priority=9,
            ))

        # Try to detect line length from configs
        pyproject = root / "pyproject.toml"
        if pyproject.exists():
            try:
                import tomllib
                data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
                tool = data.get("tool", {})

                if "black" in tool:
                    line_length = tool["black"].get("line-length")
                    if line_length:
                        rules.append(ExtractedRule(
                            category="style",
                            rule=f"Use line length of {line_length} characters",
                            evidence=f"Detected in pyproject.toml [tool.black]",
                            priority=7,
                        ))
            except Exception:
                pass

        return rules

    def _extract_architecture_rules(self) -> List[ExtractedRule]:
        """Extract architecture-related rules."""
        rules = []

        # Framework-based rules
        for fw in self.analysis.frameworks:
            if fw == "FastAPI":
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use Pydantic models for request/response validation in FastAPI",
                    evidence="FastAPI framework detected",
                    priority=8,
                ))
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use async/await for I/O operations in FastAPI endpoints",
                    evidence="FastAPI best practice",
                    priority=7,
                ))

            elif fw == "Django":
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use Django ORM models in `models.py`, views in `views.py`, URLs in `urls.py`",
                    evidence="Django project structure convention",
                    priority=7,
                ))

            elif fw == "React":
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use functional components with hooks instead of class components",
                    evidence="React modern convention",
                    priority=7,
                ))

            elif fw in ["Next.js", "Nuxt", "SvelteKit", "Remix"]:
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use file-based routing for pages/routes",
                    evidence=f"{fw} convention",
                    priority=7,
                ))

            elif fw in ["Express", "Fastify", "NestJS"]:
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use middleware pattern for request processing",
                    evidence=f"{fw} convention",
                    priority=6,
                ))

            elif fw in ["SQLAlchemy", "GORM", "Diesel", "SQLx", "Prisma", "TypeORM"]:
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use ORM models for database access, avoid raw SQL when possible",
                    evidence=f"{fw} ORM detected",
                    priority=6,
                ))

        # Structure-based rules
        if self.analysis.structure_type == "monorepo":
            rules.append(ExtractedRule(
                category="architecture",
                rule="Keep shared code in a common package, avoid cross-package imports",
                evidence="Monorepo structure detected",
                priority=6,
            ))

        if self.analysis.structure_type == "microservice":
            rules.append(ExtractedRule(
                category="architecture",
                rule="Each service should be independently deployable with its own Dockerfile",
                evidence="Microservice structure detected",
                priority=6,
            ))

        # Java/Kotlin architecture rules
        for fw in self.analysis.frameworks:
            if fw == "Spring Boot":
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use constructor injection over field injection for dependencies in Spring components",
                    evidence="Spring Boot best practice",
                    priority=8,
                ))
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Organize code by feature, not by layer (controller/service/repository per feature)",
                    evidence="Spring Boot modern convention",
                    priority=7,
                ))

        # C#/.NET architecture rules
        for fw in self.analysis.frameworks:
            if fw in ("ASP.NET Core", ".NET Core", ".NET 6", ".NET 7", ".NET 8"):
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Use the Options pattern for configuration in ASP.NET Core",
                    evidence="ASP.NET Core best practice",
                    priority=7,
                ))
                rules.append(ExtractedRule(
                    category="architecture",
                    rule="Prefer async/await for I/O operations in ASP.NET Core",
                    evidence="ASP.NET Core best practice",
                    priority=7,
                ))

        return rules

    def _extract_error_handling(self) -> List[ExtractedRule]:
        """Extract error handling patterns."""
        rules = []
        root = Path(self.analysis.root_path)

        if self.analysis.primary_language == "Python":
            # Check for try/except usage
            py_files = [
                f for f in self.analysis.directory_tree if f.endswith(".py")
            ][:10]

            try_except_count = 0
            bare_except = 0
            for py_file in py_files:
                full_path = root / py_file
                if not full_path.exists():
                    continue
                try:
                    content = full_path.read_text(encoding="utf-8", errors="ignore")
                    try_except_count += content.count("try:")
                    if re.search(r"except\s*:", content):
                        bare_except += 1
                except Exception:
                    pass

            if try_except_count > 5:
                rules.append(ExtractedRule(
                    category="error_handling",
                    rule="Use specific exception types, avoid bare `except:` clauses",
                    evidence=f"Detected {try_except_count} try/except blocks across codebase",
                    priority=7,
                ))

            if "Pydantic" in self.analysis.frameworks:
                rules.append(ExtractedRule(
                    category="error_handling",
                    rule="Use Pydantic for input validation and custom validators",
                    evidence="Pydantic is a dependency",
                    priority=7,
                ))

        if "FastAPI" in self.analysis.frameworks:
            rules.append(ExtractedRule(
                category="error_handling",
                rule="Use HTTPException with proper status codes for API errors in FastAPI",
                evidence="FastAPI best practice",
                priority=7,
            ))

        if self.analysis.primary_language == "Go":
            rules.append(ExtractedRule(
                category="error_handling",
                rule="Always check returned errors explicitly in Go, never use `_` to ignore them",
                evidence="Go standard practice (Effective Go)",
                priority=9,
            ))

        if "Rust" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="error_handling",
                rule="Use `Result<T, E>` for recoverable errors, `panic!` only for unrecoverable cases",
                evidence="Rust best practice",
                priority=8,
            ))

        if "TypeScript" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="error_handling",
                rule="Use try/catch for async operations, prefer typed error responses",
                evidence="TypeScript convention",
                priority=6,
            ))

        if "Java" in self.analysis.languages or "Kotlin" in self.analysis.languages:
            if "Spring Boot" in self.analysis.frameworks:
                rules.append(ExtractedRule(
                    category="error_handling",
                    rule="Use `@ControllerAdvice` + `@ExceptionHandler` for global exception handling in Spring Boot",
                    evidence="Spring Boot best practice",
                    priority=7,
                ))
                rules.append(ExtractedRule(
                    category="error_handling",
                    rule="Use proper HTTP status codes via `ResponseEntity` or `@ResponseStatus`",
                    evidence="Spring Boot convention",
                    priority=6,
                ))

        if "C#" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="error_handling",
                rule="Use exceptions for exceptional cases, prefer `Result` pattern or null returns for expected errors",
                evidence="Modern C# best practice",
                priority=6,
            ))

        return rules

    def _extract_testing_rules(self) -> List[ExtractedRule]:
        """Extract testing-related rules."""
        rules = []

        if self.analysis.has_tests:
            if "pytest" in self.analysis.frameworks or "Python" in self.analysis.languages:
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Write tests using pytest, with files named `test_*.py` or `*_test.py`",
                    evidence="pytest detected in dependencies",
                    priority=7,
                ))
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Use fixtures for test setup, prefer parametrize for multiple inputs",
                    evidence="pytest convention",
                    priority=6,
                ))

            if "Jest" in self.analysis.frameworks:
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Write JS/TS tests with Jest, files named `*.test.js` or `*.spec.js`",
                    evidence="Jest testing framework detected",
                    priority=7,
                ))

            if "Vitest" in self.analysis.frameworks:
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Write JS/TS tests with Vitest, files named `*.test.ts`",
                    evidence="Vitest testing framework detected",
                    priority=7,
                ))

            if "Go" in self.analysis.languages:
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Write Go tests in `*_test.go` files using the standard `testing` package",
                    evidence="Go testing convention",
                    priority=7,
                ))

            if "Playwright" in self.analysis.frameworks:
                rules.append(ExtractedRule(
                    category="testing",
                    rule="Use Playwright for E2E tests, keep them in a separate `e2e/` directory",
                    evidence="Playwright detected",
                    priority=6,
                ))

            if "Java" in self.analysis.languages or "Kotlin" in self.analysis.languages:
                if "JUnit 5" in self.analysis.frameworks or "JUnit" in self.analysis.frameworks:
                    rules.append(ExtractedRule(
                        category="testing",
                        rule="Write tests with JUnit 5, using `@Test`, `@BeforeEach`, `@DisplayName` annotations",
                        evidence="JUnit 5 detected",
                        priority=7,
                    ))
                if "Mockito" in self.analysis.frameworks:
                    rules.append(ExtractedRule(
                        category="testing",
                        rule="Use Mockito for mocking, prefer `@Mock` and `@InjectMocks` annotations",
                        evidence="Mockito detected",
                        priority=6,
                    ))

            if "C#" in self.analysis.languages:
                if "xUnit" in self.analysis.frameworks:
                    rules.append(ExtractedRule(
                        category="testing",
                        rule="Use xUnit for testing, with `[Fact]` and `[Theory]` attributes",
                        evidence="xUnit detected",
                        priority=7,
                    ))
                elif "NUnit" in self.analysis.frameworks:
                    rules.append(ExtractedRule(
                        category="testing",
                        rule="Use NUnit for testing, with `[Test]` and `[TestCase]` attributes",
                        evidence="NUnit detected",
                        priority=7,
                    ))

        return rules

    def _extract_import_rules(self) -> List[ExtractedRule]:
        """Extract import organization rules."""
        rules = []

        if "isort" in self.analysis.format_configs:
            rules.append(ExtractedRule(
                category="imports",
                rule="Sort Python imports with `isort` (stdlib first, then third-party, then local)",
                evidence="isort configuration detected",
                priority=7,
            ))

        if "Python" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="imports",
                rule="Use absolute imports over relative imports in Python",
                evidence="PEP 8 recommendation",
                priority=6,
            ))

        if "Ruff" in self.analysis.lint_configs:
            rules.append(ExtractedRule(
                category="imports",
                rule="Use `ruff` with `I` rules for import sorting",
                evidence="Ruff detected as linter",
                priority=6,
            ))

        if "Java" in self.analysis.languages or "Kotlin" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="imports",
                rule="Avoid wildcard imports (`import foo.*`), use explicit imports",
                evidence="Java/Kotlin best practice",
                priority=6,
            ))

        return rules

    def _extract_documentation_rules(self) -> List[ExtractedRule]:
        """Extract documentation rules."""
        rules = []

        if self.analysis.has_docs:
            rules.append(ExtractedRule(
                category="documentation",
                rule="Update documentation in `docs/` when adding new features",
                evidence="Documentation directory detected",
                priority=5,
            ))

        if self.analysis.primary_language == "Python":
            rules.append(ExtractedRule(
                category="documentation",
                rule="Write docstrings for all public functions and classes (Google or NumPy style)",
                evidence="PEP 257 convention",
                priority=6,
            ))

        if "TypeScript" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="documentation",
                rule="Use JSDoc comments for exported functions and types",
                evidence="TypeScript convention",
                priority=5,
            ))

        if "Java" in self.analysis.languages or "Kotlin" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="documentation",
                rule="Use Javadoc for all public APIs (classes, methods, fields)",
                evidence="Java/Kotlin convention",
                priority=6,
            ))

        if "C#" in self.analysis.languages:
            rules.append(ExtractedRule(
                category="documentation",
                rule="Use XML doc comments (///) for public APIs",
                evidence="C# convention",
                priority=5,
            ))

        return rules

    def _extract_with_llm(self) -> List[ExtractedRule]:
        """Extract additional rules using LLM analysis."""
        # Lazy import to avoid requiring anthropic if not used
        try:
            from anthropic import Anthropic
        except ImportError:
            if self.verbose:
                console.print("[yellow]⚠️  anthropic package not installed[/yellow]")
            return []

        client = Anthropic(api_key=self.api_key)

        # Prepare context
        context = f"""Analyze this codebase and extract 5-10 specific coding rules/conventions.

Project: {self.analysis.project_name}
Description: {self.analysis.description or 'N/A'}
Primary language: {self.analysis.primary_language or 'N/A'}
Frameworks: {', '.join(self.analysis.frameworks) or 'N/A'}
Linters: {', '.join(self.analysis.lint_configs) or 'N/A'}
Formatters: {', '.join(self.analysis.format_configs) or 'N/A'}
Structure: {self.analysis.structure_type}
Source files: {self.analysis.total_source_files}
Total lines: {self.analysis.total_lines:,}

Sample files:
{chr(10).join(self.analysis.directory_tree[:30])}

README excerpt:
{(self.analysis.readme_content or '')[:1500]}

Return rules in this exact format, one per line:
CATEGORY | RULE | EVIDENCE

Where:
- CATEGORY is one of: naming, style, architecture, error_handling, testing, imports, documentation
- RULE is a clear, actionable rule (e.g., "Use snake_case for Python functions")
- EVIDENCE is a short reason why (e.g., "Detected in 47 of 50 functions")

Focus on rules specific to THIS codebase, not generic best practices.
Only return rules, no preamble or explanation."""

        try:
            message = client.messages.create(
                model=self.llm_model,
                max_tokens=2000,
                messages=[{"role": "user", "content": context}],
            )

            # Parse response
            rules = []
            response_text = message.content[0].text.strip()

            for line in response_text.split("\n"):
                line = line.strip()
                if not line or "|" not in line:
                    continue
                parts = [p.strip() for p in line.split("|")]
                if len(parts) >= 2:
                    category = parts[0].lower()
                    rule_text = parts[1]
                    evidence = parts[2] if len(parts) > 2 else None
                    rules.append(ExtractedRule(
                        category=category,
                        rule=rule_text,
                        evidence=evidence,
                        priority=7,  # LLM-extracted rules get medium-high priority
                    ))

            return rules
        except Exception as e:
            if self.verbose:
                console.print(f"[yellow]⚠️  LLM call failed: {e}[/yellow]")
            return []


def _deduplicate_rules(rules: List[ExtractedRule]) -> List[ExtractedRule]:
    """Remove duplicate rules based on similarity."""
    seen: set[str] = set()
    unique: List[ExtractedRule] = []

    for rule in rules:
        # Normalize for comparison
        key = (rule.category, rule.rule.lower().strip())
        if key not in seen:
            seen.add(key)
            unique.append(rule)

    # Sort by priority (desc), then by category
    unique.sort(key=lambda r: (-r.priority, r.category, r.rule))
    return unique
