# contextkit v0.4.0 — UX & Tooling Release 🚀

> **One source of truth for AI coding context. Now with web UI, interactive setup, and sharing tools.**

This release focuses on **developer experience**. **15 CLI commands**, a beautiful local web dashboard, interactive setup wizard, and multiple ways to share context with your team.

## ✨ What's New

### 🌐 `contextkit serve` — Local Web Dashboard

```bash
$ contextkit serve .ai-context

🚀 Dashboard running at: http://127.0.0.1:8765
Serving: /Users/me/project/.ai-context
Press Ctrl+C to stop
```

Auto-opens your browser with a beautiful dark UI featuring:
- 📊 Stats dashboard (files, sizes, formats)
- 📁 File browser grid with format badges
- 📄 Inline preview of any file
- 💾 Download entire bundle as markdown
- 📋 Copy all to clipboard
- ⚡ Pure HTML/JS — no framework dependencies

### 🎯 `contextkit init --interactive` — Setup Wizard

```bash
$ contextkit init . --interactive

╭─────────────────────── 🛠️  contextkit Setup ───────────────────────╮
│ Detected project: my-fastapi-app                                     │
│ Primary language: Python                                              │
│ Frameworks: FastAPI, Pydantic, SQLAlchemy                            │
╰──────────────────────────────────────────────────────────────────────╯

Project name [my-fastapi-app]:
Output directory [.ai-context]:
Which AI tools do you want to export to?
  1. Cursor (.cursorrules)
  2. Claude Code (CLAUDE.md)
  3. GitHub Copilot (copilot-instructions.md)
  4. Continue.dev (.continue/rules/)
Select formats [1,2,3,4]: 1,2,3
Use LLM for deeper rule extraction? [No]:
```

Perfect for first-time users!

### 📊 `contextkit benchmark` — Performance Metrics

```bash
$ contextkit benchmark . --iterations 3

📊 Benchmark Results

┏━━━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┳━━━━━━━━━┓
┃ Step      ┃    Mean ┃  Median ┃     Min ┃     Max ┃ Std Dev ┃
┡━━━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━╇━━━━━━━━━┡
│ Analyze   │ 110.1ms │ 110.1ms │ 108.3ms │ 111.8ms │   2.4ms │
│ Extract   │  11.9ms │  11.9ms │  11.5ms │  12.4ms │   0.6ms │
│ Generate  │   4.5ms │   4.5ms │   4.5ms │   4.5ms │   0.0ms │
│ Aggregate │   0.0ms │   0.0ms │   0.0ms │   0.0ms │   0.0ms │
│ Export    │ 157.8ms │ 157.8ms │ 152.9ms │ 162.7ms │   6.9ms │
│ Total     │ 284.3ms │ 284.3ms │ 280.7ms │ 287.9ms │         │
└───────────┴─────────┴─────────┴─────────┴─────────┴─────────┘

💰 Token Economics
  Raw context:   4,487 tokens
  Smart context: 2,000 tokens
  Savings:       55.4%
```

### 📤 `contextkit share` — Multi-Channel Sharing

```bash
# Copy to clipboard
$ contextkit share .ai-context --target clipboard
✅ Copied to clipboard!

# Upload to paste.rs
$ contextkit share .ai-context --target paste
✅ Uploaded: https://paste.rs/abc123

# Generate markdown summary
$ contextkit share .ai-context --target markdown --output summary.md
✅ Markdown summary saved to: summary.md

# Print to terminal
$ contextkit share .ai-context --target stdout

# Just one format
$ contextkit share .ai-context --target stdout --format cursor
```

## 📊 By the Numbers

| Metric | v0.3.0 | v0.4.0 |
|--------|--------|--------|
| CLI Commands | 11 | **15** |
| Tests | 92 | **112** |
| Modules | 16 | **20** |

## 🛠️ Complete Command List (v0.4.0)

### Main Commands
- `contextkit init` — Full pipeline (with `--interactive` flag)
- `contextkit analyze` — Quick analysis
- `contextkit estimate` — Token savings estimate
- `contextkit validate` — Quality scoring
- `contextkit watch` — Auto-regenerate on changes
- `contextkit diff` — Compare snapshots
- `contextkit config` — Generate config file
- `contextkit doctor` — Health check + auto-fix
- `contextkit merge` — Multi-source merge
- `contextkit serve` — **NEW** — Local web dashboard
- `contextkit benchmark` — **NEW** — Performance metrics
- `contextkit share` — **NEW** — Multi-channel sharing

### Sub-commands
- `contextkit plugin list/create`
- `contextkit hook pre-commit/github-action`

## 🐛 Bug Fixes

- Benchmark report now correctly calculates total time
- Share command validates path existence first
- Server handles missing files gracefully

## 📄 License

MIT — see [LICENSE](LICENSE).

## 🔗 Links

- 📖 [README](README.md)
- 🐛 [Issues](https://github.com/itsurge/contextkit/issues)
- 💬 [Discussions](https://github.com/itsurge/contextkit/discussions)
- 📝 [Changelog](CHANGELOG.md)

---

**Built with ❤️ for developers who want great UX, not just CLI.**