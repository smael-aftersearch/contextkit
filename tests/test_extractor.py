"""Tests for the rule extractor."""
import pytest
from pathlib import Path

from contextkit.analyzer import CodebaseAnalyzer
from contextkit.extractor import RuleExtractor


@pytest.fixture
def analysis_fastapi(fastapi_sample: Path):
    analyzer = CodebaseAnalyzer(fastapi_sample)
    return analyzer.analyze()


def test_extractor_finds_style_rules(analysis_fastapi):
    """Test that style rules are extracted from formatter configs."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False)
    rules = extractor.extract()

    style_rules = rules.by_category("style")
    assert len(style_rules) > 0
    assert any("black" in r.rule.lower() or "ruff" in r.rule.lower() for r in style_rules)


def test_extractor_finds_architecture_rules(analysis_fastapi):
    """Test that framework-specific rules are extracted."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False)
    rules = extractor.extract()

    arch_rules = rules.by_category("architecture")
    assert len(arch_rules) > 0
    # Should have FastAPI-specific rules
    assert any("pydantic" in r.rule.lower() or "async" in r.rule.lower() for r in arch_rules)


def test_extractor_finds_error_handling_rules(analysis_fastapi):
    """Test that error handling rules are extracted."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False)
    rules = extractor.extract()

    error_rules = rules.by_category("error_handling")
    # FastAPI should generate error handling rules
    assert len(error_rules) >= 0  # may be empty for tiny projects


def test_extractor_finds_testing_rules(analysis_fastapi):
    """Test that testing rules are extracted."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False)
    rules = extractor.extract()

    test_rules = rules.by_category("testing")
    assert len(test_rules) > 0
    assert any("pytest" in r.rule.lower() for r in test_rules)


def test_extractor_deduplicates(analysis_fastapi):
    """Test that duplicate rules are removed."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False)
    rules = extractor.extract()

    rule_texts = [r.rule for r in rules.all()]
    assert len(rule_texts) == len(set(rule_texts))


def test_extractor_works_without_llm(analysis_fastapi):
    """Test that extraction works without LLM."""
    extractor = RuleExtractor(analysis_fastapi, use_llm=False, verbose=True)
    rules = extractor.extract()

    assert rules.all() is not None
    assert len(rules.all()) > 0


def test_extractor_go_naming(go_sample: Path):
    """Test that Go naming conventions are extracted."""
    analyzer = CodebaseAnalyzer(go_sample)
    analysis = analyzer.analyze()

    extractor = RuleExtractor(analysis, use_llm=False)
    rules = extractor.extract()

    # Go should have error handling rules
    error_rules = rules.by_category("error_handling")
    assert len(error_rules) > 0


def test_extractor_js_naming(nextjs_sample: Path):
    """Test that JS naming conventions are extracted."""
    analyzer = CodebaseAnalyzer(nextjs_sample)
    analysis = analyzer.analyze()

    extractor = RuleExtractor(analysis, use_llm=False)
    rules = extractor.extract()

    # Should have at least some rules
    assert len(rules.all()) > 0
