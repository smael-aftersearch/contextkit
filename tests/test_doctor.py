"""Tests for the doctor module."""
import pytest
from pathlib import Path

from contextkit.doctor import Doctor, DoctorReport, HealthStatus


def test_doctor_runs(tmp_path: Path):
    """Test doctor runs successfully on a project."""
    doctor = Doctor(tmp_path)
    report = doctor.run()
    assert isinstance(report, DoctorReport)
    assert len(report.checks) > 0


def test_doctor_checks_python_version(tmp_path: Path):
    """Test that Python version is checked."""
    doctor = Doctor(tmp_path)
    report = doctor.run()
    python_check = next(c for c in report.checks if c.name == "Python version")
    assert python_check.status == HealthStatus.OK


def test_doctor_warns_no_config(tmp_path: Path):
    """Test that missing config file is flagged."""
    doctor = Doctor(tmp_path)
    report = doctor.run()
    config_check = next(c for c in report.checks if c.name == "Config file")
    # In tmp_path there shouldn't be a config
    assert config_check.status == HealthStatus.WARNING


def test_doctor_detects_config_file(tmp_path: Path):
    """Test that existing config is detected."""
    (tmp_path / ".contextkit.yml").write_text("output_dir: .ai-context\n")
    doctor = Doctor(tmp_path)
    report = doctor.run()
    config_check = next(c for c in report.checks if c.name == "Config file")
    assert config_check.status == HealthStatus.OK


def test_doctor_warns_no_output_dir(tmp_path: Path):
    """Test that missing output dir is flagged."""
    doctor = Doctor(tmp_path)
    report = doctor.run()
    output_check = next(c for c in report.checks if c.name == "Output directory")
    assert output_check.status == HealthStatus.WARNING


def test_doctor_detects_output_dir(tmp_path: Path):
    """Test that existing output dir is detected."""
    output_dir = tmp_path / ".ai-context"
    output_dir.mkdir()
    (output_dir / "test.md").write_text("content")
    doctor = Doctor(tmp_path)
    report = doctor.run()
    output_check = next(c for c in report.checks if c.name == "Output directory")
    assert output_check.status == HealthStatus.OK


def test_doctor_auto_fix_creates_config(tmp_path: Path):
    """Test that doctor --fix creates missing config."""
    doctor = Doctor(tmp_path, auto_fix=True)
    report = doctor.run_and_fix()
    assert (tmp_path / ".contextkit.yml").exists()


def test_doctor_report_counts(tmp_path: Path):
    """Test that report counts are correct."""
    doctor = Doctor(tmp_path)
    report = doctor.run()
    assert report.ok_count + report.warning_count + report.error_count == len(report.checks)