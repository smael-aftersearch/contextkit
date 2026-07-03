"""Shared test fixtures."""
from pathlib import Path

import pytest


@pytest.fixture
def fastapi_sample(tmp_path: Path) -> Path:
    """Create a minimal FastAPI project structure."""
    project = tmp_path / "fastapi-app"
    project.mkdir()

    (project / "pyproject.toml").write_text("""[project]
name = "test-app"
version = "0.1.0"
description = "A test FastAPI app"
requires-python = ">=3.10"
dependencies = [
    "fastapi>=0.100.0",
    "pydantic>=2.0.0",
    "sqlalchemy>=2.0.0",
]

[tool.black]
line-length = 100
""")

    app_dir = project / "app"
    app_dir.mkdir()

    (app_dir / "main.py").write_text("""from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "hello"}
""")

    tests_dir = project / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_main.py").write_text("def test_root(): pass")

    return project


@pytest.fixture
def nextjs_sample(tmp_path: Path) -> Path:
    """Create a minimal Next.js project structure."""
    project = tmp_path / "nextjs-app"
    project.mkdir()

    (project / "package.json").write_text("""{
  "name": "test-app",
  "version": "1.0.0",
  "description": "A test Next.js app",
  "dependencies": {
    "next": "^14.0.0",
    "react": "^18.0.0"
  }
}""")

    src = project / "src"
    src.mkdir()
    (src / "index.tsx").write_text("export default function App() { return null; }")

    return project


@pytest.fixture
def go_sample(tmp_path: Path) -> Path:
    """Create a minimal Go project structure."""
    project = tmp_path / "go-app"
    project.mkdir()

    (project / "go.mod").write_text("""module github.com/test/app

go 1.21

require github.com/gin-gonic/gin v1.9.1
""")

    cmd = project / "cmd"
    cmd.mkdir()
    (cmd / "main.go").write_text("""package main

import "github.com/gin-gonic/gin"

func main() {
    r := gin.Default()
    r.GET("/", func(c *gin.Context) { c.JSON(200, gin.H{"ok": true}) })
    r.Run()
}
""")

    return project
