"""Knowledge aggregator - combines analysis, rules, and docs into a single structure."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .analyzer import CodebaseAnalysis
from .extractor import ExtractedRules
from .generator import GeneratedDoc


@dataclass
class Knowledge:
    """Combined knowledge about a codebase."""
    project_name: str
    description: Optional[str]
    analysis: CodebaseAnalysis
    rules: ExtractedRules
    docs: List[GeneratedDoc]
    rule_count: int = 0
    doc_count: int = 0

    def __post_init__(self):
        if self.rule_count == 0:
            self.rule_count = len(list(self.rules.all()))
        if self.doc_count == 0:
            self.doc_count = len(self.docs)


class KnowledgeAggregator:
    """Aggregates analysis, rules, and docs into a unified knowledge object."""

    def __init__(
        self,
        analysis: CodebaseAnalysis,
        rules: ExtractedRules,
        docs: List[GeneratedDoc],
        project_name: Optional[str] = None,
    ):
        self.analysis = analysis
        self.rules = rules
        self.docs = docs
        self.project_name_override = project_name

    def aggregate(self) -> Knowledge:
        """Create the unified knowledge object."""
        knowledge = Knowledge(
            project_name=self.project_name_override or self.analysis.project_name,
            description=self.analysis.description,
            analysis=self.analysis,
            rules=self.rules,
            docs=self.docs,
        )
        return knowledge
