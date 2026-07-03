# contextkit v0.2.0 — Feature Release 🚀

> **One source of truth for AI coding context. Now with 7 commands, config file, and Java/C# support.**

This release transforms contextkit from an MVP into a production-ready tool. **7 CLI commands**, configuration files, file watching, snapshot diffing, and support for Java/Kotlin/C#.

## ✨ What's New

### 🎯 3 New Power Commands

#### `contextkit validate` — Quality Scoring
```bash
$ contextkit validate .

📋 Context Validation Report
Files checked: 8
Score: ✅ 100/100

✨ No issues found! Your context files look great.
```

Catches:
- Missing recommended sections
- Placeholders (TODO, FIXME)
- Very short files
- Wrong file structure

#### `contextkit diff` — Snapshot Comparison
```bash
$ contextkit diff .ai-context --save
💾 Saved snapshot: 20260624-220349.json

$ # edit a source file, then:

$ contextkit diff .ai-context --content
📊 Context Diff Report
🟡 modified  cursor/.cursorrules        +3 -1
```

#### `contextkit watch` — Auto-Regenerate
```bash
$ contextkit watch . --auto-apply

👀 Watching /my-project
✅ Generated 15 files in 0.34s

[file changes detected]
✅ Regenerated 15 files in 0.21s
```

### 📝 Configuration File

Create `.contextkit.yml` with `contextkit config`:

```yaml
output_dir: .ai-context
formats:
  - cursor
  - claude
  - copilot
  - continue
use_llm: true
llm_model: claude-sonnet-4-5

watch:
  debounce_seconds: 1.0
  auto_apply: false

ignore_paths:
  - "**/test_fixtures/**"
```

Auto-discovered from current directory and parent directories.

### ☕ Java/Kotlin Support

Now detects 15+ Java/Kotlin frameworks:

| Framework | Rules Extracted |
|-----------|----------------|
| **Spring Boot** | Constructor injection, feature-based organization, ControllerAdvice |
| **Kotlin Coroutines** | Async patterns, structured concurrency |
| **JUnit 5** | @Test, @BeforeEach, @DisplayName |
| **Mockito** | @Mock, @InjectMocks |
| **Ktor**, **Quarkus**, **Micronaut** | ... |

Supports `pom.xml`, `build.gradle`, and `build.gradle.kts`.

### 🔷 C#/.NET Support

Detects 10+ .NET frameworks:

| Framework | Rules |
|-----------|-------|
| **ASP.NET Core** | Options pattern, async/await |
| **Entity Framework** | Code-first conventions |
| **xUnit**, **NUnit** | Testing rules |
| **MediatR**, **AutoMapper**, **Serilog** | ... |

## 📊 By the Numbers

| Metric | v0.1.0 | v0.2.0 |
|--------|--------|--------|
| CLI Commands | 3 | **7** |
| Tests | 34 | **64** |
| Frameworks detected | 30+ | **55+** |
| Languages | 5 | **7** |
| Source files | 11 | **15** |

## 🚀 Migration from v0.1.0

**No breaking changes!** All v0.1.0 commands still work.

Optional upgrade:
```bash
# Add config file
contextkit config

# Edit .contextkit.yml to customize

# Try new commands
contextkit validate .
contextkit watch .
```

## 🐛 Bug Fixes

- Validator now searches inside `.ai-context/` subdirectory
- Better handling of large monorepos
- Fixed `--version` flag (was hidden before)

## 🛠️ What's Included

### CLI Commands
- `contextkit init [PATH]` — Full pipeline
- `contextkit analyze [PATH]` — Quick analysis
- `contextkit estimate [PATH]` — Token savings estimate
- `contextkit validate [PATH]` — **NEW** — Quality scoring
- `contextkit watch [PATH]` — **NEW** — Auto-regenerate on changes
- `contextkit diff [PATH]` — **NEW** — Compare snapshots
- `contextkit config [PATH]` — **NEW** — Generate config file

### Supported Languages
- Python (FastAPI, Django, Flask, SQLAlchemy, Pydantic, pytest, ...)
- JavaScript/TypeScript (React, Next.js, Vue, Express, NestJS, Jest, Vitest, ...)
- Go (Gin, Echo, GORM, Cobra, ...)
- Rust (Actix, Axum, Diesel, SQLx, ...)
- Ruby (Rails, Sinatra, ...)
- **Java/Kotlin** (Spring Boot, Ktor, JUnit 5, Mockito, ...) — **NEW**
- **C#/.NET** (ASP.NET Core, Entity Framework, xUnit, ...) — **NEW**

## 📄 License

MIT — see [LICENSE](LICENSE).

## 🔗 Links

- 📖 [README](README.md)
- 🏗️ [Design Doc](DESIGN.md)
- 🐛 [Issues](https://github.com/itsurge/contextkit/issues)
- 💬 [Discussions](https://github.com/itsurge/contextkit/discussions)
- 📝 [Changelog](CHANGELOG.md)

---

**Built with ❤️ for developers tired of writing the same `.cursorrules` four times.**