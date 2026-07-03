# Contributing to contextkit

First off, thank you for considering contributing to contextkit! 🎉

It's people like you that make contextkit such a great tool. We welcome any type of contribution:

- 🐛 Bug reports
- 💡 Feature requests
- 📝 Documentation improvements
- 🧪 Tests
- 🌐 New language/framework support
- 🔧 Code improvements
- 💬 Spreading the word

## Quick Start

```bash
# 1. Fork & clone
git clone https://github.com/YOUR-USERNAME/contextkit.git
cd contextkit

# 2. Create a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# 3. Install in development mode
pip install -e ".[dev]"

# 4. Run tests to make sure everything works
pytest tests/ -v

# 5. Create your feature branch
git checkout -b feature/my-awesome-feature

# 6. Make your changes and add tests

# 7. Run tests again
pytest tests/ -v

# 8. Lint and format
ruff check contextkit/
black contextkit/

# 9. Commit and push
git commit -m "Add awesome feature"
git push origin feature/my-awesome-feature

# 10. Open a Pull Request
```

## Development Setup

### Requirements

- Python 3.10 or higher
- pip

### Optional Tools

- `ruff` - Linting
- `black` - Formatting
- `mypy` - Type checking
- `pytest` - Testing

All of these are installed with `pip install -e ".[dev]"`.

## Project Structure

```
contextkit/
├── contextkit/
│   ├── cli.py              # Typer CLI entry point
│   ├── analyzer/           # Codebase analysis
│   ├── extractor/          # Rule extraction
│   ├── generator/          # Documentation generation
│   ├── exporter/           # Multi-format export
│   ├── aggregator.py       # Knowledge aggregation
│   └── analytics.py        # Token usage analytics
├── tests/                  # Test suite
├── docs/                   # Documentation
├── pyproject.toml          # Project configuration
└── README.md
```

## Adding Support for a New Language/Framework

We love contributions that add support for new languages and frameworks!

### Example: Adding framework detection for X

Edit `contextkit/analyzer/frameworks.py`:

```python
def _detect_python_frameworks(root: Path) -> List[str]:
    # ... existing code ...
    patterns = {
        # ... existing patterns ...
        "your-framework-name": "YourFramework",
    }
```

Then add tests in `tests/test_analyzer.py`:

```python
def test_analyzer_detects_your_framework(framework_sample: Path):
    analyzer = CodebaseAnalyzer(framework_sample)
    analysis = analyzer.analyze()
    assert "YourFramework" in analysis.frameworks
```

## Coding Style

We use:
- **Black** for code formatting (line length 100)
- **Ruff** for linting
- **Type hints** for all public functions

Before submitting a PR, run:

```bash
black contextkit/
ruff check contextkit/ --fix
```

## Testing

We use `pytest`. Tests live in the `tests/` directory.

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=contextkit --cov-report=term-missing

# Run a specific test
pytest tests/test_analyzer.py::test_analyzer_detects_python -v

# Run with verbose output
pytest -v
```

### Writing Tests

- Use descriptive test names: `test_extractor_finds_python_naming_conventions`
- Use fixtures from `conftest.py` when possible
- Add a docstring to each test
- Test both happy path and edge cases

## Commit Messages

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Test changes
- `refactor:` - Code refactoring
- `chore:` - Build/tooling changes

Examples:
- `feat: add Rust framework detection`
- `fix: handle missing pyproject.toml gracefully`
- `docs: update README with new CLI options`

## Pull Request Process

1. Make sure all tests pass
2. Update the README if you've added new features
3. Add tests for your changes
4. Make sure the code is formatted with `black` and passes `ruff`
5. Update the CHANGELOG.md (under "Unreleased")
6. Open a PR with a clear description of what you did and why

## Reporting Bugs

Found a bug? Please open an issue with:

1. **Clear title** - "Analyzer crashes on large monorepo"
2. **Steps to reproduce** - exact commands to run
3. **Expected behavior** - what should happen
4. **Actual behavior** - what actually happens
5. **Environment** - OS, Python version, contextkit version
6. **Output** - full output of `contextkit init . -v`

## Feature Requests

We love feature requests! Please include:

1. **Problem** - What problem does this solve?
2. **Proposed solution** - How would you implement it?
3. **Alternatives** - What else did you consider?
4. **Use case** - How would you use this?

## Questions?

- 💬 [GitHub Discussions](https://github.com/itsurge/contextkit/discussions)
- 🐛 [GitHub Issues](https://github.com/itsurge/contextkit/issues)
- 📧 contextkit@example.com

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
