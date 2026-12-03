#!/usr/bin/env python3
"""Build the three Selected Work project visuals, dark and light pairs.

Each card is 1280x300 with one identity per project, drawn from
verified facts only:
- x-content-os: an editorial workflow diagram, draft to gate to review.
- joshua-wilson-portfolio: the verified stack as a layered browser
  composition, live at joshbuilds.me.
- tiny-chess: compact 8x8 chessboard geometry, a chess engine in
  4,096 bytes of Python.

Each card carries the project name, one verified line of description,
and its tech in small mono type. Repository links stay in the README;
SVG text is not a link.

Light variants use the light ground, dark ink, and darkened lime
(#4E7A00) for lime text, which passes 4.5:1 on the light ground.

Usage: python3 scripts/build_project_cards.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

MONO = "ui-monospace, Menlo, Consolas, monospace"
SERIF = "Georgia, 'Times New Roman', serif"

PALETTES = {
    "dark": {
        "BG": "#0A0D0C", "TEXT": "#E9EBE6", "MUTED": "#858D87",
        "LINE": "#23282D", "WOBBLE": "#3A4140",
        "LIME": "#B5E61D", "PALE": "#D8F7A0", "LIME_TEXT": "#B5E61D",
        "BOARD_A": "#1E2422", "BOARD_B": "#0A0D0C", "BOARD_LINE": "#3A4140",
    },
    "light": {
        "BG": "#F2F4EF", "TEXT": "#101613", "MUTED": "#5C665F",
        "LINE": "#C9CFC6", "WOBBLE": "#8A938A",
        "LIME": "#6E9B00", "PALE": "#4E7A00", "LIME_TEXT": "#4E7A00",
        "BOARD_A": "#DDE2D8", "BOARD_B": "#F2F4EF", "BOARD_LINE": "#9AA392",
    },
}

CARDS = {
    "x-content-os": {
        "file": "project-x-content-os",
        "index": "04.1",
        "tag": "EDITORIAL INTELLIGENCE",
        "name": "x-content-os",
        "desc": "A CONTENT OPERATING SYSTEM FOR X",
        "tech": "PYTHON",
    },
    "portfolio": {
        "file": "project-portfolio",
        "index": "04.2",
        "tag": "PERSONAL SITE",
        "name": "joshua-wilson-portfolio",
        "desc": "PERSONAL SITE, LIVE AT JOSHBUILDS.ME",
        "tech": "NEXT.JS 16 · REACT 19 · TYPESCRIPT · TAILWIND 4",
    },
    "tiny-chess": {
        "file": "project-tiny-chess",
        "index": "04.3",
        "tag": "MINIMAL ENGINEERING",
        "name": "tiny-chess",
        "desc": "A CHESS ENGINE IN 4,096 BYTES",
        "tech": "PYTHON · 4,096 BYTES",
    },
}


def frame(pal, card):
    """Shared left text block and outer frame."""
    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="300" viewBox="0 0 1280 300" role="img" aria-label="Selected work: {card["name"]}">'
    )
    parts.append(
        f'<rect width="1280" height="300" fill="{pal["BG"]}"/>'
        f'<rect x="0.5" y="0.5" width="1279" height="299" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>'
    )
    parts.append(
        f'<text x="64" y="56" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{pal["LIME_TEXT"]}">{card["index"]}</text>'
        f'<text x="120" y="56" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{pal["MUTED"]}">/ {card["tag"]}</text>'
    )
    parts.append(
        f'<text x="64" y="98" font-family="{SERIF}" font-size="28" font-weight="bold" fill="{pal["TEXT"]}">{card["name"]}</text>'
    )
    parts.append(
        f'<line x1="64" y1="118" x2="240" y2="118" stroke="{pal["LIME"]}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="64" y="150" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{pal["TEXT"]}">{card["desc"]}</text>'
    )
    parts.append(
        f'<text x="64" y="196" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["MUTED"]}">{card["tech"]}</text>'
    )
    return parts


def build_x_content_os(pal):
    card = CARDS["x-content-os"]
    parts = frame(pal, card)
    parts.append(
        f'<text x="640" y="80" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{pal["MUTED"]}">EDITORIAL PIPELINE</text>'
    )
    nodes = [
        (640, "DRAFT", "DRAFT GENERATION"),
        (830, "GATE", "QUALITY GATES"),
        (1020, "REVIEW", "TELEGRAM REVIEW"),
    ]
    for x, label, note in nodes:
        parts.append(
            f'<rect x="{x}" y="100" width="150" height="80" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>'
            f'<rect x="{x}" y="100" width="10" height="10" fill="{pal["LIME"]}"/>'
            f'<text x="{x + 75}" y="140" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{pal["TEXT"]}">{label}</text>'
            f'<text x="{x + 75}" y="164" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{pal["MUTED"]}">{note}</text>'
        )
    for x1, x2 in ((790, 830), (980, 1020)):
        parts.append(
            f'<line x1="{x1}" y1="140" x2="{x2}" y2="140" stroke="{pal["MUTED"]}" stroke-width="1.5"/>'
            f'<path d="M {x2} 140 L {x2 - 8} 135 L {x2 - 8} 145 Z" fill="{pal["MUTED"]}"/>'
        )
    parts.append(
        f'<text x="905" y="212" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["MUTED"]}">REPETITION DETECTION RUNS AT THE GATE</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_portfolio(pal):
    card = CARDS["portfolio"]
    parts = frame(pal, card)
    # Browser frame around the stack.
    parts.append(
        f'<rect x="620" y="64" width="596" height="196" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>'
        f'<line x1="620" y1="96" x2="1216" y2="96" stroke="{pal["LINE"]}" stroke-width="1"/>'
    )
    for i, cx in enumerate((650, 668, 686)):
        parts.append(f'<circle cx="{cx}" cy="80" r="4" fill="none" stroke="{pal["MUTED"]}" stroke-width="1"/>')
    parts.append(
        f'<text x="1200" y="84" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["MUTED"]}">joshbuilds.me</text>'
    )
    layers = [
        "NEXT.JS 16 · REACT 19",
        "TYPESCRIPT · TAILWIND 4",
        "THREE.JS · FRAMER MOTION · GSAP",
    ]
    for i, label in enumerate(layers):
        y = 116 + i * 50
        parts.append(
            f'<rect x="650" y="{y}" width="536" height="36" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>'
            f'<rect x="650" y="{y}" width="10" height="36" fill="{pal["LIME"]}"/>'
            f'<text x="918" y="{y + 23}" text-anchor="middle" font-family="{MONO}" font-size="13" letter-spacing="1" fill="{pal["TEXT"]}">{label}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def build_tiny_chess(pal):
    card = CARDS["tiny-chess"]
    parts = frame(pal, card)
    # 8x8 board, 24px squares, right side.
    bx, by, sq = 980, 48, 24
    parts.append(
        f'<rect x="{bx - 1}" y="{by - 1}" width="194" height="194" fill="none" stroke="{pal["BOARD_LINE"]}" stroke-width="1"/>'
    )
    for r in range(8):
        for c in range(8):
            color = pal["BOARD_A"] if (r + c) % 2 == 0 else pal["BOARD_B"]
            parts.append(
                f'<rect x="{bx + c * sq}" y="{by + r * sq}" width="{sq}" height="{sq}" fill="{color}"/>'
            )
    # A few geometric piece marks: king, queen, pawn.
    parts.append(f'<circle cx="{bx + 4 * sq + 12}" cy="{by + 3 * sq + 12}" r="8" fill="{pal["LIME"]}"/>')
    parts.append(f'<rect x="{bx + 1 * sq + 5}" y="{by + 5 * sq + 5}" width="14" height="14" fill="{pal["PALE"]}"/>')
    parts.append(
        f'<circle cx="{bx + 6 * sq + 12}" cy="{by + 6 * sq + 12}" r="6" fill="none" stroke="{pal["LIME"]}" stroke-width="2"/>'
    )
    parts.append(
        f'<text x="1077" y="272" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["MUTED"]}">8 X 8 · 64 SQUARES · ONE FILE</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


BUILDERS = {
    "x-content-os": build_x_content_os,
    "portfolio": build_portfolio,
    "tiny-chess": build_tiny_chess,
}


def main():
    for key, card in CARDS.items():
        for name in ("dark", "light"):
            pal = PALETTES[name]
            svg = BUILDERS[key](pal)
            out = ROOT / "assets" / ("%s%s.svg" % (card["file"], "" if name == "dark" else "-light"))
            contribution_data.write_atomic(out, svg, contribution_data.validate_svg)
            print("wrote %s" % out)


if __name__ == "__main__":
    main()
