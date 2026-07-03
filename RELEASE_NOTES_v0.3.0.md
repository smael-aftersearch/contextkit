# contextkit v0.3.0 — Ecosystem Release 🚀

> **One source of truth for AI coding context. Now with plugins, hooks, and team tooling.**

This release transforms contextkit into a complete ecosystem. **11 CLI commands**, a full plugin system, CI/CD integration tools, and health diagnostics.

## ✨ What's New

### 🏥 `contextkit doctor` — Health Check + Auto-Fix

```bash
$ contextkit doctor .

╭─────────────────────────────────────────────────────╮
│ 🏥 contextkit Doctor                                │
│                                                     │
│ ✅ 9 OK  ⚠️  0 warnings  ❌ 0 errors  🔧 0 fixed    │
╰─────────────────────────────────────────────────────╯

✨ Project is healthy!
```

9 health checks including:
- Python version
- Config file validity
- Output directory status
- Token efficiency
- `.ai-context` tracked in git

With `--fix`, automatically repairs common issues.

### 🔀 `contextkit merge` — Multi-Source Rule Merging

```bash
$ contextkit merge .cursorrules CLAUDE.md copilot-instructions.md

╭─────────────────────────── Merge Summary ───────────────────────────╮
│ Sources: 3                                                           │
│ Total rules extracted: 87                                            │
│ Unique rules: 52                                                     │
│ Duplicates removed: 35                                               │
╰─────────────────────────────────────────────────────────────────────╯
```

- Auto-detects format from filename
- Smart deduplication
- Categories preserved
- Output to single file

### 🔌 Plugin System

Create custom rule providers in YAML or Python:

```bash
# Create a YAML plugin
$ contextkit plugin create team-standards

# Create a Python plugin
$ contextkit plugin create advanced-rules --type python
```

YAML plugin example (`.contextkit/plugins/team-standards.yml`):
```yaml
name: team-standards
version: 1.0.0
description: Our team's coding standards

rules:
  - category: naming
    rule: "Use descriptive variable names"
    priority: 7
  - category: architecture
    rule: "Keep functions under 50 lines"
    priority: 8
```

Python plugins can define:
- `RuleProvider` — Custom rule generation logic
- `FormatProvider` — New export formats

### 🪝 CI/CD Integration

#### Pre-commit Hook

```bash
$ contextkit hook pre-commit
✅ Created .pre-commit-config.yaml

$ pre-commit install
```

Generated config runs 3 hooks:
- `contextkit-regenerate` — Auto-update on every commit
- `contextkit-validate` — Quality check
- `contextkit-check` — Fail if context is out of date

#### GitHub Actions

```bash
$ contextkit hook github-action
✅ Created .github/workflows/contextkit.yml
```

Workflow runs on every push and PR:
- Validates context files
- Checks for drift
- Fails CI if out of sync

## 📊 By the Numbers

| Metric | v0.2.0 | v0.3.0 |
|--------|--------|--------|
| CLI Commands | 7 | **11** |
| Sub-commands | 0 | **4** |
| Tests | 64 | **92** |
| Modules | 12 | **16** |
| Source files | 15 | **20** |

## 🚀 Migration from v0.2.0

**No breaking changes!** All v0.2.0 commands still work.

Try the new features:
```bash
# Health check
contextkit doctor .

# Auto-fix issues
contextkit doctor . --fix

# Merge existing rule files
contextkit merge .cursorrules CLAUDE.md --output merged.md

# Create a team plugin
contextkit plugin create team-standards

# Set up CI/CD
contextkit hook pre-commit
contextkit hook github-action
```

## 🛠️ What's Included

### Main Commands
- `contextkit init` — Full pipeline
- `contextkit analyze` — Quick analysis
- `contextkit estimate` — Token savings estimate
- `contextkit validate` — Quality scoring
- `contextkit watch` — Auto-regenerate on changes
- `contextkit diff` — Compare snapshots
- `contextkit config` — Generate config file
- `contextkit doctor` — **NEW** — Health check + auto-fix
- `contextkit merge` — **NEW** — Multi-source merge

### Sub-commands
- `contextkit plugin list` — List loaded plugins
- `contextkit plugin create` — Create plugin template
- `contextkit hook pre-commit` — Generate pre-commit hook
- `contextkit hook github-action` — Generate CI workflow

## 🐛 Bug Fixes

- Parser no longer filters out short but valid rules
- Better handling of files starting with `.` (like `.cursorrules`)
- Format detection for `.mdc` files (Cursor modular rules)

## 📄 License

MIT — see [LICENSE](LICENSE).

## 🔗 Links

- 📖 [README](README.md)
- 🏗️ [Design Doc](DESIGN.md)
- 🐛 [Issues](https://github.com/itsurge/contextkit/issues)
- 💬 [Discussions](https://github.com/itsurge/contextkit/discussions)
- 📝 [Changelog](CHANGELOG.md)

---

**Built with ❤️ for teams that want AI context that actually works.**