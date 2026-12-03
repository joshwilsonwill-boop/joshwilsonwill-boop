#!/usr/bin/env python3
"""Regenerate the Contribution Snake SVGs (dark and light) from real GitHub
contribution data.

No token, no secrets, no third party service, no GitHub Actions. All
data comes from the shared contribution_data module, which fetches the
public contribution calendar page for joshwilsonwill-boop and falls
back to the verified snapshot if the fetch fails. The snake winds
through every day in serpentine order, and its body is a SMIL-animated
lime path with a head that follows the same path, so the whole thing
runs on a 30 second loop with no JavaScript and no workflow.

The output is written atomically: each SVG is validated as well-formed
XML before it replaces the shipped file, so a failed generation never
corrupts an existing asset. Both variants are rendered from the same
data in the same run, so they can never disagree.

Set the environment variable SIGNAL_ATLAS_FORCE_SNAPSHOT=1 to test the
fallback path without touching the network.

Usage: python3 scripts/generate_contribution_snake.py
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
OUT_DARK = ROOT / "assets" / "contribution-snake.svg"
OUT_LIGHT = ROOT / "assets" / "contribution-snake-light.svg"

# Layout, viewBox 0 0 1280 320.
WIDTH, HEIGHT = 1280, 320
X0, DX = 12, 24
Y0, DY = 104, 24
MONO = "ui-monospace, Menlo, Consolas, monospace"

# Both variants share the same grid, the same serpentine path, and the
# same 30 second SMIL loop. Only the palette changes. The snake body
# stays lime in both themes: it is a thick graphic element and reads
# on the pale ground. Text and the DYNAMIC tag use the darkened lime
# on light, which passes 4.5:1. Dot colours follow the city light
# variant: level 0 is a light grey, level 4 is lime.
THEMES = {
    "dark": {
        "BG": "#0A0D0C", "TEXT": "#E9EBE6", "MUTED": "#858D87",
        "LINE": "#23282D", "LIME": "#B5E61D", "TAG": "#B5E61D",
        "HEAD": "#D8F7A0", "GLOW": "#B5E61D",
        "LEVEL_COLORS": ["#23282D", "#3F5A24", "#5C7F33", "#7FA83F", "#B5E61D"],
    },
    "light": {
        "BG": "#F2F4EF", "TEXT": "#101613", "MUTED": "#5C665F",
        "LINE": "#C9CFC6", "LIME": "#B5E61D", "TAG": "#6E9B00",
        "HEAD": "#6E9B00", "GLOW": "#6E9B00",
        "LEVEL_COLORS": ["#DDE2D8", "#9AA88A", "#7A9A5A", "#8AA81F", "#B5E61D"],
    },
}

DOT_R = 7
SNAKE_WIDTH = 15
DUR = "30s"


def build_grid(days):
    """Group sorted days into week columns, Sunday first.

    Returns (columns, start). Each column is a list of 7 entries, one
    per row (Sunday first), either a level 0 to 4 or None for a lattice
    cell with no day (a partial week at either end). The first column
    is padded so it starts on a Sunday.
    """
    start = days[0][0]
    # Sunday is weekday 6 in Python; pad so column 0 starts on Sunday.
    pad = (start.weekday() + 1) % 7
    cells = [None] * pad + [level for _, level in days]
    columns = []
    for i in range(0, len(cells), 7):
        col = cells[i:i + 7]
        while len(col) < 7:
            col.append(None)
        columns.append(col)
    first_sunday = start - timedelta(days=pad)
    return columns, first_sunday


def serpentine_points(columns):
    """Cell centres in serpentine order, one entry per real day.

    Down column 0, up column 1, down column 2, and so on. The path only
    ever moves between adjacent cells: if a column is partial and its
    first real row is not next to the previous column's exit row, the
    empty lattice cells between them are added as waypoints (no dot is
    drawn there) so the snake never jumps diagonally.
    """
    points = []
    prev = None  # (col, row) of the last point added
    for c, col in enumerate(columns):
        rows = [r for r, level in enumerate(col) if level is not None]
        if not rows:
            continue
        # Traverse from the end nearest the previous exit row.
        if prev is not None and abs(rows[-1] - prev[1]) < abs(rows[0] - prev[1]):
            order = sorted(rows, reverse=True)
        else:
            order = sorted(rows)
        for r in order:
            if prev is not None:
                # Fill any gap between the previous point and this cell
                # with lattice waypoints, so every step is adjacent.
                pc, pr = prev
                if c != pc:
                    step = 1 if r > pr else -1
                    for rr in range(pr + step, r, step):
                        points.append((c, rr, False))
                elif abs(r - pr) > 1:
                    step = 1 if r > pr else -1
                    for rr in range(pr + step, r, step):
                        points.append((c, rr, False))
            points.append((c, r, True))
            prev = (c, r)
    return points


def cell_xy(col, row):
    return X0 + col * DX, Y0 + row * DY


def build_dots(columns, theme):
    out = []
    for c, col in enumerate(columns):
        for r, level in enumerate(col):
            if level is None:
                continue
            x, y = cell_xy(c, r)
            out.append(
                f'<circle cx="{x}" cy="{y}" r="{DOT_R}" fill="{theme["LEVEL_COLORS"][level]}"/>'
            )
    return "\n".join(out)


def build_snake_path(points, theme):
    coords = ["%d,%d" % cell_xy(c, r) for c, r, _ in points]
    d = "M " + " L ".join(coords)
    return (
        f'<path id="snake-path" d="{d}" fill="none" stroke="{theme["LIME"]}" '
        f'stroke-width="{SNAKE_WIDTH}" stroke-linecap="round" '
        f'stroke-linejoin="round" pathLength="100" stroke-dasharray="100" '
        f'stroke-dashoffset="100">'
        f'<animate attributeName="stroke-dashoffset" from="100" to="0" '
        f'dur="{DUR}" repeatCount="indefinite"/></path>'
    )


def build_head(theme):
    return (
        f'<g><animateMotion dur="{DUR}" repeatCount="indefinite">'
        f'<mpath xlink:href="#snake-path"/></animateMotion>'
        f'<circle r="12" fill="{theme["GLOW"]}" opacity="0.3">'
        f'<animate attributeName="opacity" values="0.2;0.45;0.2" dur="2s" '
        f'repeatCount="indefinite"/></circle>'
        f'<circle r="7" fill="{theme["HEAD"]}"/></g>'
    )


def render(data, theme_name):
    theme = THEMES[theme_name]
    columns, first_sunday = build_grid(data.days)
    points = serpentine_points(columns)
    real = sum(1 for _, _, is_real in points if is_real)
    assert real == len(data.days), "snake must pass through every day exactly once"

    legend = (
        "SNAKE WINDS THROUGH EVERY DAY OF THE WINDOW \u00b7 "
        "DOT COLOR IS THAT DAY'S INTENSITY \u00b7 "
        "%d CONTRIBUTIONS ACROSS THE FULL CONTRIBUTION WINDOW \u00b7 %d ACTIVE DAYS"
        % (data.total, data.active)
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'role="img" aria-label="Contribution snake, an animated path winding '
        f'through every day of Joshua Wilson\'s full contribution window">\n'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{theme["BG"]}"/>\n'
        f'<text x="12" y="34" font-family="{MONO}" font-size="15" '
        f'letter-spacing="2" fill="{theme["TEXT"]}">06 / CONTRIBUTION SNAKE</text>\n'
        f'<rect x="282" y="18" width="82" height="22" fill="none" '
        f'stroke="{theme["TAG"]}" stroke-width="1"/>\n'
        f'<text x="293" y="33" font-family="{MONO}" font-size="11" '
        f'letter-spacing="2" fill="{theme["TAG"]}">DYNAMIC</text>\n'
        f'<text x="1268" y="34" text-anchor="end" font-family="{MONO}" '
        f'font-size="11" letter-spacing="2" fill="{theme["MUTED"]}">'
        f'{len(columns)} WEEKS \u00b7 {contribution_data.fmt_date(first_sunday).upper()} TO {contribution_data.fmt_date(data.end).upper()}</text>\n'
        f'<line x1="12" y1="56" x2="1268" y2="56" stroke="{theme["LINE"]}" stroke-width="1"/>\n'
        f'{build_dots(columns, theme)}\n'
        f'{build_snake_path(points, theme)}\n'
        f'{build_head(theme)}\n'
        f'<line x1="12" y1="272" x2="1268" y2="272" stroke="{theme["LINE"]}" stroke-width="1"/>\n'
        f'<text x="12" y="294" font-family="{MONO}" font-size="11" '
        f'letter-spacing="1" fill="{theme["MUTED"]}">{legend}</text>\n'
        f'</svg>\n'
    )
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
