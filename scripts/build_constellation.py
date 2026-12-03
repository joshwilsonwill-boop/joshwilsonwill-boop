#!/usr/bin/env python3
"""Build the Technology Constellation, dark and light variants.

One layout definition, two palettes, so the two variants can never
drift apart. Five clusters around the Prometheus Studio centre node,
with edges only where a real relationship exists: each cluster feeds
the studio, except the AI cluster, which feeds the application
cluster, which feeds the studio.

REV 03 changes: tokens raised to 15px, cluster labels to 14px, canvas
tightened to 1280x480 so the panel is no longer mostly empty black,
and a compact legend at the bottom. Token colours: lime marks core
daily tools, pale green marks supporting tools. On light, the same
two greens are darkened to #3A5E00 and #4E7A00 so 15px text still
passes 4.5:1 on the light ground.

Usage: python3 scripts/build_constellation.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DARK = ROOT / "assets" / "technology-constellation.svg"
OUT_LIGHT = ROOT / "assets" / "technology-constellation-light.svg"

MONO = "ui-monospace, Menlo, Consolas, monospace"

PALETTES = {
    "dark": {
        "BG": "#0A0D0C", "TEXT": "#E9EBE6", "MUTED": "#858D87",
        "LINE": "#23282D", "GRID": "#FFFFFF", "ORBIT": "#3A4140",
        "CORE": "#B5E61D", "SUPPORT": "#D8F7A0", "RING": "#B5E61D",
    },
    "light": {
        "BG": "#F2F4EF", "TEXT": "#101613", "MUTED": "#5C665F",
        "LINE": "#C9CFC6", "GRID": "#101613", "ORBIT": "#8A938A",
        "CORE": "#3A5E00", "SUPPORT": "#4E7A00", "RING": "#4E7A00",
    },
}

# (cluster label, anchor x, anchor y, alignment, [(token, is_core)])
CLUSTERS = [
    ("LANGUAGES", 190, 150, "start", [("TypeScript", True), ("JavaScript", False), ("Python", True)]),
    ("APPLICATION", 1090, 150, "end", [("React", True), ("Next.js", True)]),
    ("BACKEND AND DATA", 190, 330, "start", [("Supabase", False), ("PostgreSQL", False), ("Git", False), ("GitHub", False)]),
    ("AI AND LLMS", 1090, 330, "end", [("OpenAI", False), ("Gemini", False), ("Groq", False)]),
    ("CREATIVE ENGINEERING", 640, 92, "middle", [("Remotion", False), ("FFmpeg", False)]),
]

# (x1, y1, x2, y2): a line from a cluster to what it feeds.
EDGES = [
    (330, 200, 566, 240),    # Languages feed the studio
    (950, 188, 714, 240),    # Application feeds the studio
    (330, 380, 566, 262),    # Backend and data feed the studio
    (1010, 306, 1010, 214),  # AI feeds the application
    (640, 154, 640, 176),    # Creative engineering feeds the studio
]

CX, CY = 640, 250


def grid_lines(pal):
    out = []
    x = 0
    while x <= 1280:
        op = "0.04" if x % 100 == 0 else "0.02"
        out.append(
            f'<line x1="{x}" y1="0" x2="{x}" y2="480" stroke="{pal["GRID"]}" stroke-width="1" opacity="{op}"/>'
        )
        x += 20
    y = 0
    while y <= 480:
        op = "0.04" if y % 100 == 0 else "0.02"
        out.append(
            f'<line x1="0" y1="{y}" x2="1280" y2="{y}" stroke="{pal["GRID"]}" stroke-width="1" opacity="{op}"/>'
        )
        y += 20
    return "\n".join(out)


def build(pal, theme):
    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="480" viewBox="0 0 1280 480" role="img" aria-label="Technology constellation for Joshua Wilson, five clusters around Prometheus Studio">'
    )
    parts.append("<defs>")
    parts.append(
        '<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>'
    )
    parts.append(
        f'<marker id="feed" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{pal["MUTED"]}"/></marker>'
    )
    parts.append("</defs>")
    parts.append(f'<rect width="1280" height="480" fill="{pal["BG"]}"/>')
    parts.append(grid_lines(pal))
    parts.append(
        f'<text x="64" y="44" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{pal["MUTED"]}">05 / TECHNOLOGY CONSTELLATION</text>'
    )
    parts.append(
        f'<text x="1216" y="44" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{pal["MUTED"]}">14 TOKENS / 5 CLUSTERS</text>'
    )
    # Faint orbit rings around the centre, rotating slowly.
    parts.append(f'<g fill="none" stroke="{pal["ORBIT"]}" stroke-width="1">')
    parts.append(
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="60s" repeatCount="indefinite"/>'
    )
    parts.append(f'<ellipse cx="{CX}" cy="{CY}" rx="420" ry="180"/>')
    parts.append(f'<ellipse cx="{CX}" cy="{CY}" rx="300" ry="130"/>')
    parts.append("</g></g>")
    # Decorative orbit dots.
    for dx, dy in [(300, 210), (980, 200), (420, 430), (880, 440), (640, 70), (170, 250), (1110, 250)]:
        parts.append(f'<circle cx="{dx}" cy="{dy}" r="2" fill="{pal["MUTED"]}" opacity="0.7"/>')
    # Feed edges, with arrowheads.
    for x1, y1, x2, y2 in EDGES:
        parts.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{pal["MUTED"]}" stroke-width="1" marker-end="url(#feed)"/>'
        )
    # Centre node.
    parts.append(
        f'<circle cx="{CX}" cy="{CY}" r="70" fill="{pal["BG"]}" stroke="{pal["RING"]}" stroke-width="1.5"/>'
    )
    parts.append(f'<circle cx="{CX}" cy="{CY}" r="58" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>')
    parts.append(
        f'<circle cx="{CX}" cy="{CY}" r="70" fill="none" stroke="{pal["RING"]}" stroke-width="1" opacity="0.35"><animate attributeName="r" values="70;84;70" dur="4s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.35;0.05;0.35" dur="4s" repeatCount="indefinite"/></circle>'
    )
    parts.append(
        f'<text x="{CX}" y="246" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{pal["TEXT"]}">PROMETHEUS</text>'
    )
    parts.append(
        f'<text x="{CX}" y="266" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{pal["TEXT"]}">STUDIO</text>'
    )
    # Clusters.
    for label, ax, ay, align, tokens in CLUSTERS:
        if align == "start":
            sq_x = ax - 20
            parts.append(f'<rect x="{sq_x}" y="{ay - 12}" width="12" height="12" fill="{pal["CORE"]}"/>')
            parts.append(
                f'<text x="{ax}" y="{ay}" text-anchor="start" font-family="{MONO}" font-size="14" letter-spacing="2.5" fill="{pal["TEXT"]}">{label}</text>'
            )
        elif align == "end":
            sq_x = ax - 6
            parts.append(f'<rect x="{sq_x}" y="{ay - 12}" width="12" height="12" fill="{pal["CORE"]}"/>')
            parts.append(
                f'<text x="{ax - 16}" y="{ay}" text-anchor="end" font-family="{MONO}" font-size="14" letter-spacing="2.5" fill="{pal["TEXT"]}">{label}</text>'
            )
        else:
            parts.append(f'<rect x="{ax - 139}" y="{ay - 12}" width="12" height="12" fill="{pal["CORE"]}"/>')
            parts.append(
                f'<text x="{ax}" y="{ay}" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2.5" fill="{pal["TEXT"]}">{label}</text>'
            )
        for i, (token, is_core) in enumerate(tokens):
            ty = ay + 26 + i * 24
            color = pal["CORE"] if is_core else pal["SUPPORT"]
            parts.append(
                f'<text x="{ax}" y="{ty}" text-anchor="{align}" font-family="{MONO}" font-size="15" fill="{color}">{token}</text>'
            )
    # Legend.
    if theme == "dark":
        parts.append(f'<rect x="64" y="440" width="12" height="12" fill="{pal["CORE"]}"/>')
        parts.append(
            f'<text x="84" y="451" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">LIME = CORE DAILY TOOLS</text>'
        )
        parts.append(f'<rect x="330" y="440" width="12" height="12" fill="{pal["SUPPORT"]}"/>')
        parts.append(
            f'<text x="350" y="451" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">PALE GREEN = SUPPORTING TOOLS</text>'
        )
    else:
        parts.append(f'<rect x="64" y="440" width="12" height="12" fill="{pal["CORE"]}"/>')
        parts.append(
            f'<text x="84" y="451" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">DARK LIME = CORE DAILY TOOLS</text>'
        )
        parts.append(f'<rect x="380" y="440" width="12" height="12" fill="none" stroke="{pal["SUPPORT"]}" stroke-width="2"/>')
        parts.append(
            f'<text x="400" y="451" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">GREEN = SUPPORTING TOOLS</text>'
        )
    parts.append(
        f'<text x="1216" y="451" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">LINE = FEEDS INTO</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    for name, out in (("dark", OUT_DARK), ("light", OUT_LIGHT)):
        svg = build(PALETTES[name], name)
        contribution_data.write_atomic(out, svg, contribution_data.validate_svg)
        print("wrote %s" % out)


if __name__ == "__main__":
    main()
