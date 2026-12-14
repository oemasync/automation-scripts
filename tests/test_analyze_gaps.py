"""Tests for helpers/analyze_gaps.py (GitRoll: unused ``script_type`` param)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

from analyze_gaps import extract_existing_scripts  # noqa: E402


def test_extract_existing_scripts_without_script_type(tmp_path):
    (tmp_path / "1.1.1-audit-password-history.ps1").write_text("", encoding="utf-8")
    (tmp_path / "2.3.1-remediate-some-setting.ps1").write_text("", encoding="utf-8")
    (tmp_path / "not-a-cis-script.ps1").write_text("", encoding="utf-8")
    nested = tmp_path / "nested"
    nested.mkdir()
    (nested / "18.6.19.2.1-audit-ipv6.ps1").write_text("", encoding="utf-8")

    result = extract_existing_scripts(tmp_path)

    assert result == {"1.1.1", "2.3.1", "18.6.19.2.1"}
