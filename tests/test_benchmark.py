"""Tests for the benchmark module."""
import pytest
from pathlib import Path

from contextkit.benchmark import Benchmark, BenchmarkReport


def test_benchmark_creates_report(fastapi_sample: Path):
    """Test that benchmark creates a report."""
    bench = Benchmark(iterations=1)
    report = bench.run(fastapi_sample)
    assert isinstance(report, BenchmarkReport)
    assert len(report.results) == 1


def test_benchmark_measures_steps(fastapi_sample: Path):
    """Test that benchmark measures all steps."""
    bench = Benchmark(iterations=1)
    report = bench.run(fastapi_sample)

    first_result = report.results[0]
    expected_steps = ["analyze", "extract", "generate", "aggregate", "export"]
    for step in expected_steps:
        assert step in first_result.durations
        assert len(first_result.durations[step]) > 0


def test_benchmark_calculates_token_savings(fastapi_sample: Path):
    """Test that benchmark calculates token savings."""
    bench = Benchmark(iterations=1)
    report = bench.run(fastapi_sample)

    assert report.raw_tokens > 0
    assert report.smart_tokens > 0
    assert 0 <= report.savings_pct <= 100


def test_benchmark_iterations(fastapi_sample: Path):
    """Test that benchmark respects iteration count."""
    bench = Benchmark(iterations=3)
    report = bench.run(fastapi_sample)
    assert len(report.results) == 3


def test_benchmark_report_total_time(fastapi_sample: Path):
    """Test that report computes total time."""
    bench = Benchmark(iterations=1)
    report = bench.run(fastapi_sample)
    total = report.total_time()
    assert total > 0