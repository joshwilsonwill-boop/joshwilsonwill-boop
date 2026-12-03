#!/usr/bin/env python3
"""Sync the README section 06 paragraph from the shared contribution data.

The README states the contribution figures in plain text, and that
text used to be hand edited, which is how it drifted to 292 while the
generated SVGs said 294. This script patches only the figures in the
first sentence of the section 06 paragraph, from the same
ContributionData object the city and snake generators use, so the
README, the city, and the snake always agree.

The first sentence names the window by its real dates, never as one
calendar year: the window GitHub returns is 369 days, Nov 30, 2025 to
Dec 3, 2026, so the sentence reads "N contributions across the full
contribution window, <start> to <end>, M active days."

It touches nothing else in the README. If the paragraph is not found
in the expected shape, it raises instead of guessing.

Usage: python3 scripts/sync_readme_stats.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
README = ROOT / "README.md"

# The first sentence of the section 06 paragraph, with the figures as
# capture groups: total, window start date, window end date, active
# days, peak week date.
PARAGRAPH_RE = re.compile(
    r"(\d+) contributions across the full contribution window, "
    r"([^.]+) to ([^.]+), (\d+) active days\. Peak week ([^.]+)\."
)


def sync(data):
    text = README.read_text(encoding="utf-8")
    m = PARAGRAPH_RE.search(text)
    if not m:
        raise ValueError("section 06 figures paragraph not found in README.md")
    replacement = (
        "%d contributions across the full contribution window, %s to %s, "
        "%d active days. Peak week %s."
        % (
            data.total,
            contribution_data.fmt_date(data.start),
            contribution_data.fmt_date(data.end),
            data.active,
            contribution_data.fmt_date(data.peak_start),
        )
    )
    new_text = text[: m.start()] + replacement + text[m.end():]
    if new_text != text:
        contribution_data.write_atomic(README, new_text)
        print("README section 06 figures updated: %s" % replacement)
    else:
        print("README section 06 figures already in sync: %s" % replacement)
    return replacement


def main():
    data = contribution_data.load()
    sync(data)
    print(data.summary())
    return data


if __name__ == "__main__":
    main()
