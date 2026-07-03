"""Token usage analytics."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional

from .analyzer import CodebaseAnalysis
from .aggregator import Knowledge


@dataclass
class TokenStats:
    """Token usage statistics."""
    raw_tokens: int
    smart_tokens: int
    savings_pct: float
    monthly_savings: float


class TokenAnalytics:
    """Calculates token usage before and after contextkit optimization."""

    # Approximate tokens per character (English text, conservative)
    CHARS_PER_TOKEN = 4

    # Claude Sonnet 4.5 pricing (per million tokens, input)
    COST_PER_M_TOKENS = 3.00  # USD

    def __init__(self, analysis: CodebaseAnalysis, knowledge: Optional[Knowledge] = None):
        self.analysis = analysis
        self.knowledge = knowledge

    def calculate(self) -> Dict[str, float]:
        """Calculate token usage comparison."""
        # Raw: all source files content
        raw_tokens = self._estimate_raw_tokens()

        # Smart: just the generated context
        smart_tokens = self._estimate_smart_tokens()

        if raw_tokens == 0:
            savings_pct = 0.0
        else:
            savings_pct = max(0, (1 - smart_tokens / raw_tokens) * 100)

        # Monthly savings (10 devs, 50 prompts/day, 22 working days)
        prompts_per_month = 10 * 50 * 22  # 11,000 prompts
        tokens_saved = max(0, raw_tokens - smart_tokens) * prompts_per_month
        monthly_savings = (tokens_saved / 1_000_000) * self.COST_PER_M_TOKENS

        return {
            "raw_tokens": raw_tokens,
            "smart_tokens": smart_tokens,
            "savings_pct": savings_pct,
            "monthly_savings": monthly_savings,
        }

    def _estimate_raw_tokens(self) -> int:
        """Estimate tokens if AI had to read all source code."""
        # Use line count as proxy
        # Average 50 chars per line, 4 chars per token
        chars_per_line = 50
        total_chars = self.analysis.total_lines * chars_per_line
        return total_chars // self.CHARS_PER_TOKEN

    def _estimate_smart_tokens(self) -> int:
        """Estimate tokens for the generated context."""
        if not self.knowledge:
            # Just rules
            return 2000  # Conservative estimate

        # Sum up all doc contents + rules
        total_chars = 0

        for doc in self.knowledge.docs:
            total_chars += len(doc.content)

        for rule in self.knowledge.rules.all():
            total_chars += len(rule.rule) + 50  # +50 for category/evidence

        # Add some overhead for structure
        total_chars += 500

        return total_chars // self.CHARS_PER_TOKEN
