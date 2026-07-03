# contextkit v0.1.0 — Initial Release 🎉

> **One command. Every AI tool. Zero duplication.**

The first public release of contextkit is here!

## 🎯 What is contextkit?

`contextkit` (AI Context Engine) is a CLI tool that automatically generates AI context (coding rules + documentation + conventions) from your codebase, and exports it to every major AI coding tool format.

## ✨ Highlights

- 🔍 **Smart detection** — Languages, frameworks, linters, project structure
- 📝 **Rule extraction** — Heuristic + optional LLM-powered
- 📚 **Doc generation** — Architecture, setup, API surface
- 💾 **Multi-format export** — Cursor, Claude, Copilot, Continue
- 📊 **Token analytics** — See your cost savings

## 📦 Install

```bash
pip install contextkit
```

## 🚀 Quick Start

```bash
$ cd my-project
$ contextkit init .

🔍 Analyzing codebase...
📝 Extracted 14 coding rules
📚 Generated 6 doc sections
💾 Exported 15 files to 4 formats

✨ Token savings: 71.3% (4,487 → 1,288 tokens)
💰 Est. monthly savings (10 devs): $106
```

## 📊 Real-World Results

| Project | Language | Rules | Token Savings |
|---------|----------|-------|---------------|
| FastAPI Task Manager | Python | 14 | **71.3%** |
| Next.js E-commerce | TypeScript | 10 | **34.8%** |
| Go URL Shortener | Go | 2 | **81.7%** |

## 🛠️ What's Included

### Features
- ✅ Codebase analysis (languages, frameworks, structure)
- ✅ Rule extraction (heuristic + optional LLM)
- ✅ Documentation generation (architecture, setup, API)
- ✅ Multi-format export (4 AI tool formats)
- ✅ Token usage analytics
- ✅ Works on Python 3.10, 3.11, 3.12
- ✅ 34 passing tests
- ✅ GitHub Actions CI
- ✅ MIT licensed

### Supported Languages
- Python (FastAPI, Django, Flask, SQLAlchemy, Pydantic, pytest, ...)
- JavaScript/TypeScript (React, Next.js, Vue, Express, NestJS, ...)
- Go (Gin, Echo, GORM, ...)
- Rust (Actix, Axum, ...)
- Ruby (Rails, Sinatra, ...)
- + 25 more frameworks detected

### CLI Commands
- `contextkit init [PATH]` — Full pipeline
- `contextkit analyze [PATH]` — Just analyze
- `contextkit estimate [PATH]` — Token savings estimate

## 🐛 Known Limitations

This is an MVP. We're aware of these limitations:

- LLM mode requires Anthropic API key
- No web UI yet (CLI only)
- No team centralization (single user)
- No VS Code extension yet
- No GitHub Action for auto-sync

These are on the [roadmap](README.md#roadmap).

## 🤝 Contributing

PRs welcome! Especially:
- 🌐 More language/framework support
- 🧠 Smarter rule extraction
- 📦 New export formats
- 🐛 Bug fixes

See [CONTRIBUTING.md](CONTRIBUTING.md).

## 📄 License

MIT — see [LICENSE](LICENSE).

## 🙏 Acknowledgments

Built with:
- [Typer](https://typer.tiangolo.com/) — Beautiful CLI
- [Rich](https://rich.readthedocs.io/) — Terminal UI
- [Jinja2](https://jinja.palletsprojects.com/) — Templating

## 🔗 Links

- 📖 [README](README.md)
- 🏗️ [Design Doc](DESIGN.md)
- 🐛 [Issues](https://github.com/itsurge/contextkit/issues)
- 💬 [Discussions](https://github.com/itsurge/contextkit/discussions)
- 📝 [Changelog](CHANGELOG.md)

---

**Built with ❤️ for developers tired of writing the same `.cursorrules` four times.**
