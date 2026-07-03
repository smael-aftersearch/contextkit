"""Framework detection module."""
from __future__ import annotations

import json
from pathlib import Path
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from .core import CodebaseAnalysis


def detect_frameworks(root: Path, analysis: CodebaseAnalysis) -> List[str]:
    """
    Detect frameworks and major libraries used in the codebase.
    """
    frameworks: set[str] = set()

    # Check Python dependencies
    frameworks.update(_detect_python_frameworks(root))

    # Check JS/TS dependencies
    frameworks.update(_detect_js_frameworks(root))

    # Check Go dependencies
    frameworks.update(_detect_go_frameworks(root))

    # Check Rust dependencies
    frameworks.update(_detect_rust_frameworks(root))

    # Check Ruby dependencies
    frameworks.update(_detect_ruby_frameworks(root))

    # Check Java/Kotlin dependencies
    frameworks.update(_detect_java_frameworks(root))

    # Check C#/.NET dependencies
    frameworks.update(_detect_csharp_frameworks(root))

    return sorted(frameworks)


def _detect_python_frameworks(root: Path) -> List[str]:
    """Detect Python frameworks from pyproject.toml, requirements.txt, setup.py."""
    frameworks: set[str] = set()

    # pyproject.toml
    pyproject = root / "pyproject.toml"
    if pyproject.exists():
        try:
            import tomllib
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            deps_str = ""

            # PEP 621
            deps = data.get("project", {}).get("dependencies", [])
            deps_str += " ".join(deps).lower()

            # Poetry
            poetry_deps = data.get("tool", {}).get("poetry", {}).get("dependencies", {})
            deps_str += " " + " ".join(poetry_deps.keys()).lower()

            frameworks.update(_match_python_deps(deps_str))
        except Exception:
            pass

    # requirements.txt
    req_file = root / "requirements.txt"
    if req_file.exists():
        try:
            content = req_file.read_text(encoding="utf-8").lower()
            frameworks.update(_match_python_deps(content))
        except Exception:
            pass

    # setup.py
    setup_py = root / "setup.py"
    if setup_py.exists():
        try:
            content = setup_py.read_text(encoding="utf-8").lower()
            frameworks.update(_match_python_deps(content))
        except Exception:
            pass

    return list(frameworks)


def _match_python_deps(deps_string: str) -> set[str]:
    """Match known Python frameworks in a deps string."""
    patterns = {
        "fastapi": "FastAPI",
        "django": "Django",
        "flask": "Flask",
        "starlette": "Starlette",
        "litestar": "Litestar",
        "sanic": "Sanic",
        "tornado": "Tornado",
        "aiohttp": "aiohttp",
        "sqlalchemy": "SQLAlchemy",
        "alembic": "Alembic",
        "django-rest-framework": "Django REST",
        "tortoise-orm": "Tortoise ORM",
        "pydantic": "Pydantic",
        "marshmallow": "Marshmallow",
        "celery": "Celery",
        "rq": "RQ",
        "dramatiq": "Dramatiq",
        "pytest": "pytest",
        "unittest": "unittest",
        "numpy": "NumPy",
        "pandas": "Pandas",
        "scikit-learn": "scikit-learn",
        "tensorflow": "TensorFlow",
        "torch": "PyTorch",
        "transformers": "HuggingFace Transformers",
        "langchain": "LangChain",
        "llama-index": "LlamaIndex",
        "openai": "OpenAI",
        "anthropic": "Anthropic",
        "httpx": "httpx",
        "requests": "requests",
        "aio-pika": "aio-pika",
        "redis": "Redis",
        "boto3": "AWS SDK (boto3)",
        "click": "Click",
        "typer": "Typer",
        "rich": "Rich",
    }

    found = set()
    for pattern, name in patterns.items():
        if pattern in deps_string:
            found.add(name)
    return found


def _detect_js_frameworks(root: Path) -> List[str]:
    """Detect JS/TS frameworks from package.json."""
    frameworks: set[str] = set()
    package_json = root / "package.json"
    if not package_json.exists():
        return []

    try:
        data = json.loads(package_json.read_text(encoding="utf-8"))
        all_deps = {}
        all_deps.update(data.get("dependencies", {}))
        all_deps.update(data.get("devDependencies", {}))
        all_deps.update(data.get("peerDependencies", {}))

        deps_str = " ".join(all_deps.keys()).lower()
        deps_str += " " + " ".join(all_deps.values()).lower()

        patterns = {
            "react": "React",
            "react-dom": "React",
            "next": "Next.js",
            "nuxt": "Nuxt",
            "vue": "Vue.js",
            "@angular/core": "Angular",
            "svelte": "Svelte",
            "@sveltejs/kit": "SvelteKit",
            "remix": "Remix",
            "gatsby": "Gatsby",
            "express": "Express",
            "fastify": "Fastify",
            "koa": "Koa",
            "nestjs": "NestJS",
            "@nestjs/core": "NestJS",
            "hapi": "Hapi",
            "electron": "Electron",
            "tauri": "Tauri",
            "react-native": "React Native",
            "@ionic/": "Ionic",
            "tailwindcss": "Tailwind CSS",
            "bootstrap": "Bootstrap",
            "material-ui": "Material UI",
            "@mui/": "Material UI",
            "antd": "Ant Design",
            "chakra-ui": "Chakra UI",
            "styled-components": "styled-components",
            "emotion": "Emotion",
            "redux": "Redux",
            "@reduxjs/toolkit": "Redux Toolkit",
            "mobx": "MobX",
            "zustand": "Zustand",
            "recoil": "Recoil",
            "react-query": "TanStack Query",
            "@tanstack/react-query": "TanStack Query",
            "axios": "Axios",
            "trpc": "tRPC",
            "graphql": "GraphQL",
            "apollo": "Apollo",
            "prisma": "Prisma",
            "typeorm": "TypeORM",
            "sequelize": "Sequelize",
            "mongoose": "Mongoose",
            "vitest": "Vitest",
            "jest": "Jest",
            "playwright": "Playwright",
            "cypress": "Cypress",
            "storybook": "Storybook",
            "vite": "Vite",
            "webpack": "Webpack",
            "rollup": "Rollup",
            "esbuild": "esbuild",
            "typescript": "TypeScript",
        }

        for pattern, name in patterns.items():
            if pattern in deps_str:
                frameworks.add(name)
    except Exception:
        pass

    return list(frameworks)


def _detect_go_frameworks(root: Path) -> List[str]:
    """Detect Go frameworks from go.mod."""
    frameworks: set[str] = set()
    go_mod = root / "go.mod"
    if not go_mod.exists():
        return []

    try:
        content = go_mod.read_text(encoding="utf-8").lower()

        patterns = {
            "gin-gonic/gin": "Gin",
            "labstack/echo": "Echo",
            "gofiber/fiber": "Fiber",
            "go-chi/chi": "Chi",
            "gorilla/mux": "Gorilla Mux",
            "gorm.io/gorm": "GORM",
            "entgo.io/ent": "Ent",
            "go-redis/redis": "go-redis",
            "spf13/cobra": "Cobra",
            "urfave/cli": "urfave/cli",
            "stretchr/testify": "Testify",
            "ginkgo": "Ginkgo",
        }

        for pattern, name in patterns.items():
            if pattern in content:
                frameworks.add(name)
    except Exception:
        pass

    return list(frameworks)


def _detect_rust_frameworks(root: Path) -> List[str]:
    """Detect Rust frameworks from Cargo.toml."""
    frameworks: set[str] = set()
    cargo_toml = root / "Cargo.toml"
    if not cargo_toml.exists():
        return []

    try:
        content = cargo_toml.read_text(encoding="utf-8").lower()

        patterns = {
            "actix-web": "Actix Web",
            "axum": "Axum",
            "rocket": "Rocket",
            "warp": "Warp",
            "tokio": "Tokio",
            "async-std": "async-std",
            "diesel": "Diesel",
            "sqlx": "SQLx",
            "serde": "Serde",
            "tauri": "Tauri",
        }

        for pattern, name in patterns.items():
            if pattern in content:
                frameworks.add(name)
    except Exception:
        pass

    return list(frameworks)


def _detect_java_frameworks(root: Path) -> List[str]:
    """Detect Java/Kotlin frameworks from pom.xml, build.gradle, or build.gradle.kts."""
    frameworks: set[str] = set()

    # pom.xml (Maven)
    pom_xml = root / "pom.xml"
    if pom_xml.exists():
        try:
            content = pom_xml.read_text(encoding="utf-8").lower()
            patterns = {
                "spring-boot": "Spring Boot",
                "spring-framework": "Spring Framework",
                "hibernate-orm": "Hibernate",
                "junit-jupiter": "JUnit 5",
                "junit": "JUnit",
                "mockito": "Mockito",
                "lombok": "Lombok",
                "mapstruct": "MapStruct",
                "kotlin-stdlib": "Kotlin",
                "ktor": "Ktor",
                "quarkus": "Quarkus",
                "micronaut": "Micronaut",
                "vertx": "Vert.x",
                "jackson": "Jackson",
                "gson": "Gson",
                "slf4j": "SLF4J",
                "logback": "Logback",
                "apache kafka": "Apache Kafka",
            }
            for pattern, name in patterns.items():
                if pattern in content:
                    frameworks.add(name)
        except Exception:
            pass

    # build.gradle or build.gradle.kts (Gradle)
    for gradle_file in ["build.gradle", "build.gradle.kts"]:
        gf = root / gradle_file
        if gf.exists():
            try:
                content = gf.read_text(encoding="utf-8").lower()
                patterns = {
                    "spring-boot": "Spring Boot",
                    "springframework": "Spring Framework",
                    "kotlin": "Kotlin",
                    "ktor": "Ktor",
                    "junit": "JUnit",
                    "android": "Android",
                    "dagger": "Dagger",
                    "hilt": "Hilt",
                    "rxjava": "RxJava",
                    "coroutines": "Kotlin Coroutines",
                    "retrofit": "Retrofit",
                    "okhttp": "OkHttp",
                    "moshi": "Moshi",
                    "room": "Room",
                }
                for pattern, name in patterns.items():
                    if pattern in content:
                        frameworks.add(name)
            except Exception:
                pass

    # Kotlin DSL
    settings_kts = root / "settings.gradle.kts"
    if settings_kts.exists():
        frameworks.add("Gradle Kotlin DSL")

    return list(frameworks)


def _detect_csharp_frameworks(root: Path) -> List[str]:
    """Detect C#/.NET frameworks from .csproj, .sln, packages.config."""
    frameworks: set[str] = set()

    # Search for .csproj files
    csproj_files = list(root.rglob("*.csproj"))

    if not csproj_files:
        return []

    try:
        # Read all csproj files
        all_content = ""
        for f in csproj_files[:5]:  # limit
            try:
                all_content += f.read_text(encoding="utf-8", errors="ignore").lower()
            except Exception:
                pass

        patterns = {
            "microsoft.aspnetcore": "ASP.NET Core",
            "microsoft.netcore.app": ".NET Core",
            "microsoft.net5.0": ".NET 5",
            "microsoft.net6.0": ".NET 6",
            "microsoft.net7.0": ".NET 7",
            "microsoft.net8.0": ".NET 8",
            "entityframework": "Entity Framework",
            "entityframeworkcore": "Entity Framework Core",
            "xunit": "xUnit",
            "nunit": "NUnit",
            "moq": "Moq",
            "fluentassertions": "FluentAssertions",
            "automapper": "AutoMapper",
            "mediatr": "MediatR",
            "serilog": "Serilog",
            "nlog": "NLog",
            "blazor": "Blazor",
            "xamarin": "Xamarin",
            "maui": ".NET MAUI",
            "wpf": "WPF",
            "winforms": "Windows Forms",
        }

        for pattern, name in patterns.items():
            if pattern in all_content:
                frameworks.add(name)

        # Check for solution
        if list(root.glob("*.sln")):
            frameworks.add(".NET Solution")
    except Exception:
        pass

    return list(frameworks)


def _detect_ruby_frameworks(root: Path) -> List[str]:
    """Detect Ruby frameworks from Gemfile."""
    frameworks: set[str] = set()
    gemfile = root / "Gemfile"
    if not gemfile.exists():
        return []

    try:
        content = gemfile.read_text(encoding="utf-8").lower()

        patterns = {
            "rails": "Ruby on Rails",
            "sinatra": "Sinatra",
            "hanami": "Hanami",
            "sidekiq": "Sidekiq",
            "rspec": "RSpec",
        }

        for pattern, name in patterns.items():
            if pattern in content:
                frameworks.add(name)
    except Exception:
        pass

    return list(frameworks)
