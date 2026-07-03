# contextkit Documentation

Welcome to the contextkit documentation!

## What is contextkit?

**contextkit** (AI Context Engine) is a CLI tool that automatically generates AI context (coding rules + documentation + conventions) from your codebase, and exports it to every major AI coding tool format.

## Quick Links

- [Getting Started](../README.md)
- [Architecture Design](../DESIGN.md)
- [Contributing](../CONTRIBUTING.md)
- [Security Policy](../SECURITY.md)
- [Changelog](../CHANGELOG.md)

## Why contextkit?

Your team uses multiple AI coding tools. Every time someone joins or a new tool is adopted, rules get duplicated, drift apart, or disappear. Meanwhile, every developer keeps feeding the same codebase to the AI — burning tokens on every prompt.

**contextkit solves this with one command.**

## Features

- 🔍 **Codebase Analysis** - Auto-detects languages, frameworks, linters, and project structure
- 📝 **Rule Extraction** - Heuristic + optional LLM-powered extraction
- 📚 **Doc Generation** - Auto-generates architecture, setup, and API docs
- 💾 **Multi-format Export** - Cursor, Claude Code, GitHub Copilot, Continue.dev
- 📊 **Token Analytics** - See your cost savings

## Installation

```bash
pip install contextkit
```

## Usage

```bash
# Generate context for your project
contextkit init .

# Just analyze
contextkit analyze .

# Estimate savings
contextkit estimate .
```

## Examples

See the [`/workspace/test-repos/`](../test-repos/) directory for sample projects you can test on.
