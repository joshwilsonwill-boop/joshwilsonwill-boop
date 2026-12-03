#!/usr/bin/env python3
"""Regenerate the Contribution City SVGs from real GitHub contribution data.

No token, no secrets, no third party service. All data comes from the
shared contribution_data module, which fetches the public contribution
calendar page for joshwilsonwill-boop and falls back to the verified
snapshot if the fetch fails. This script fetches once and renders both
themes from the same data, so the two SVGs can never disagree.

Tower height is weekly contribution intensity, GitHub levels 0 to 4
per day, summed per week. Weeks with no activity still draw a low
grey base block one unit high, so the skyline reads as a continuous
city instead of a flat line with a few towers. Heights stay
proportional to the real weekly sums; nothing is smoothed.

Outputs are written atomically: each SVG is validated as well-formed
XML before it replaces the shipped file, so a failed generation never
corrupts an existing asset.

Usage: python3 scripts/generate_contribution_city.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = HERE / "contribution-city-template.svg"
OUT_DARK = ROOT / "assets" / "contribution-city-dark.svg"
OUT_LIGHT = ROOT / "assets" / "contribution-city-light.svg"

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


def build_towers(weeks, theme):
    """One isometric tower per week. Height is proportional to weekly level sum.

    A week with no activity draws a low base block one unit high in
    the band 0 colour, so the skyline stays continuous.
    """
    ground = 380
    unit_h = 9
    out = []
    for i, units in enumerate(weeks):
        cx = 88 + i * 20
        top, left, right, stroke = theme["BANDS"][band_index(units)]
        # Zero weeks still get a one-unit base block.
        height_units = max(units, 1)
        side_h = height_units * unit_h
        top_y = ground - side_h - 8
        # top diamond
        out.append(
            f'<polygon points="{cx},{top_y} {cx + 8},{top_y + 4} {cx},{top_y + 8} {cx - 8},{top_y + 4}" '
            f'fill="{top}" stroke="{stroke}" stroke-width="0.75"/>'
        )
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
            f'font-size="13" letter-spacing="2" fill="{theme["MUTED"]}">{d.strftime("%b").upper()}</text>'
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
            f'font-size="13" fill="{theme["MUTED"]}">{label}</text>'
        )
    return "\n".join(parts)


def render(data, theme_name):
    theme = THEMES[theme_name]
    svg = TEMPLATE.read_text(encoding="utf-8")
    svg = svg.replace("__BG__", theme["BG"])
    svg = svg.replace("__TEXT__", theme["TEXT"])
    svg = svg.replace("__MUTED__", theme["MUTED"])
    svg = svg.replace("__LINE__", theme["LINE"])
    svg = svg.replace("__HORIZON__", theme["HORIZON"])
    svg = svg.replace("__WEEKS__", str(len(data.weeks)))
    svg = svg.replace(
        "__RANGE__",
        "%s TO %s" % (contribution_data.fmt_date(data.start).upper(), contribution_data.fmt_date(data.end).upper()),
    )
    svg = svg.replace("__TOTAL__", str(data.total))
    svg = svg.replace("__ACTIVE__", str(data.active))
    svg = svg.replace("__ASOF__", contribution_data.fmt_date(data.end).upper())
    svg = svg.replace("__PEAK__", contribution_data.fmt_date(data.peak_start).upper())
    svg = svg.replace("__TOWERS__", build_towers(data.weeks, theme))
    svg = svg.replace("__MONTHS__", build_months(data.start, data.weeks, theme))
    svg = svg.replace("__LEGEND__", build_legend(theme))
    return svg


def main():
    data = contribution_data.load()
    dark = render(data, "dark")
    light = render(data, "light")
    OUT_DARK.parent.mkdir(parents=True, exist_ok=True)
    contribution_data.write_atomic(OUT_DARK, dark, contribution_data.validate_svg)
    contribution_data.write_atomic(OUT_LIGHT, light, contribution_data.validate_svg)
    print(data.summary())
    print("wrote %s" % OUT_DARK)
    print("wrote %s" % OUT_LIGHT)
    return data


if __name__ == "__main__":
    main()
