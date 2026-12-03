#!/usr/bin/env python3
"""Shared contribution data for SIGNAL ATLAS. Single source of truth.

Every figure in the profile that comes from GitHub contribution data
flows through this module: the Contribution City SVGs, the Contribution
Snake SVG, and the README section 06 paragraph. No other file fetches
the calendar page or hardcodes a contribution total.

Definitions, so the numbers cannot drift apart:
- total: the contribution count read from the public contribution
  calendar page, not a sum of levels. Levels are intensity bands,
  not contribution counts.
- active days: days with level greater than 0, measured over the
  calendar GitHub returns (the last 365 days, Sunday padded to whole
  weeks, so 369 days when the window starts on a Sunday).
- peak week: the week with the highest summed daily levels. Ties go
  to the earliest week. Its start date is the Sunday of that week.
- weeks: daily levels chunked into Sunday-start weeks from the first
  day GitHub returns. The last week may be partial.

If the live fetch fails, or SIGNAL_ATLAS_FORCE_SNAPSHOT=1 is set, the
module reads the verified snapshot in scripts/contribution-data-
2026-12-03.json and reports source "snapshot". The snapshot is
refreshed from a live fetch whenever the numbers move; it is never
invented data.

Usage:
    from contribution_data import load
    data = load()
    print(data.total, data.active, data.peak_start)
"""
import json
import os
import re
import urllib.request
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SNAPSHOT = HERE / "contribution-data-2026-12-03.json"
URL = "https://github.com/users/joshwilsonwill-boop/contributions"


class ContributionData:
    """One fetched (or snapshotted) contribution calendar."""

    def __init__(self, days, total, source):
        # days: sorted list of (date, level 0 to 4)
        self.days = sorted(days)
        self.total = int(total)
        self.source = source
        self.start = self.days[0][0]
        self.end = self.days[-1][0]
        self.active = sum(1 for _, level in self.days if level > 0)
        self.weeks, self.week_starts = weeks_from_days(self.days)
        self.peak_index = max(range(len(self.weeks)), key=lambda i: self.weeks[i])
        self.peak_sum = self.weeks[self.peak_index]
        self.peak_start = self.week_starts[self.peak_index]

    def summary(self):
        return (
            "source: %s, weeks: %d, days: %d, total: %d, active days: %d, "
            "range: %s to %s, peak week: %s (sum %d)"
            % (
                self.source,
                len(self.weeks),
                len(self.days),
                self.total,
                self.active,
                self.start,
                self.end,
                self.peak_start,
                self.peak_sum,
            )
        )


def weeks_from_days(days):
    """Chunk sorted (date, level) days into Sunday-start weeks.

    Returns (weekly level sums, week start dates). The first day
    GitHub returns is a Sunday, so chunking in order gives Sunday-start
    weeks; the last week may be partial.
    """
    weeks = []
    starts = []
    current = []
    for d, level in days:
        if not current:
            starts.append(d)
        current.append(level)
        if len(current) == 7:
            weeks.append(sum(current))
            current = []
    if current:
        weeks.append(sum(current))
    return weeks, starts


def parse_calendar(html):
    """Parse the public contributions page. Returns (days, total)."""
    days = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not days:
        days = re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
        days = [(d, int(level)) for level, d in days]
    else:
        days = [(d, int(level)) for d, level in days]
    if not days:
        raise ValueError("no contribution days parsed from the calendar page")
    days = sorted((date.fromisoformat(d), level) for d, level in days)
    # The total lives in the page heading. The pattern matches up to
    # "in the" so our code never repeats GitHub's own page label for
    # the window; the window is 369 days, not one calendar year.
    m = re.search(r">\s*(\d[\d,]*)\s+contributions\s+in\s+the", html)
    if not m:
        raise ValueError("contribution total not found on the calendar page")
    return days, int(m.group(1).replace(",", ""))


def load_snapshot():
    """Read the verified snapshot. Returns a ContributionData."""
    data = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    days = [(date.fromisoformat(d), int(level)) for d, level in data["days"]]
    return ContributionData(days, int(data["total_contributions"]), "snapshot")


def load(force_snapshot=False):
    """Fetch the live calendar, or the snapshot if that fails.

    Returns a ContributionData and prints which source was used.
    Never raises for a network failure: the snapshot is the fallback.
    """
    if force_snapshot or os.environ.get("SIGNAL_ATLAS_FORCE_SNAPSHOT"):
        print("forced snapshot run, skipping the live fetch")
        return load_snapshot()
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "signal-atlas/2.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as exc:
        print("live fetch failed (%s), using snapshot" % exc)
        return load_snapshot()
    try:
        days, total = parse_calendar(html)
    except ValueError as exc:
        print("live parse failed (%s), using snapshot" % exc)
        return load_snapshot()
    return ContributionData(days, total, "live")


def snapshot_payload(data):
    """The JSON shape stored in the snapshot file, built from live data."""
    weeks = []
    for i, start in enumerate(data.week_starts):
        chunk = data.days[i * 7:(i + 1) * 7]
        weeks.append(
            {
                "week": i,
                "start": start.isoformat(),
                "levels": [level for _, level in chunk],
                "sum": data.weeks[i],
            }
        )
    return {
        "total_contributions": data.total,
        "as_of": data.end.isoformat(),
        "days": [[d.isoformat(), level] for d, level in data.days],
        "weeks": weeks,
    }


def refresh_snapshot():
    """Fetch live data and rewrite the snapshot file from it.

    Returns the fresh ContributionData. Raises if the live fetch or
    parse fails, so a bad fetch never overwrites a good snapshot.
    """
    req = urllib.request.Request(URL, headers={"User-Agent": "signal-atlas/2.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode("utf-8", "replace")
    days, total = parse_calendar(html)
    data = ContributionData(days, total, "live")
    write_snapshot(data)
    print("snapshot refreshed: %s" % data.summary())
    return data


def write_snapshot(data):
    """Rewrite the snapshot file from an already loaded ContributionData.

    No network call: the data is the same object the generators used,
    so the snapshot cannot disagree with the shipped SVGs or README.
    """
    payload = snapshot_payload(data)
    write_atomic(SNAPSHOT, json.dumps(payload, indent=1) + "\n")


def fmt_date(d):
    """Dec 3, 2026 style, for SVG and README text."""
    return "%s %d, %s" % (d.strftime("%b"), d.day, d.year)


def write_atomic(path, text, validate=None):
    """Write text to path via a temp file, only after validation.

    validate, if given, is called on the text and must raise on bad
    content. The existing file is never touched if validation fails.
    """
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    if validate is not None:
        validate(text)
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def validate_svg(text):
    """Raise if the text is not well-formed XML."""
    import xml.etree.ElementTree as ET

    ET.fromstring(text)
