"""Language detection module."""
from __future__ import annotations

from typing import Dict, List
from pathlib import Path


# Map file extensions to language names
EXT_TO_LANG = {
    ".py": "Python",
    ".pyx": "Python",
    ".pyi": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".go": "Go",
    ".rs": "Rust",
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".rb": "Ruby",
    ".php": "PHP",
    ".cs": "C#",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".c": "C",
    ".h": "C",
    ".hpp": "C++",
    ".swift": "Swift",
    ".m": "Objective-C",
    ".scala": "Scala",
    ".r": "R",
    ".lua": "Lua",
    ".dart": "Dart",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".clj": "Clojure",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".sql": "SQL",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "SCSS",
    ".less": "CSS",
    ".vue": "Vue",
    ".svelte": "Svelte",
}


def detect_languages(file_list: List[str]) -> Dict[str, int]:
    """
    Detect programming languages from a list of file paths.

    Returns a dict mapping language name -> file count.
    """
    langs: Dict[str, int] = {}
    for file_path in file_list:
        ext = Path(file_path).suffix.lower()
        lang = EXT_TO_LANG.get(ext)
        if lang:
            langs[lang] = langs.get(lang, 0) + 1

    # Sort by count descending
    return dict(sorted(langs.items(), key=lambda x: x[1], reverse=True))
