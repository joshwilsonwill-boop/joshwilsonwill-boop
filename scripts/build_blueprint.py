#!/usr/bin/env python3
"""Build the Prometheus pipeline blueprint, dark and light variants.

One layout definition, two palettes, so the two variants can never
drift apart. The geometry matches the REV 02 blueprint: six stages on
one dashed pipeline, hand-wobble linework, title block bottom right.

REV 03 changes: step descriptions raised to 13.5px and the small mono
tech lines to 13px, with secondary text never dimmer than the theme
muted colour, so the descriptions are legible without zooming. The
light variant uses the light ground, dark ink, and a darkened lime
(#4E7A00) for lime text, which passes 4.5:1 on the light ground.

Usage: python3 scripts/build_blueprint.py
Run from the signal-atlas directory, or from anywhere; paths are
resolved relative to this file.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import contribution_data

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT_DARK = ROOT / "assets" / "blueprint-prometheus.svg"
OUT_LIGHT = ROOT / "assets" / "blueprint-prometheus-light.svg"

MONO = "ui-monospace, Menlo, Consolas, monospace"
SANS = "system-ui, -apple-system, 'Segoe UI', sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"

PALETTES = {
    "dark": {
        "BG": "#0A0D0C", "TEXT": "#E9EBE6", "MUTED": "#858D87",
        "LINE": "#23282D", "GRID": "#FFFFFF", "WOBBLE": "#3A4140",
        "LIME": "#B5E61D", "PALE": "#D8F7A0", "ARROW": "#858D87",
    },
    "light": {
        "BG": "#F2F4EF", "TEXT": "#101613", "MUTED": "#5C665F",
        "LINE": "#C9CFC6", "GRID": "#101613", "WOBBLE": "#8A938A",
        "LIME": "#4E7A00", "PALE": "#4E7A00", "ARROW": "#5C665F",
    },
}

# (number, name, x, description lines, tech line or None)
STAGES = [
    ("01", "INGEST", 140, ["raw footage", "and ideas"], "S3 upload"),
    ("02", "UNDERSTAND", 330, ["transcription", "and LLM"], "Gemini / OpenAI / Groq"),
    ("03", "EDIT", 520, ["AI-assisted", "edit decisions"], None),
    ("04", "MOTION", 710, ["kinetic typography", "and overlays"], "Remotion"),
    ("05", "RENDER", 900, ["FFmpeg", "render pipeline"], None),
    ("06", "OUTPUT", 1090, ["publish-ready", "video"], None),
]


def grid_lines(pal):
    out = []
    x = 0
    while x <= 1280:
        op = "0.06" if x % 100 == 0 else "0.03"
        out.append(
            f'<line x1="{x}" y1="0" x2="{x}" y2="520" stroke="{pal["GRID"]}" stroke-width="1" opacity="{op}"/>'
        )
        x += 20
    y = 0
    while y <= 520:
        op = "0.06" if y % 100 == 0 else "0.03"
        out.append(
            f'<line x1="0" y1="{y}" x2="1280" y2="{y}" stroke="{pal["GRID"]}" stroke-width="1" opacity="{op}"/>'
        )
        y += 20
    for i in range(13):
        gx = round(i * 1280 / 12, 1)
        out.append(
            f'<line x1="{gx}" y1="0" x2="{gx}" y2="520" stroke="{pal["GRID"]}" stroke-width="1" opacity="0.04"/>'
        )
    return "\n".join(out)


def build(pal):
    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="520" viewBox="0 0 1280 520" role="img" aria-label="Prometheus Studio pipeline schematic, six stages in active development">'
    )
    parts.append("<defs>")
    parts.append(
        '<filter id="wobble" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.022" numOctaves="2" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="2.4"/></filter>'
    )
    parts.append(
        f'<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{pal["ARROW"]}"/></marker>'
    )
    parts.append("</defs>")
    parts.append(f'<rect width="1280" height="520" fill="{pal["BG"]}"/>')
    parts.append(grid_lines(pal))
    parts.append(
        f'<text x="64" y="48" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{pal["MUTED"]}">03 / CURRENTLY BUILDING</text>'
    )
    parts.append(
        f'<text x="1216" y="48" text-anchor="end" font-family="{MONO}" font-size="13" letter-spacing="3" fill="{pal["MUTED"]}">SHEET 01 / REV 04</text>'
    )
    parts.append(
        f'<text x="64" y="92" font-family="{SERIF}" font-size="30" font-weight="bold" fill="{pal["TEXT"]}">Prometheus Studio pipeline</text>'
    )
    parts.append(
        f'<text x="64" y="118" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["MUTED"]}">AI-ASSISTED VIDEO CREATION, FROM RAW FOOTAGE TO PUBLISH-READY OUTPUT</text>'
    )
    # Pipeline linework, wobble filter on lines only, never on text.
    parts.append(f'<g filter="url(#wobble)" fill="none" stroke="{pal["WOBBLE"]}" stroke-width="1.5">')
    parts.append(
        f'<line x1="80" y1="252" x2="1196" y2="252" stroke="{pal["MUTED"]}" stroke-width="1.5" stroke-dasharray="8 6" marker-end="url(#arrow)"/>'
    )
    for _, _, cx, _, _ in STAGES:
        parts.append(
            f'<circle cx="{cx}" cy="252" r="34" fill="{pal["BG"]}" stroke="{pal["MUTED"]}"/>'
        )
        parts.append(f'<circle cx="{cx}" cy="252" r="27" stroke="{pal["LINE"]}"/>')
    parts.append("</g>")
    for num, name, cx, desc, tech in STAGES:
        parts.append(
            f'<text x="{cx}" y="261" text-anchor="middle" font-family="{MONO}" font-size="19" fill="{pal["TEXT"]}">{num}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="196" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{pal["TEXT"]}">{name}</text>'
        )
        parts.append(
            f'<line x1="{cx}" y1="206" x2="{cx}" y2="216" stroke="{pal["LIME"]}" stroke-width="2"/>'
        )
        parts.append(
            f'<text x="{cx}" y="314" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{pal["MUTED"]}">{desc[0]}</text>'
        )
        parts.append(
            f'<text x="{cx}" y="336" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{pal["MUTED"]}">{desc[1]}</text>'
        )
        if tech:
            parts.append(
                f'<text x="{cx}" y="360" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{pal["PALE"]}">{tech}</text>'
            )
    parts.append(f'<g fill="none" stroke="{pal["MUTED"]}" stroke-width="1">')
    parts.append('<line x1="80" y1="410" x2="1200" y2="410"/>')
    parts.append('<line x1="80" y1="402" x2="80" y2="418"/><line x1="1200" y1="402" x2="1200" y2="418"/>')
    parts.append("</g>")
    parts.append(
        f'<text x="640" y="404" text-anchor="middle" font-family="{MONO}" font-size="12" letter-spacing="2" fill="{pal["MUTED"]}">6 STAGES / ONE PIPELINE</text>'
    )
    parts.append(
        f'<text x="64" y="478" font-family="{MONO}" font-size="13" letter-spacing="2" fill="{pal["LIME"]}">STATUS: PIPELINE IN ACTIVE DEVELOPMENT</text>'
    )
    parts.append(
        f'<text x="64" y="500" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["MUTED"]}">EVERY NODE TAGGED BUILDING. NOTHING HERE IS CLAIMED AS SHIPPED.</text>'
    )
    parts.append(
        f'<rect x="880" y="448" width="336" height="56" fill="none" stroke="{pal["LINE"]}" stroke-width="1"/>'
    )
    parts.append(f'<line x1="880" y1="476" x2="1216" y2="476" stroke="{pal["LINE"]}" stroke-width="1"/>')
    parts.append(
        f'<text x="896" y="468" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{pal["TEXT"]}">PROMETHEUS STUDIO</text>'
    )
    parts.append(
        f'<text x="1200" y="468" text-anchor="end" font-family="{MONO}" font-size="12" fill="{pal["MUTED"]}">DEC 2026</text>'
    )
    parts.append(
        f'<text x="896" y="494" font-family="{MONO}" font-size="12" fill="{pal["MUTED"]}">prometheusstudio.tech</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    for name, out in (("dark", OUT_DARK), ("light", OUT_LIGHT)):
        svg = build(PALETTES[name])
        contribution_data.write_atomic(out, svg, contribution_data.validate_svg)
        print("wrote %s" % out)


if __name__ == "__main__":
    main()
