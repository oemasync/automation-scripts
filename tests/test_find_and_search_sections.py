"""Tests for helpers/find_missing_sections.py + search_specific_section.py.

Covers the GitRoll cognitive-complexity refactors (behavior preserved,
incl. the fixed title group index in find_missing_sections) using a
fake pdfplumber module, so no real PDF is needed.
"""

import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "helpers"))


class _FakePage:
    def __init__(self, text):
        self._text = text

    def extract_text(self):
        return self._text


class _FakePdf:
    def __init__(self, pages):
        self.pages = [_FakePage(t) for t in pages]

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def _install_fake_pdfplumber(pages):
    fake = types.ModuleType("pdfplumber")
    fake.open = lambda _path: _FakePdf(pages)
    sys.modules["pdfplumber"] = fake


def test_find_missing_sections_collects(monkeypatch, capsys):
    _install_fake_pdfplumber(
        [
            "18.6.1.1 (L1) Disable IPv6 (Ensure TCPIP6 Parameter x) (Automated)\n",
            "18.6.2 (L2) Turn off Something (Automated)\n",
        ]
    )
    import find_missing_sections

    matches = find_missing_sections.find_complex_titles(
        pdf_path="unused.pdf", start_page=1, end_page=2
    )
    out = capsys.readouterr().out
    assert matches
    assert matches[0]["cis_id"] == "18.6.1.1"
    assert matches[0]["action"] == "Disable"
    # Fixed group index: title text, not the automation word.
    assert "Title: Disable IPv6" in out or "Disable IPv6" in out
    find_missing_sections.print_summary(matches)
    assert "SUMMARY" in capsys.readouterr().out


def test_search_specific_section_reports(monkeypatch, capsys):
    _install_fake_pdfplumber(
        [
            "no match here\n",
            "18.6.19.2.1 (L2) Disable IPv6 (Ensure TCPIP6) (Automated)\n",
        ]
    )
    import search_specific_section

    search_specific_section.search_specific_section(
        pdf_path="unused.pdf", start_page=1, end_page=2
    )
    out = capsys.readouterr().out
    assert "FOUND SECTION 18.6.19.2.1 ON PAGE 2" in out
    assert "Profile: L2" in out
    assert "Automation: Automated" in out
