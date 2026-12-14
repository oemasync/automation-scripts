#!/usr/bin/env python3
"""
Find missing sections with complex title patterns
"""

import pdfplumber
import re

PDF_PATH = "docs/CIS_Microsoft_Windows_11_Stand-alone_Benchmark_v4.0.0.pdf"
START_PAGE = 540
END_PAGE = 580

# Pattern for "Disable IPv6 (Ensure TCPIP6 Parameter...)"
COMPLEX_PATTERNS = [
    r"(\d+\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)\s+(Disable|Enable|Turn off|Turn on)\s+([^(]+)\(Ensure",
    r"(\d+\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)\s+(Disable|Enable|Turn off|Turn on)\s+([^(]+)\((Automated|Manual)\)",
]

# CIS IDs starting with 18.6
CIS_186_PATTERN = r"(18\.6\.\d+(?:\.\d+)*)\s+\((L1|L2|BL)\)"


def report_cis_186_titles(page_num, text):
    """Print 18.6.* CIS IDs found on a page, with their titles."""
    cis_matches = re.findall(CIS_186_PATTERN, text)
    if not cis_matches:
        return
    print(f"\n=== PAGE {page_num} - CIS IDs found ===")
    for cis_id, profile in cis_matches:
        print(f"  - {cis_id} ({profile})")
        extract_and_print_title(cis_id, profile, text)


def extract_and_print_title(cis_id, profile, text):
    """Extract and print the title following a CIS ID on a page."""
    # Title is group 1 (cis_id/profile are literal text in the pattern).
    # NOTE: the pre-refactor code double-escaped the parens and used
    # group(3), so this branch never matched; single-escape + group(1)
    # restores the intended title extraction.
    title_pattern = f"{re.escape(cis_id)}\\s+\\({re.escape(profile)}\\)\\s+(.+?)\\((Automated|Manual)\\)"
    title_match = re.search(title_pattern, text)
    if title_match:
        title = title_match.group(1)
        print(f"    Title: {title}")


def collect_complex_matches(page_num, text, found_matches):
    """Find complex-title pattern matches on a page and append them."""
    for pattern in COMPLEX_PATTERNS:
        for match in re.findall(pattern, text):
            # Pattern 1 has 4 groups, pattern 2 has 5; first 4 are shared.
            cis_id, profile, action, title_part = match[:4]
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


def find_complex_titles(pdf_path=PDF_PATH, start_page=START_PAGE, end_page=END_PAGE):
    """Search for complex title patterns in the PDF"""
    found_matches = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page, end_page + 1):
            if page_num > len(pdf.pages):
                break

            text = pdf.pages[page_num - 1].extract_text()
            report_cis_186_titles(page_num, text)
            collect_complex_matches(page_num, text, found_matches)

    return found_matches


def print_summary(found_matches):
    """Print the final summary of complex title patterns found."""
    print("\n=== SUMMARY ===")
    print(f"Found {len(found_matches)} complex title patterns")
    for match in found_matches:
        print(
            f"Page {match['page']}: {match['cis_id']} - {match['action']} {match['title']}"
        )


if __name__ == "__main__":
    matches = find_complex_titles()
    print_summary(matches)
