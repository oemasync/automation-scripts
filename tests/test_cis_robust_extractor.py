"""Tests for helpers/cis_robust_extractor.py GitRoll fixes.

Covers: duplicated header literals (now constants) and the
cognitive-complexity refactors of parse_sections / generate_summary_report.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))

from cis_robust_extractor import (  # noqa: E402
    CISRecommendation,
    CISRobustExtractor,
)


def _extractor(tmp_path):
    return CISRobustExtractor("unused.pdf", str(tmp_path))


def test_header_constants_deduplicated(tmp_path):
    ext = _extractor(tmp_path)
    assert ext.AUDIT_HEADER == "Audit:"
    assert ext.REMEDIATION_HEADER == "Remediation:"
    assert ext.DEFAULT_VALUE_HEADER == "Default Value:"
    assert ext.SECTION_HEADERS == [
        "Profile Applicability:",
        "Description:",
        "Rationale:",
        "Impact:",
        "Audit:",
        "Remediation:",
        "Default Value:",
    ]
    assert ext.HEADER_TO_SECTION["Audit:"] == "audit"
    assert "Audit:" in ext.FALLBACK_PATTERNS["audit"]


FULL_TEXT = """1.1.1 (L1) Ensure 'x' is set (Automated)
Description:
Description body line one.
Rationale: inline rationale text here
Impact:
Impact body
Audit:
Audit body
Remediation:
Remediation body
Default Value:
Default body
"""


def test_parse_sections_line_by_line(tmp_path):
    ext = _extractor(tmp_path)
    sections = ext.parse_sections({"full_text": FULL_TEXT})
    assert sections["description"] == "Description body line one."
    assert sections["rationale"] == "inline rationale text here"
    assert sections["impact"] == "Impact body"
    assert sections["audit"] == "Audit body"
    assert sections["remediation"] == "Remediation body"
    assert sections["default_value"] == "Default body"


def test_parse_sections_regex_fallback(tmp_path):
    # Headers not at line start -> line parser misses them, regex fills in.
    ext = _extractor(tmp_path)
    text = "Description:\nSome description text\nAudit:\nSome audit text\n"
    sections = ext.parse_sections({"full_text": text})
    assert sections["description"]
    assert sections["audit"]


def test_generate_summary_report(tmp_path):
    ext = _extractor(tmp_path)
    ext.recommendations = [
        CISRecommendation(
            cis_id="1.1.1",
            title="t",
            profile="L1",
            description="x" * 20,
            rationale="short",
            impact="y" * 20,
            audit_procedure="z" * 20,
            remediation_procedure="",
        ),
        CISRecommendation(
            cis_id="1.1.2",
            title="t",
            profile="L2",
            description="x" * 20,
            rationale="r" * 20,
            impact="",
            audit_procedure="",
            remediation_procedure="w" * 20,
        ),
    ]
    summary = ext.generate_summary_report()
    assert summary["total_recommendations"] == 2
    assert summary["profiles"] == {"L1": 1, "L2": 1}
    assert summary["sections_with_content"] == {
        "description": 2,
        "rationale": 1,
        "impact": 1,
        "audit_procedure": 1,
        "remediation_procedure": 1,
    }
