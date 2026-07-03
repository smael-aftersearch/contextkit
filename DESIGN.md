# AI Context Engine - MVP Design Doc

## 🎯 Mission
تولید خودکار Context (rules + docs + conventions) برای AI Coding Agents از یه ریپو، با خروجی در فرمت‌های مختلف (Cursor, Claude, Copilot, Continue).

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    CLI (Typer)                          │
│                   contextkit [command]                        │
└────────────────────┬────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ▼            ▼            ▼
   ┌─────────┐  ┌──────────┐  ┌──────────┐
   │ Analyzer│  │  Rules   │  │   Docs   │
   │  (lang, │  │Extractor │  │Generator │
   │  stack) │  │(naming,  │  │(auto API │
   │         │  │ patterns)│  │  docs)   │
   └────┬────┘  └────┬─────┘  └────┬─────┘
        │             │             │
        └─────────────┼─────────────┘
                      ▼
        ┌──────────────────────────┐
        │   Knowledge Aggregator   │
        │  (merge + dedupe + rank) │
        └──────────┬───────────────┘
                   ▼
        ┌──────────────────────────┐
        │    Multi-format Exporter │
        │ .cursorrules | CLAUDE.md │
        │ copilot-instructions.md  │
        └──────────────────────────┘
```

## 📦 Tech Stack

- **Language**: Python 3.10+
- **CLI Framework**: Typer (ساده‌تر از Click)
- **Code Analysis**:
  - Built-in: `pathlib`, `re`, `ast` (برای Python)
  - Tree-sitter (multi-language) — مرحله ۲
  - LLM integration: Anthropic API (Claude) برای analysis هوشمند
- **Output**: Jinja2 templates
- **Testing**: pytest + ۳ ریپوی واقعی

## 🎯 MVP Scope (هفته اول)

### ✅ In Scope
1. **Codebase Analyzer**:
   - تشخیص زبان‌ها (Python, JS/TS, Go, Rust, Java)
   - تشخیص framework (React, Vue, Django, FastAPI, ...)
   - ساختار پروژه (monorepo, single, microservice)
   - Linter/formatter config (ESLint, Prettier, Black, Ruff, ...)

2. **Rule Extractor** (هوشمند با LLM):
   - Naming conventions (camelCase, snake_case, ...)
   - File organization patterns
   - Common patterns از import ها
   - Error handling style

3. **Doc Generator**:
   - خلاصه پروژه
   - Architecture overview
   - API surface (از route ها)
   - Setup instructions (auto-detect)

4. **Multi-format Exporter**:
   - `.cursorrules` (legacy + `.cursor/rules/` directory mode)
   - `CLAUDE.md`
   - `.github/copilot-instructions.md`
   - `.continue/rules/*.md`

5. **Analytics**:
   - تخمین token usage
   - مقایسه قبل/بعد

### ❌ Out of Scope (فاز بعد)
- Web dashboard
- Team sync / centralization
- Real-time GitHub sync
- VS Code plugin
- On-premise deployment

## 📁 Project Structure

```
ai-context-engine/
├── pyproject.toml
├── README.md
├── DESIGN.md
├── LICENSE (MIT)
├── contextkit/
│   ├── __init__.py
│   ├── cli.py              # Typer CLI entry
│   ├── analyzer/
│   │   ├── __init__.py
│   │   ├── languages.py    # detect programming languages
│   │   ├── frameworks.py   # detect frameworks
│   │   ├── structure.py    # project structure analysis
│   │   └── linters.py      # detect lint/format configs
│   ├── extractor/
│   │   ├── __init__.py
│   │   ├── rules.py        # extract coding rules
│   │   ├── patterns.py     # extract patterns
│   │   └── llm.py          # LLM-powered analysis
│   ├── generator/
│   │   ├── __init__.py
│   │   ├── overview.py     # project overview
│   │   ├── architecture.py # architecture doc
│   │   └── api.py          # API docs from routes
│   ├── exporter/
│   │   ├── __init__.py
│   │   ├── cursor.py       # .cursorrules
│   │   ├── claude.py       # CLAUDE.md
│   │   ├── copilot.py      # copilot-instructions.md
│   │   └── continue_dev.py # .continue/rules/
│   ├── aggregator.py       # merge everything
│   └── analytics.py        # token usage
├── tests/
│   ├── test_analyzer.py
│   ├── test_extractor.py
│   ├── test_exporter.py
│   └── fixtures/
│       ├── python-project/   # FastAPI sample
│       ├── js-project/       # React sample
│       └── go-project/       # Go API sample
└── examples/
    └── output-samples/
```

## 🚀 CLI Commands (User-facing)

```bash
# Main command
contextkit init [PATH]              # Analyze repo, generate context

# Options
contextkit init . --formats cursor,claude,copilot
contextkit init . --output ./ai-context
contextkit init . --no-llm          # Skip LLM, use heuristics only
contextkit init . --llm-model claude-sonnet-4-5

# Sub-commands (future)
contextkit analyze .                # Just analyze, no output
contextkit estimate-tokens .        # Estimate token count
contextkit validate .cursorrules    # Validate output
contextkit update                   # Update existing context
```

## 💰 Token Economics (Demo-ready)

هر ریپو یه جا:
- **قبل**: تیم ۱۰ نفره، روزی ۵۰ پرامپت، هر کدوم ۸K tokens context → **۴M tokens/day**
- **بعد**: با smart context = ۲K tokens → **۱M tokens/day**
- **Saving**: ۷۵٪ → با Claude Sonnet ≈ **$۷۵/day → $۲۲۵۰/month**

این عدد رو می‌تونیم توی landing page بذاریم.

## 📊 Success Metrics (برای MVP)

1. **Functional**:
   - تولید موفق `.cursorrules` برای ۹۰٪ ریپوهای رایج
   - Multi-format export کار کنه
   - LLM analysis اختیاری (fallback to heuristics)

2. **Quality**:
   - Generated rules «useful» باشن (نه generic)
   - Token saving حداقل ۵۰٪ در benchmark

3. **Adoption**:
   - نصب از PyPI در هفته اول
   - ۱۰+ GitHub stars در ماه اول
   - ۱ وبلاگ پست در HN/Reddit با ۱۰۰+ upvote

## 🎬 Demo Flow (۵ دقیقه‌ای)

```bash
# 1. Install
pip install contextkit

# 2. Run on a real repo
cd ~/projects/my-fastapi-app
contextkit init .

# 3. Output
✨ Analyzing codebase...
🔍 Found: Python 3.11, FastAPI, SQLAlchemy, Ruff
📝 Extracted 23 rules
📚 Generated 4 doc files
💾 Saved to .ai-context/

# 4. Show files
ls .ai-context/
# → cursor/.cursorrules
# → claude/CLAUDE.md
# → copilot/instructions.md

# 5. Apply
cp .ai-context/cursor/.cursorrules .
# Now every Cursor user has the same context!

# 6. Analytics
contextkit estimate-tokens .
# → Before: 45,230 tokens (whole codebase)
# → After:  3,847 tokens (smart context)
# → Saving: 91% 🎉
```

## 🔓 Open Source Strategy

- **License**: MIT (بیشترین adoption)
- **Repo**: Public GitHub از روز اول
- **CI/CD**: GitHub Actions (test + lint)
- **Docs**: MkDocs + GitHub Pages
- **Community**: Discord بعد از ۱۰۰ star

---

## 📅 Timeline

**هفته ۱ (MVP)**:
- روز ۱-۲: Analyzer (languages, frameworks, structure)
- روز ۳-۴: Rule Extractor (با LLM + fallback heuristics)
- روز ۵: Multi-format Exporter
- روز ۶: Tests + ۳ ریپوی واقعی
- روز ۷: README + GitHub release

**هفته ۲-۴ (Post-MVP)**:
- Web dashboard
- Team sync
- VS Code extension
