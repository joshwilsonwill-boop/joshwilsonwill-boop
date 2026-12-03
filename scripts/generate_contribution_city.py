#!/usr/bin/env python3
"""Regenerate the Contribution City SVGs from real GitHub contribution data.

No token, no secrets, no third party service. It fetches the public
contribution calendar page for joshwilsonwill-boop, parses the data-date
and data-level attributes, sums the GitHub intensity levels (0 to 4 per
day) into weekly totals, and rebuilds both city SVGs from the template
in this same scripts/ directory.

If the live fetch fails, it falls back to the verified Dec 3, 2026
snapshot embedded below, so the shipped SVGs are never invented data.
That snapshot: 284 contributions, 30 active days, 369 days covered
2025-11-30 to 2026-12-03, weekly level sums listed in FALLBACK_WEEKS.

Usage: python3 scripts/generate_contribution_city.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import json
import re
import urllib.request
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = HERE / "contribution-city-template.svg"
OUT_DARK = ROOT / "assets" / "contribution-city-dark.svg"
OUT_LIGHT = ROOT / "assets" / "contribution-city-light.svg"
URL = "https://github.com/users/joshwilsonwill-boop/contributions"

# Verified Dec 3, 2026 snapshot, weekly level sums, 53 weeks from 2025-11-30.
FALLBACK_WEEKS = [0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1, 0, 1, 5, 0, 2, 0, 0, 0, 0, 2, 0, 0, 0, 1, 0, 0, 0, 0, 0, 8, 17, 11]
FALLBACK_TOTAL = 284
FALLBACK_ACTIVE = 30
FALLBACK_START = date(2025, 11, 30)
FALLBACK_END = date(2026, 12, 3)

THEMES = {
    "dark": {
        "BG": "#0A0D0C", "TEXT": "#E9EBE6", "MUTED": "#858D87",
        "LINE": "#23282D", "HORIZON": "#B5E61D",
        # tower colours per band: (top, left, right, stroke)
        "BANDS": [
            ("#1E2422", "#121614", "#0E1110", "#23282D"),
            ("#3A4A2E", "#2A3620", "#222B18", "#2A3620"),
            ("#5A7A2E", "#42591F", "#35471A", "#42591F"),
            ("#8AA81F", "#6B8E00", "#557000", "#6B8E00"),
            ("#B5E61D", "#8AA81F", "#6B8E00", "#8AA81F"),
        ],
    },
    "light": {
        "BG": "#F2F4EF", "TEXT": "#101613", "MUTED": "#5C665F",
        "LINE": "#C9CFC6", "HORIZON": "#6E9B00",
        "BANDS": [
            ("#DDE2D8", "#C9CFC6", "#B9C2B4", "#9AA392"),
            ("#9AA88A", "#7A8A6A", "#66755A", "#7A8A6A"),
            ("#7A9A5A", "#5F7A44", "#4E6338", "#5F7A44"),
            ("#8AA81F", "#6B8E00", "#557000", "#6B8E00"),
            ("#B5E61D", "#8AA81F", "#6B8E00", "#8AA81F"),
        ],
    },
}

BAND_LABELS = ["0", "1-2", "3-5", "6-10", "11+"]


def band_index(units):
    if units == 0:
        return 0
    if units <= 2:
        return 1
    if units <= 5:
        return 2
    if units <= 10:
        return 3
    return 4


def fetch_weeks():
    """Return (weeks, total, active, start, end). Weeks start on Sunday."""
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": "signal-atlas/2.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as exc:
        print("live fetch failed (%s), using verified Dec 3, 2026 snapshot" % exc)
        return FALLBACK_WEEKS, FALLBACK_TOTAL, FALLBACK_ACTIVE, FALLBACK_START, FALLBACK_END
    days = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"', html)
    if not days:
        days = re.findall(r'data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)
        days = [(d, int(l)) for l, d in days]
    else:
        days = [(d, int(l)) for d, l in days]
    days.sort()
    if not days:
        raise ValueError("no contribution days parsed from the calendar page")
    total = 0
    active = 0
    weeks = []
    current = []
    for dstr, level in days:
        current.append(level)
        if len(current) == 7:
            weeks.append(sum(current))
            current = []
    if current:
        weeks.append(sum(current))
    # total contributions are not in the level data; read the h2 count if present
    m = re.search(r">\s*(\d[\d,]*)\s+contributions\s+in the last year", html)
    total = int(m.group(1).replace(",", "")) if m else sum(weeks)
    active = sum(1 for _, level in days if level > 0)
    start = date.fromisoformat(days[0][0])
    end = date.fromisoformat(days[-1][0])
    return weeks, total, active, start, end


def build_towers(weeks, theme):
    """One isometric tower per week. Height is proportional to weekly level sum."""
    ground = 380
    unit_h = 9
    out = []
    for i, units in enumerate(weeks):
        cx = 88 + i * 20
        top, left, right, stroke = theme["BANDS"][band_index(units)]
        side_h = units * unit_h
        top_y = ground - side_h - 8
        # top diamond
        out.append(
            f'<polygon points="{cx},{top_y} {cx + 8},{top_y + 4} {cx},{top_y + 8} {cx - 8},{top_y + 4}" '
            f'fill="{top}" stroke="{stroke}" stroke-width="0.75"/>'
        )
        if units > 0:
            out.append(
                f'<polygon points="{cx - 8},{top_y + 4} {cx},{top_y + 8} {cx},{ground} {cx - 8},{ground - 4}" '
                f'fill="{left}" stroke="{stroke}" stroke-width="0.75"/>'
            )
            out.append(
                f'<polygon points="{cx},{top_y + 8} {cx + 8},{top_y + 4} {cx + 8},{ground - 4} {cx},{ground}" '
                f'fill="{right}" stroke="{stroke}" stroke-width="0.75"/>'
            )
            # stack lines, one per unit boundary
            for k in range(1, units):
                y = top_y + 8 + k * unit_h
                out.append(
                    f'<line x1="{cx - 8}" y1="{y - 4}" x2="{cx}" y2="{y}" stroke="{stroke}" stroke-width="0.75"/>'
                )
                out.append(
                    f'<line x1="{cx}" y1="{y}" x2="{cx + 8}" y2="{y - 4}" stroke="{stroke}" stroke-width="0.75"/>'
                )
    return "\n".join(out)


def build_months(start, weeks, theme):
    """Month labels under the ground line, at the first week starting in each month."""
    labels = []
    seen = set()
    last_x = -100
    for i in range(len(weeks)):
        d = start + timedelta(days=7 * i)
        key = (d.year, d.month)
        if key in seen:
            continue
        seen.add(key)
        # Skip a first month that is only a partial week (Nov 30, 2025 is
        # a single day of data), otherwise its label collides with Dec.
        if i == 0 and d.day > 24:
            continue
        x = 88 + i * 20
        if x - last_x < 50:
            continue
        last_x = x
        labels.append(
            f'<text x="{x}" y="404" font-family="ui-monospace, Menlo, Consolas, monospace" '
            f'font-size="11" letter-spacing="2" fill="{theme["MUTED"]}">{d.strftime("%b").upper()}</text>'
        )
    return "\n".join(labels)


def build_legend(theme):
    parts = []
    x = 980
    for band, label in enumerate(BAND_LABELS):
        top, _, _, _ = theme["BANDS"][band]
        cx = x + band * 56
        parts.append(
            f'<polygon points="{cx},440 {cx + 7},444 {cx},448 {cx - 7},444" fill="{top}"/>'
        )
        parts.append(
            f'<text x="{cx + 12}" y="448" font-family="ui-monospace, Menlo, Consolas, monospace" '
            f'font-size="11" fill="{theme["MUTED"]}">{label}</text>'
        )
    return "\n".join(parts)


def render(theme_name):
    weeks, total, active, start, end = fetch_weeks()
    peak_i = max(range(len(weeks)), key=lambda i: weeks[i])
    peak_start = start + timedelta(days=7 * peak_i)
    theme = THEMES[theme_name]
    svg = TEMPLATE.read_text(encoding="utf-8")
    svg = svg.replace("__BG__", theme["BG"])
    svg = svg.replace("__TEXT__", theme["TEXT"])
    svg = svg.replace("__MUTED__", theme["MUTED"])
    svg = svg.replace("__LINE__", theme["LINE"])
    svg = svg.replace("__HORIZON__", theme["HORIZON"])
    def _fmt(d):
        return "%s %d, %s" % (d.strftime("%b").upper(), d.day, d.year)
    svg = svg.replace("__RANGE__", "%s TO %s" % (_fmt(start), _fmt(end)))
    svg = svg.replace("__TOTAL__", str(total))
    svg = svg.replace("__ACTIVE__", str(active))
    svg = svg.replace("__ASOF__", _fmt(end))
    svg = svg.replace("__PEAK__", _fmt(peak_start))
    svg = svg.replace("__TOWERS__", build_towers(weeks, theme))
    svg = svg.replace("__MONTHS__", build_months(start, weeks, theme))
    svg = svg.replace("__LEGEND__", build_legend(theme))
    return svg, weeks, total, active, start, end


def main():
    dark, weeks, total, active, start, end = render("dark")
    light, _, _, _, _, _ = render("light")
    OUT_DARK.parent.mkdir(parents=True, exist_ok=True)
    OUT_DARK.write_text(dark, encoding="utf-8")
    OUT_LIGHT.write_text(light, encoding="utf-8")
    print("weeks: %d, total: %d, active days: %d, range: %s to %s" % (len(weeks), total, active, start, end))
    print("wrote %s" % OUT_DARK)
    print("wrote %s" % OUT_LIGHT)


if __name__ == "__main__":
    main()
