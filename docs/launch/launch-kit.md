# Hacker News Launch Post

**Title:** Show HN: contextkit – One command to generate AI context for Cursor, Claude, Copilot

**Post:**

Hey HN,

I built `contextkit` to solve a problem my team was struggling with: maintaining 4 different rule files for 4 different AI coding tools.

The situation:
- Half the team uses Cursor (`.cursorrules`)
- Some use Claude Code (`CLAUDE.md`)
- One stubborn person uses GitHub Copilot (`copilot-instructions.md`)
- A few devs use Continue.dev (`.continue/rules/`)

Every time someone joined or a tool changed, rules drifted. Meanwhile, every dev was re-reading the same codebase in every prompt — burning tokens.

`contextkit` analyzes your codebase once, then exports to all 4 formats simultaneously:

```bash
$ pip install contextkit
$ cd my-fastapi-app
$ contextkit init .

🔍 Analyzing codebase...
📝 Extracted 14 coding rules
📚 Generated 6 doc sections
💾 Exported 15 files to 4 formats

✨ Token savings: 71.3% (4,487 → 1,288 tokens)
```

**What it does:**

1. **Detects** languages, frameworks (FastAPI, Django, React, Next.js, Go, Rust, etc.), linters, formatters
2. **Extracts** coding rules using heuristics (regex, AST parsing) + optional LLM (Claude API for deeper analysis)
3. **Generates** architecture docs, setup instructions, API surface from route detection
4. **Exports** to `.cursorrules`, `CLAUDE.md`, `copilot-instructions.md`, and `.continue/rules/`

**What it doesn't do (yet):**
- No web dashboard (CLI only)
- No team centralization
- No VS Code extension
- No real-time GitHub sync

**Results from testing on 3 sample projects:**

| Project | Language | Rules | Token Savings |
|---------|----------|-------|---------------|
| FastAPI Task Manager | Python | 14 | 71.3% |
| Next.js E-commerce | TypeScript | 10 | 34.8% |
| Go URL Shortener | Go | 2 | 81.7% |

**Tech stack:** Python 3.10+, Typer for CLI, Rich for output, no big dependencies. The whole thing is ~3000 lines of Python.

**Try it:**
```bash
pip install contextkit
contextkit init .
```

Or check the code: [github.com/itsurge/contextkit](https://github.com/itsurge/contextkit)

Happy to answer questions or take feedback. What features would you want to see next?

---

# Reddit Launch Posts

## r/ExperiencedDevs

**Title:** [Tool] I built a CLI to stop maintaining 4 different AI rule files

**Body:**

Like many of you, my team uses multiple AI coding tools. We had `.cursorrules`, `CLAUDE.md`, `copilot-instructions.md`, and Continue rules all drifting out of sync.

So I built `contextkit` — analyzes your codebase once, exports to all 4 formats:

```bash
pip install contextkit
contextkit init .
```

It also auto-generates the rules from your codebase (linters, formatters, framework conventions, naming patterns), so you don't have to write them manually.

Bonus: it shows you how many tokens you're saving per prompt. Average across our test projects was ~60%.

GitHub: https://github.com/itsurge/contextkit

Curious what features would make this actually useful for your team. We've been thinking about:
- Web dashboard for team centralization
- VS Code extension
- Auto-sync via GitHub Action
- Per-tool rule customization

What's the biggest pain point for you with AI coding tools right now?

---

## r/Python

**Title:** contextkit: A Python CLI to generate AI context for Cursor/Claude/Copilot (open source, MIT)

**Body:**

Built with Python 3.10+, Typer, Rich. ~3000 LOC, 34 passing tests, CI on 3 Python versions.

Key features:
- Auto-detects 30+ frameworks across Python, JS/TS, Go, Rust
- Extracts coding rules from configs (Black, Ruff, ESLint, etc.)
- Optional LLM mode using Claude API for deeper analysis
- Exports to 4 AI tool formats simultaneously

```bash
pip install contextkit
contextkit init .
```

GitHub: https://github.com/itsurge/contextkit

Would love feedback from the Python community. What other Python-specific tools should I integrate with? My next ideas are:
- Cookiecutter template support
- Poetry plugin
- Django-specific rule extraction

---

## r/programming

**Title:** Show: contextkit - Generate AI coding context automatically (open source)

**Body:**

A CLI that analyzes your codebase and produces context files for every major AI coding tool (Cursor, Claude Code, GitHub Copilot, Continue.dev).

The pitch: instead of writing `.cursorrules` from scratch, let it auto-detect your conventions from:
- Linter/formatter configs
- Framework choice
- Existing code patterns
- Package metadata

Then export to all 4 formats in one command.

```bash
pip install contextkit
contextkit init .
```

Outputs include estimated token savings. On test projects: 34-82% reduction.

GitHub: https://github.com/itsurge/contextkit
