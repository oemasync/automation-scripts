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


def print_section_context(target_section, page_num, text):
    """Print the lines around the target section on a page."""
    print(f"\n=== FOUND SECTION {target_section} ON PAGE {page_num} ===")
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if target_section in line:
            print(f"Line {i}: {line}")
            print_surrounding_lines(lines, i)
            break


def print_surrounding_lines(lines, index):
    """Print two lines before/after the given line index."""
    start_idx = max(0, index - 2)
    end_idx = min(len(lines), index + 3)
    for j in range(start_idx, end_idx):
        print(f"  {j}: {lines[j]}")


def print_full_title(target_section, text):
    """Extract and print the full title pattern for the target section."""
    title_pattern = f"{re.escape(target_section)}\\s+\\((L1|L2|BL)\\)\\s+(.+?)\\((Automated|Manual)\\)"
    title_match = re.search(title_pattern, text, re.DOTALL)
    if not title_match:
        return
    profile = title_match.group(1)
    title = title_match.group(2)
    automation = title_match.group(3)
    print("\nFull title pattern:")
    print(f"  CIS ID: {target_section}")
    print(f"  Profile: {profile}")
    print(f"  Title: {title}")
    print(f"  Automation: {automation}")
    print_action_word(title)


def print_action_word(title):
    """Print the action word starting a title, or note a complex pattern."""
    action_match = re.search(ACTION_PATTERN, title)
    if action_match:
        print(f"  Action word: {action_match.group(1)}")
    else:
        print("  Action word: Complex pattern")


def report_target_page(target_section, page_num, text):
    """Report one page that contains the target section."""
    print_section_context(target_section, page_num, text)
    print_full_title(target_section, text)


def search_specific_section(
    pdf_path=PDF_PATH,
    start_page=START_PAGE,
    end_page=END_PAGE,
    target_section=TARGET_SECTION,
):
    """Search for section 18.6.19.2.1"""
    with pdfplumber.open(pdf_path) as pdf:
        for page_num in range(start_page, end_page + 1):
            if page_num > len(pdf.pages):
                break

            text = pdf.pages[page_num - 1].extract_text()
            if target_section in text:
                report_target_page(target_section, page_num, text)


if __name__ == "__main__":
    search_specific_section()
