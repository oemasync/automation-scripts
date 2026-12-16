#!/usr/bin/env python3
"""
Search for specific section 18.6.19.2.1
"""

import pdfplumber
import re

PDF_PATH = "docs/CIS_Microsoft_Windows_11_Stand-alone_Benchmark_v4.0.0.pdf"
START_PAGE = 39
END_PAGE = 1288
TARGET_SECTION = "18.6.19.2.1"
ACTION_PATTERN = r"^(Ensure|Configure|Disable|Enable|Turn off|Turn on)"


def _print_context(text, page_num):
    print(f"\n=== FOUND SECTION {TARGET_SECTION} ON PAGE {page_num} ===")
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if TARGET_SECTION not in line:
            continue
        print(f"Line {i}: {line}")
        start_idx = max(0, i - 2)
        end_idx = min(len(lines), i + 3)
        for j in range(start_idx, end_idx):
            print(f"  {j}: {lines[j]}")
        break


def _print_title_pattern(text):
    title_pattern = f"{re.escape(TARGET_SECTION)}\s+\((L1|L2|BL)\)\s+(.+?)\((Automated|Manual)\)"
    title_match = re.search(title_pattern, text, re.DOTALL)
    if not title_match:
        return
    profile, title, automation = title_match.group(1), title_match.group(2), title_match.group(3)
    print("\nFull title pattern:")
    print(f"  CIS ID: {TARGET_SECTION}")
    print(f"  Profile: {profile}")
    print(f"  Title: {title}")
    print(f"  Automation: {automation}")
    action_match = re.search(ACTION_PATTERN, title)
    print(f"  Action word: {action_match.group(1) if action_match else 'Complex pattern'}")


def _process_page(page_num, text):
    if TARGET_SECTION not in text:
        return
    _print_context(text, page_num)
    _print_title_pattern(text)


def search_specific_section():
    """Search for section 18.6.19.2.1"""
    with pdfplumber.open(PDF_PATH) as pdf:
        for page_num in range(START_PAGE, END_PAGE + 1):
            if page_num > len(pdf.pages):
                break
            _process_page(page_num, pdf.pages[page_num - 1].extract_text())


if __name__ == "__main__":
    search_specific_section()
