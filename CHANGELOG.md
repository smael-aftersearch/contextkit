# Changelog

All notable changes to contextkit will be documented in this file.

## [0.4.0] - 2026-07-03

### 🎉 Major Feature Release: UX & Tooling

This release focuses on **developer experience** with a local web UI, interactive setup, and powerful sharing tools.

#### New Commands

- **`contextkit serve`** — Local web dashboard to browse, preview, and download AI context files.
- **`contextkit benchmark`** — Performance benchmarks with mean/median/min/max/std-dev for each pipeline step.
- **`contextkit share`** — Share context files via clipboard, paste services, GitHub Gist, markdown, or stdout.
- **`contextkit init --interactive`** — Interactive setup wizard with prompts for all options.

#### Local Web Dashboard

- ✅ Browse all context files in a beautiful dark UI
- ✅ Preview file content inline
- ✅ Stats dashboard (files, sizes, formats)
- ✅ Download entire bundle as single file
- ✅ Copy all to clipboard
- ✅ Auto-opens browser by default
- ✅ Runs on `http://127.0.0.1:8765`

#### Interactive Setup

- ✅ Step-by-step prompts for all configuration options
- ✅ Auto-detection of project info
- ✅ Confirmation before processing
- ✅ Multi-select for output formats

#### Benchmarking

- ✅ Warm-up iteration (cache-friendly)
- ✅ Configurable iteration count
- ✅ Statistics: mean, median, min, max, std dev
- ✅ Token economics report
- ✅ Multiple projects comparison

#### Sharing

- ✅ **Clipboard** — Direct copy (requires `pyperclip`)
- ✅ **Paste service** — Upload to `paste.rs`
- ✅ **GitHub Gist** — Generate gist instructions
- ✅ **Markdown summary** — Single-file summary
- ✅ **Stdout** — Print to terminal
- ✅ **Format filter** — Share just one tool's output

### Quality

- ✅ **112 passing tests** (up from 92)
- ✅ **Test coverage** for new modules: benchmark, share, server, interactive
- ✅ **Bug fixes** in benchmark reporting

## [0.3.0] - 2026-07-01

### 🎉 Major Feature Release: Ecosystem

#### New Commands

- `contextkit doctor` — Health check + auto-fix (9 checks)
- `contextkit merge` — Multi-source rule merging
- `contextkit plugin` — Plugin management (list, create)
- `contextkit hook` — CI/CD hooks (pre-commit, github-action)

#### Plugin System

- ✅ YAML plugins for custom rules
- ✅ Python plugins with RuleProvider and FormatProvider
- ✅ Auto-discovery from `.contextkit/plugins/`

#### CI/CD Integration

- ✅ Pre-commit hook generator
- ✅ GitHub Actions workflow generator
- ✅ Drift detection in CI

### Quality

- ✅ 92 passing tests
- ✅ Bug fixes in parser

## [0.2.0] - 2026-06-24

### New Commands

- `contextkit validate` — Quality scoring
- `contextkit diff` — Snapshot comparison
- `contextkit watch` — Auto-regenerate on changes
- `contextkit config` — Generate config file

### Added

- Java/Kotlin support
- C#/.NET support
- Configuration file system
- Progress bar with ETA

### Quality

- 64 passing tests

## [0.1.0] - 2026-06-12

### Initial Release

- 🔍 Codebase Analyzer
- 📝 Rule Extractor
- 📚 Doc Generator
- 💾 Multi-format Exporter
- 📊 Token Analytics
- 34 passing tests
- MIT licensed