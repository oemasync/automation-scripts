#!/usr/bin/env python3
"""
Find missing sections with complex title patterns
"""

import pdfplumber
import re

PDF_PATH = "docs/CIS_Microsoft_Windows_11_Stand-alone_Benchmark_v4.0.0.pdf"
START_PAGE = 540
END_PAGE = 580
CIS_186_PATTERN = r"(18\.6\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)"
COMPLEX_PATTERNS = [
    r"(\d+\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)\s+(Disable|Enable|Turn off|Turn on)\s+([^(]+)\(Ensure",
    r"(\d+\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)\s+(Disable|Enable|Turn off|Turn on)\s+([^(]+)\((Automated|Manual)\)",
]


def _print_cis_titles(page_num, text, cis_matches):
    if not cis_matches:
        return
    print(f"\n=== PAGE {page_num} - CIS IDs found ===")
    for cis_id, profile in cis_matches:
        print(f"  - {cis_id} ({profile})")
        # Extract the title that follows
        title_pattern = f"{re.escape(cis_id)}\s+\\({re.escape(profile)}\\)\s+(.+?)\\((Automated|Manual)\\)"
        title_match = re.search(title_pattern, text)
        if title_match:
            print(f"    Title: {title_match.group(3)}")


def _collect_complex_matches(page_num, text, found_matches):
    for pattern in COMPLEX_PATTERNS:
        for match in re.findall(pattern, text):
            cis_id, profile, action, title_part, _ = match
            print(f"\nComplex pattern found on page {page_num}:")
            print(f"  CIS ID: {cis_id}")
            print(f"  Profile: {profile}")
            print(f"  Action: {action}")
            print(f"  Title: {title_part}")
            found_matches.append(
                {
                    "page": page_num,
                    "cis_id": cis_id,
                    "profile": profile,
                    "action": action,
                    "title": title_part,
                }
            )


def _process_page(page_num, text, found_matches):
    _print_cis_titles(page_num, text, re.findall(CIS_186_PATTERN, text))
    _collect_complex_matches(page_num, text, found_matches)


def find_complex_titles():
    """Search for complex title patterns in the PDF"""
    found_matches = []
    with pdfplumber.open(PDF_PATH) as pdf:
        for page_num in range(START_PAGE, END_PAGE + 1):
            if page_num > len(pdf.pages):
                break
            text = pdf.pages[page_num - 1].extract_text()
            _process_page(page_num, text, found_matches)
    return found_matches


if __name__ == "__main__":
    matches = find_complex_titles()
    print("\n=== SUMMARY ===")
    print(f"Found {len(matches)} complex title patterns")
    for match in matches:
        print(f"Page {match['page']}: {match['cis_id']} - {match['action']} {match['title']}")
