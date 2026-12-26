"""Generate a cohesive, out-of-the-box animated SVG GitHub profile suite.

Theme: Analog Studio / Teenage Engineering x Dieter Rams Industrial Hardware
Palette: Flat matte carbon charcoal, warm cream silkscreen ink, hairline
         engraving, and restrained International Orange accents.
         ZERO gradients, ZERO neon glow, ZERO AI-slop clichés.

All animations use pure CSS @keyframes inside SVG (natively supported in
GitHub README <img> tags) with prefers-reduced-motion support.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "profile"

# ---------------------------------------------------------------------------
# Palette — Matte Industrial Studio (zero gradients, zero glow)
# ---------------------------------------------------------------------------
BG = "#141413"          # Warm carbon charcoal canvas
PANEL = "#1E1E1C"       # Raised matte chassis / module
PANEL_ALT = "#181816"   # Recessed deck / screen well
KEYCAP = "#242320"      # Tactile hardware keycap
BORDER = "#33322E"      # Engraved hairline rule
BORDER_HI = "#4A4841"   # Bevel / highlight line
TICK = "#2B2A26"        # Subtle grid tick

INK = "#F2EDE4"         # Warm cream silkscreen primary ink
INK_SUB = "#9E9A90"     # Muted warm stone secondary text
INK_DIM = "#69665E"     # Micro-label engraved text

ORANGE = "#E85D2A"      # Signature International Orange (flat, matte)
SAGE = "#6B9E78"        # Calm muted sage status LED
BRASS = "#D4A94E"       # Restrained warm brass accent
SLATE = "#7A8793"       # Cool pewter indicator for secondary languages

MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"
SANS = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Arial, sans-serif"

# Real verified GitHub data snapshot for IlyassaPutra-png (updated by update_stats.py)
DEFAULT_WEEKLY = [
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    26, 0, 12, 0, 0, 13, 4, 11, 18, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 23, 2,
    6, 9, 28, 15, 4, 28, 11,
]
DEFAULT_STATS = {
    "contributions": 211,
    "public_repos": 17,
    "original_repos": 11,
    "followers": 3,
    "following": 1,
    "forks": 1,
    "updated": "2026-12-26",
}


def screw(cx: float, cy: float, r: float = 4.0) -> str:
    """Tiny flat milled corner screw detail."""
    return (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>'
        f'<line x1="{cx - r + 1.4:.1f}" y1="{cy - r + 1.4:.1f}" '
        f'x2="{cx + r - 1.4:.1f}" y2="{cy + r - 1.4:.1f}" stroke="{BORDER_HI}" stroke-width="1"/>'
    )


def tape_spool(cx: float, cy: float, r: float, cls: str) -> str:
    """Clean rotating reel-to-reel tape spool."""
    spokes = []
    for angle in (0, 120, 240):
        rad = math.radians(angle)
        x1 = cx + math.cos(rad) * 14
        y1 = cy + math.sin(rad) * 14
        x2 = cx + math.cos(rad) * (r - 14)
        y2 = cy + math.sin(rad) * (r - 14)
        spokes.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{INK_SUB}" stroke-width="6" stroke-linecap="butt"/>'
        )
    # Three cutout windows on the dark aluminum reel
    holes = []
    for angle in (60, 180, 300):
        rad = math.radians(angle)
        hx = cx + math.cos(rad) * (r * 0.56)
        hy = cy + math.sin(rad) * (r * 0.56)
        holes.append(
            f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{r * 0.16:.1f}" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>'
        )
    return (
        f'<g class="{cls}" style="transform-origin:{cx}px {cy}px">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{KEYCAP}" stroke="{BORDER_HI}" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r - 8}" fill="none" stroke="{BORDER}" stroke-width="1"/>'
        f'{"".join(spokes)}'
        f'{"".join(holes)}'
        f'<circle cx="{cx}" cy="{cy}" r="11" fill="{PANEL_ALT}" stroke="{INK_SUB}" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{ORANGE}"/>'
        f'</g>'
    )


def build_hero_console() -> str:
    """1200x360 animated matte hardware studio console / tape deck hero."""
    w, h = 1200, 360

    # Background ruler ticks along top and bottom edge
    ticks = []
    for x in range(40, w - 39, 20):
        is_major = x % 100 == 0
        th = 10 if is_major else 5
        color = BORDER_HI if is_major else TICK
        ticks.append(f'<line x1="{x}" y1="0" x2="{x}" y2="{th}" stroke="{color}" stroke-width="1"/>')
        ticks.append(f'<line x1="{x}" y1="{h - th}" x2="{x}" y2="{h}" stroke="{color}" stroke-width="1"/>')

    # Animated VU meter bars (calm hardware rhythm)
    eq_bars = []
    heights = [32, 54, 42, 66, 48, 72, 38, 60, 44, 52, 28, 46]
    for i, bh in enumerate(heights):
        bx = 636 + i * 16
        dur = 1.6 + (i % 5) * 0.35
        delay = -(i * 0.22)
        color = ORANGE if i in (3, 5, 7) else (BRASS if i in (1, 9) else INK_SUB)
        eq_bars.append(
            f'<rect class="eq" x="{bx}" y="{258 - bh}" width="10" height="{bh}" rx="1" fill="{color}" '
            f'style="transform-origin:{bx + 5}px 258px;animation-duration:{dur:.2f}s;animation-delay:{delay:.2f}s"/>'
        )

    # Subtle dot matrix inside tape deck window
    grid_lines = []
    for gx in range(636, 1140, 28):
        grid_lines.append(f'<line x1="{gx}" y1="68" x2="{gx}" y2="188" stroke="{TICK}" stroke-width="1"/>')
    for gy in range(68, 190, 24):
        grid_lines.append(f'<line x1="636" y1="{gy}" x2="1140" y2="{gy}" stroke="{TICK}" stroke-width="1"/>')

    # Right rotary knob ticks
    knobs = []
    for idx, (kx, label) in enumerate(((900, "BUILD"), (990, "DESIGN"), (1080, "LEARN"))):
        ang = [-40, 25, 65][idx]
        rad = math.radians(ang - 90)
        px = kx + math.cos(rad) * 14
        py = 232 + math.sin(rad) * 14
        knobs.append(
            f'<circle cx="{kx}" cy="232" r="21" fill="{KEYCAP}" stroke="{BORDER_HI}" stroke-width="1.5"/>'
            f'<circle cx="{kx}" cy="232" r="17" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>'
            f'<line x1="{kx}" y1="232" x2="{px:.1f}" y2="{py:.1f}" stroke="{ORANGE if idx == 0 else INK}" stroke-width="2" stroke-linecap="round"/>'
            f'<text x="{kx}" y="272" text-anchor="middle" fill="{INK_DIM}" font-family="{MONO}" font-size="9.5" letter-spacing="1.2">{label}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Ilyassa Putra — Software Developer Analog Studio Console">
  <style>
    .spin-a {{ animation: spin 10s linear infinite; }}
    .spin-b {{ animation: spin 14s linear infinite; }}
    .rec {{ animation: blink 2.2s steps(1) infinite; }}
    .eq {{ animation: bounce 1.8s ease-in-out infinite alternate; }}
    .sweep {{ animation: sweep 4.5s linear infinite; }}
    .tape-move {{ animation: dash 3.2s linear infinite; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes blink {{ 0%, 62% {{ opacity: 1; }} 63%, 100% {{ opacity: 0.25; }} }}
    @keyframes bounce {{
      0% {{ transform: scaleY(0.32); }}
      50% {{ transform: scaleY(0.95); }}
      100% {{ transform: scaleY(0.54); }}
    }}
    @keyframes sweep {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX(504px); }}
    }}
    @keyframes dash {{ from {{ stroke-dashoffset: 24; }} to {{ stroke-dashoffset: 0; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>

  <!-- Outer matte aluminum chassis -->
  <rect width="{w}" height="{h}" rx="12" fill="{BG}"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="none" stroke="{BORDER}" stroke-width="1"/>
  {"".join(ticks)}

  <!-- Inner chassis panel -->
  <rect x="24" y="24" width="{w - 48}" height="{h - 48}" rx="8" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
  {screw(40, 40)}{screw(w - 40, 40)}{screw(40, h - 40)}{screw(w - 40, h - 40)}

  <!-- Left column: Typography & Identity -->
  <rect x="64" y="64" width="10" height="10" rx="5" fill="{ORANGE}" class="rec"/>
  <text x="84" y="73" fill="{INK_SUB}" font-family="{MONO}" font-size="11" letter-spacing="2">STUDIO · REV 02</text>
  <line x1="234" y1="69" x2="310" y2="69" stroke="{BORDER_HI}" stroke-width="1"/>
  <text x="322" y="73" fill="{SAGE}" font-family="{MONO}" font-size="11" letter-spacing="1.5">ONLINE</text>

  <text x="62" y="152" fill="{INK}" font-family="{SANS}" font-size="68" font-weight="800" letter-spacing="-1.5">ILYASSA</text>
  <text x="62" y="216" fill="{INK}" font-family="{SANS}" font-size="68" font-weight="800" letter-spacing="-1.5">PUTRA</text>

  <rect x="64" y="236" width="84" height="3" fill="{ORANGE}"/>
  <rect x="156" y="237" width="380" height="1" fill="{BORDER}"/>

  <text x="64" y="266" fill="{INK_SUB}" font-family="{MONO}" font-size="14" letter-spacing="2.8">SOFTWARE DEVELOPER</text>
  <text x="64" y="294" fill="{INK_DIM}" font-family="{SANS}" font-size="15">Building ideas into meaningful, tactile digital experiences.</text>

  <!-- Vertical divider -->
  <line x1="594" y1="48" x2="594" y2="312" stroke="{BORDER}" stroke-width="1"/>

  <!-- Right column: Tape Deck Window -->
  <rect x="622" y="54" width="528" height="142" rx="6" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>
  {"".join(grid_lines)}

  <!-- Tape connecting both spools -->
  <line x1="744" y1="168" x2="1032" y2="168" stroke="{BORDER_HI}" stroke-width="2" stroke-dasharray="6 6" class="tape-move"/>
  {tape_spool(744, 122, 46, "spin-a")}
  {tape_spool(1032, 122, 46, "spin-b")}

  <!-- Center tape deck counter readout -->
  <rect x="836" y="96" width="104" height="44" rx="4" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>
  <text x="888" y="114" text-anchor="middle" fill="{INK_DIM}" font-family="{MONO}" font-size="8.5" letter-spacing="1.4">LOOP · ACTIVE</text>
  <text x="888" y="131" text-anchor="middle" fill="{ORANGE}" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="1.5">BUILD.01</text>

  <!-- Subtle playhead sweep inside tape window -->
  <clipPath id="deck-clip"><rect x="636" y="68" width="500" height="114"/></clipPath>
  <g clip-path="url(#deck-clip)">
    <line x1="636" y1="68" x2="636" y2="182" stroke="{ORANGE}" stroke-width="1" opacity="0.45" class="sweep"/>
  </g>

  <!-- VU Meter + Rotary Knobs Deck -->
  <rect x="622" y="210" width="234" height="72" rx="5" fill="{PANEL_ALT}" stroke="{BORDER}" stroke-width="1"/>
  <text x="636" y="224" fill="{INK_DIM}" font-family="{MONO}" font-size="8.5" letter-spacing="1.2">SIGNAL / OUTPUT</text>
  {"".join(eq_bars)}

  {"".join(knobs)}

  <!-- Bottom silkscreen bar inside panel -->
  <line x1="622" y1="296" x2="1150" y2="296" stroke="{BORDER}" stroke-width="1"/>
  <text x="622" y="313" fill="{INK_DIM}" font-family="{MONO}" font-size="10" letter-spacing="1.2">ID: ILYASSAPUTRA-PNG</text>
  <text x="1150" y="313" text-anchor="end" fill="{INK_DIM}" font-family="{MONO}" font-size="10" letter-spacing="1.2">NO. 2026 · MATTE EDITION</text>
</svg>
'''


def build_hello() -> str:
    """Animated mechanical typewriter greeting."""
    text = "Halo, aku Ilyassa!"
    chars = []
    start_x = 34
    step = 19.5
    for i, ch in enumerate(text):
        delay = i * 0.085
        x = start_x + i * step
        esc = ch.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        chars.append(
            f'<text class="ch" x="{x:.1f}" y="38" style="animation-delay:{delay:.3f}s">{esc}</text>'
        )
    end_x = start_x + len(text) * step + 4
    travel = len(text) * step
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="440" height="58" viewBox="0 0 440 58" role="img" aria-label="Halo, aku Ilyassa!">
  <style>
    .ch {{ animation: type 6.5s infinite backwards; }}
    .cur {{ animation: slide 6.5s steps({len(text)}) infinite, curblink 0.9s steps(1) infinite; }}
    @keyframes type {{ 0%, 100% {{ opacity: 0; }} 1.5%, 78% {{ opacity: 1; }} 82% {{ opacity: 0; }} }}
    @keyframes slide {{
      0% {{ transform: translateX(-{travel:.1f}px); }}
      26%, 80% {{ transform: translateX(0px); }}
      98%, 100% {{ transform: translateX(-{travel:.1f}px); }}
    }}
    @keyframes curblink {{ 0%, 55% {{ opacity: 1; }} 56%, 100% {{ opacity: 0.2; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <g font-family="{MONO}" font-size="30" font-weight="700" fill="{INK}">
    <text x="2" y="38" fill="{ORANGE}">&gt;</text>
    {"".join(chars)}
    <rect class="cur" x="{end_x:.1f}" y="13" width="10" height="28" rx="1" fill="{ORANGE}"/>
  </g>
</svg>
'''


def build_mascot_desk() -> str:
    """Out-of-the-box animated ceramic coffee mug + mini turntable desk widget."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="240" height="190" viewBox="0 0 240 190" role="img" aria-label="Animated studio desk with turntable and steaming coffee">
  <style>
    .disc {{ animation: spin 7s linear infinite; }}
    .steam-1 {{ animation: rise 3.2s ease-out infinite; }}
    .steam-2 {{ animation: rise 3.2s ease-out 1.05s infinite; }}
    .steam-3 {{ animation: rise 3.2s ease-out 2.1s infinite; }}
    .led {{ animation: pulse 2s steps(1) infinite; }}
    .arm {{ animation: arm 8s ease-in-out infinite alternate; }}
    @keyframes spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes rise {{
      0% {{ transform: translateY(4px); opacity: 0; }}
      25% {{ opacity: 0.65; }}
      100% {{ transform: translateY(-22px); opacity: 0; }}
    }}
    @keyframes pulse {{ 0%, 60% {{ opacity: 1; }} 61%, 100% {{ opacity: 0.2; }} }}
    @keyframes arm {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(4deg); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>

  <rect x="2" y="2" width="236" height="186" rx="10" fill="{PANEL}" stroke="{BORDER}" stroke-width="1"/>
  <text x="16" y="24" fill="{INK_DIM}" font-family="{MONO}" font-size="9" letter-spacing="1.4">DESK.WIDGET</text>
  <circle cx="218" cy="20" r="3.5" fill="{SAGE}" class="led"/>
  <line x1="16" y1="34" x2="224" y2="34" stroke="{BORDER}" stroke-width="1"/>

  <!-- Mini Turntable -->
  <rect x="20" y="54" width="118" height="92" rx="6" fill="{PANEL_ALT}" stroke="{BORDER_HI}" stroke-width="1"/>
  <g class="disc" style="transform-origin:70px 100px">
    <circle cx="70" cy="100" r="34" fill="{BG}" stroke="{BORDER_HI}" stroke-width="1"/>
    <circle cx="70" cy="100" r="27" fill="none" stroke="{TICK}" stroke-width="1"/>
    <circle cx="70" cy="100" r="20" fill="none" stroke="{BORDER}" stroke-width="1"/>
    <path d="M70 72 A28 28 0 0 1 94 86" fill="none" stroke="{INK_DIM}" stroke-width="1.5"/>
    <circle cx="70" cy="100" r="11" fill="{ORANGE}"/>
    <circle cx="70" cy="100" r="3" fill="{BG}"/>
  </g>
  <!-- Tonearm -->
  <g class="arm" style="transform-origin:122px 68px">
    <circle cx="122" cy="68" r="5" fill="{KEYCAP}" stroke="{INK_SUB}" stroke-width="1"/>
    <line x1="122" y1="68" x2="96" y2="108" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>
    <rect x="91" y="106" width="8" height="5" rx="1" transform="rotate(34 95 108)" fill="{BRASS}"/>
  </g>
  <circle cx="122" cy="134" r="2.5" fill="{ORANGE}" class="led"/>

  <!-- Ceramic Coffee Mug -->
  <path class="steam-1" d="M170 78 Q166 70 172 62" fill="none" stroke="{INK_SUB}" stroke-width="1.8" stroke-linecap="round"/>
  <path class="steam-2" d="M182 76 Q186 68 180 60" fill="none" stroke="{INK_SUB}" stroke-width="1.8" stroke-linecap="round"/>
  <path class="steam-3" d="M194 78 Q190 70 196 62" fill="none" stroke="{INK_SUB}" stroke-width="1.8" stroke-linecap="round"/>

  <!-- Mug handle -->
  <path d="M204 98 H213 A9 9 0 0 1 213 122 H204" fill="none" stroke="{INK}" stroke-width="3.5"/>
  <!-- Mug body -->
  <rect x="160" y="90" width="44" height="48" rx="4" fill="{INK}" stroke="{BORDER_HI}" stroke-width="1"/>
  <rect x="160" y="114" width="44" height="9" fill="{ORANGE}"/>
  <!-- Coffee surface rim -->
  <rect x="160" y="88" width="44" height="5" rx="2" fill="{INK_SUB}"/>

  <!-- Desk surface rule -->
  <line x1="16" y1="156" x2="224" y2="156" stroke="{BORDER_HI}" stroke-width="1.5"/>
  <text x="16" y="175" fill="{INK_DIM}" font-family="{MONO}" font-size="9" letter-spacing="1.2">RPM: 33⅓</text>
  <text x="224" y="175" text-anchor="end" fill="{INK_SUB}" font-family="{MONO}" font-size="9" letter-spacing="1.2">MODE: FOCUS</text>
</svg>
'''


def build_tech_rack() -> str:
    """1200x188 unified hardware keycap / patch-bay rack."""
    items: List[Tuple[str, str, str]] = [
        ("TypeScript", "LANG", SLATE),
        ("JavaScript", "LANG", BRASS),
        ("PHP", "LANG", SLATE),
        ("Blade", "TMPL", ORANGE),
        ("Python", "LANG", SAGE),
        ("C++", "FORK", INK_DIM),
        ("React", "UI", ORANGE),
        ("Vite", "BUILD", BRASS),
        ("Tailwind CSS", "STYLE", SAGE),
        ("HTML5", "WEB", ORANGE),
        ("CSS3", "WEB", SLATE),
        ("Git", "TOOL", ORANGE),
        ("GitHub", "TOOL", INK_SUB),
        ("Vercel", "DEPLOY", SAGE),
    ]
    cols = 7
    gap_x, gap_y = 14, 14
    card_w = (1200 - 48 - gap_x * (cols - 1)) // cols
    card_h = 54
    start_x, start_y = 24, 52

    cells = []
    for idx, (name, tag, led) in enumerate(items):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)
        cells.append(
            f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="6" fill="{KEYCAP}" stroke="{BORDER}" stroke-width="1"/>'
            f'<line x1="{x + 1}" y1="{y + card_h - 3}" x2="{x + card_w - 1}" y2="{y + card_h - 3}" stroke="{PANEL_ALT}" stroke-width="3"/>'
            f'<rect x="{x + 12}" y="{y + 13}" width="6" height="6" rx="1" fill="{led}"/>'
            f'<text x="{x + card_w - 12}" y="{y + 19}" text-anchor="end" fill="{INK_DIM}" font-family="{MONO}" font-size="8.5" letter-spacing="1">{tag}</text>'
            f'<text x="{x + 12}" y="{y + 40}" fill="{INK}" font-family="{SANS}" font-size="14" font-weight="600">{name}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="190" viewBox="0 0 1200 190" role="img" aria-label="Tech Stack Keycap Rack">
  <rect x="0.5" y="0.5" width="1199" height="189" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="24" y="20" width="8" height="8" rx="1" fill="{ORANGE}"/>
  <text x="40" y="28" fill="{INK}" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.6">PATCH BAY · VERIFIED STACK</text>
  <text x="1176" y="28" text-anchor="end" fill="{INK_DIM}" font-family="{MONO}" font-size="10" letter-spacing="1.2">14 MODULES ACTIVE</text>
  {"".join(cells)}
</svg>
'''


def build_project_card(
    mod_id: str,
    title: str,
    desc_line1: str,
    desc_line2: str,
    stack: str,
    accent: str,
    status: str = "PUBLIC",
) -> str:
    """560x168 Eurorack / industrial blueprint project module card."""
    w, h = 560, 168
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title} — {stack}">
  <style>
    .dot {{ animation: blink 2.6s steps(1) infinite; }}
    @keyframes blink {{ 0%, 72% {{ opacity: 1; }} 73%, 100% {{ opacity: 0.3; }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="0.5" y="0.5" width="6" height="{h - 1}" rx="3" fill="{accent}"/>
  {screw(w - 18, 18, 3.5)}{screw(w - 18, h - 18, 3.5)}

  <text x="26" y="30" fill="{INK_DIM}" font-family="{MONO}" font-size="10" letter-spacing="1.6">{mod_id} // {status}</text>
  <circle cx="516" cy="26" r="3.5" fill="{accent}" class="dot"/>

  <text x="26" y="64" fill="{INK}" font-family="{SANS}" font-size="24" font-weight="700" letter-spacing="-0.3">{title}</text>
  <text x="26" y="92" fill="{INK_SUB}" font-family="{SANS}" font-size="13.5">{desc_line1}</text>
  <text x="26" y="111" fill="{INK_SUB}" font-family="{SANS}" font-size="13.5">{desc_line2}</text>

  <line x1="26" y1="128" x2="{w - 34}" y2="128" stroke="{BORDER}" stroke-width="1"/>
  <text x="26" y="149" fill="{INK_DIM}" font-family="{MONO}" font-size="11" letter-spacing="0.4">{stack}</text>
  <text x="{w - 34}" y="149" text-anchor="end" fill="{accent}" font-family="{MONO}" font-size="11" font-weight="700">OPEN ↗</text>
</svg>
'''


def build_activity_wave(weekly: List[int], total_contributions: int) -> str:
    """1200x192 animated analog tape waveform showing real 53-week GitHub contributions."""
    w, h = 1200, 192
    n = len(weekly) or 1
    max_val = max(weekly) or 1
    plot_x = 36
    plot_w = w - 72
    base_y = 148
    max_h = 78
    step = plot_w / n
    bar_w = max(6.0, step - 4.0)

    bars = []
    for i, val in enumerate(weekly):
        x = plot_x + i * step
        bh = 4 if val == 0 else max(8, (val / max_val) * max_h)
        y = base_y - bh
        if val == 0:
            color = TICK
        elif val < 10:
            color = BORDER_HI
        elif val < 20:
            color = INK_SUB
        else:
            color = ORANGE
        bars.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="1.5" fill="{color}"/>'
        )

    # Subtle ruler ticks
    month_marks = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    labels = []
    for i, m in enumerate(month_marks):
        lx = plot_x + (i / 12) * plot_w + 18
        labels.append(
            f'<text x="{lx:.1f}" y="170" fill="{INK_DIM}" font-family="{MONO}" font-size="9.5" letter-spacing="1.2">{m}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Animated contribution waveform — {total_contributions} contributions in the last year">
  <style>
    .playhead {{ animation: scan 7s linear infinite; }}
    @keyframes scan {{
      0% {{ transform: translateX(0px); }}
      100% {{ transform: translateX({plot_w}px); }}
    }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  <rect x="36" y="22" width="8" height="8" rx="4" fill="{ORANGE}"/>
  <text x="52" y="30" fill="{INK}" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.5">CONTRIBUTION TAPE · 53 WEEKS</text>
  <text x="{w - 36}" y="30" text-anchor="end" fill="{INK_SUB}" font-family="{MONO}" font-size="11">{total_contributions} CONTRIBUTIONS (REAL DATA)</text>
  <line x1="36" y1="46" x2="{w - 36}" y2="46" stroke="{BORDER}" stroke-width="1"/>

  <!-- Baseline & mid reference line -->
  <line x1="{plot_x}" y1="{base_y - max_h / 2:.1f}" x2="{plot_x + plot_w}" y2="{base_y - max_h / 2:.1f}" stroke="{TICK}" stroke-dasharray="4 6" stroke-width="1"/>
  <line x1="{plot_x}" y1="{base_y + 2}" x2="{plot_x + plot_w}" y2="{base_y + 2}" stroke="{BORDER_HI}" stroke-width="1"/>

  {"".join(bars)}
  {"".join(labels)}

  <!-- Animated International Orange Playhead -->
  <g class="playhead">
    <line x1="{plot_x}" y1="58" x2="{plot_x}" y2="{base_y + 2}" stroke="{ORANGE}" stroke-width="2"/>
    <polygon points="{plot_x - 5},54 {plot_x + 5},54 {plot_x},62" fill="{ORANGE}"/>
  </g>
</svg>
'''


def build_stats_strip(stats: Dict[str, object]) -> str:
    """1200x168 full-width matte hardware LCD instrument cluster."""
    w, h = 1200, 168
    cards = [
        (str(stats["contributions"]), "CONTRIBUTIONS", "last 12 months", ORANGE),
        (str(stats["original_repos"]), "ORIGINAL REPOS", f'{stats["public_repos"]} total public', INK),
        (str(stats["forks"]), "FORKS RECEIVED", "community copies", INK),
        (str(stats["followers"]), "FOLLOWERS", f'{stats["following"]} following', SAGE),
    ]
    blocks = []
    col_w = 286
    for i, (val, label, sub, val_color) in enumerate(cards):
        x = 30 + i * col_w
        if i > 0:
            blocks.append(f'<line x1="{x - 16}" y1="30" x2="{x - 16}" y2="122" stroke="{BORDER}" stroke-width="1"/>')
        blocks.append(
            f'<text x="{x}" y="78" fill="{val_color}" font-family="{SANS}" font-size="48" font-weight="800">{val}</text>'
            f'<text x="{x}" y="102" fill="{INK}" font-family="{MONO}" font-size="11.5" font-weight="700" letter-spacing="1.4">{label}</text>'
            f'<text x="{x}" y="120" fill="{INK_DIM}" font-family="{MONO}" font-size="10.5">{sub}</text>'
        )

    # Bottom segmented analog tape meter
    segs = []
    seg_colors = [ORANGE, BORDER_HI, INK_SUB, TICK, SAGE, TICK, BORDER_HI, ORANGE]
    for i in range(30):
        sx = 24 + i * 38.6
        color = seg_colors[i % len(seg_colors)]
        segs.append(f'<rect x="{sx:.1f}" y="142" width="30" height="8" rx="1" fill="{color}"/>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="GitHub statistics summary for IlyassaPutra-png">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{PANEL}" stroke="{BORDER}"/>
  {"".join(blocks)}
  {"".join(segs)}
</svg>
'''


def build_connect_button(label: str, sub: str, accent: str, idx: str) -> str:
    """360x72 tactile hardware push-button SVG."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="360" height="72" viewBox="0 0 360 72" role="img" aria-label="{label}">
  <rect x="0.5" y="0.5" width="359" height="71" rx="8" fill="{KEYCAP}" stroke="{BORDER_HI}"/>
  <rect x="0.5" y="65" width="359" height="6.5" rx="3" fill="{PANEL_ALT}"/>
  <rect x="18" y="20" width="8" height="8" rx="4" fill="{accent}"/>
  <text x="36" y="28" fill="{INK}" font-family="{MONO}" font-size="13" font-weight="700" letter-spacing="1.4">{label}</text>
  <text x="36" y="49" fill="{INK_SUB}" font-family="{MONO}" font-size="11">{sub}</text>
  <text x="340" y="34" text-anchor="end" fill="{INK_DIM}" font-family="{MONO}" font-size="10">{idx}</text>
  <text x="340" y="51" text-anchor="end" fill="{accent}" font-family="{MONO}" font-size="12" font-weight="700">↗</text>
</svg>
'''


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    (OUT / "hero-console.svg").write_text(build_hero_console(), encoding="utf-8")
    (OUT / "hello.svg").write_text(build_hello(), encoding="utf-8")
    (OUT / "mascot-desk.svg").write_text(build_mascot_desk(), encoding="utf-8")
    (OUT / "tech.svg").write_text(build_tech_rack(), encoding="utf-8")

    # Project module cards (100% real repos owned by IlyassaPutra-png)
    projects = [
        (
            "proj-portofolio.svg",
            "MOD-01",
            "Portofolio",
            "Personal developer portfolio web app with clean",
            "layout structure and interactive motion.",
            "TypeScript · React · Vite · Tailwind · GSAP",
            ORANGE,
            "LIVE",
        ),
        (
            "proj-sman.svg",
            "MOD-02",
            "SMAN-01-PARAKANSALAK",
            "Web project organized with dedicated backend",
            "(BE) and frontend (FE) directories.",
            "Blade · PHP · CSS · JavaScript · TypeScript",
            SAGE,
            "PUBLIC",
        ),
        (
            "proj-wedding.svg",
            "MOD-03",
            "wedding",
            "Interactive web application composed from modern",
            "React components and responsive UI primitives.",
            "TypeScript · React · Vite · Tailwind CSS",
            BRASS,
            "PUBLIC",
        ),
        (
            "proj-client.svg",
            "MOD-04",
            "Portofolio-Client",
            "Client portfolio website focused on clear",
            "presentation and fast responsive delivery.",
            "TypeScript · CSS · JavaScript",
            SLATE,
            "LIVE",
        ),
        (
            "proj-pemweb.svg",
            "MOD-05",
            "PemWeb",
            "Web programming coursework covering core",
            "frontend structure, styling, and scripting.",
            "CSS · HTML · JavaScript",
            INK_SUB,
            "COURSEWORK",
        ),
    ]
    for filename, mod_id, title, d1, d2, stack, accent, status in projects:
        (OUT / filename).write_text(
            build_project_card(mod_id, title, d1, d2, stack, accent, status),
            encoding="utf-8",
        )

    # Load live snapshot if present, otherwise use verified defaults
    data_file = OUT / "stats-data.json"
    if data_file.exists():
        loaded = json.loads(data_file.read_text(encoding="utf-8"))
        weekly = loaded.get("weekly", DEFAULT_WEEKLY)
        stats = {**DEFAULT_STATS, **loaded}
    else:
        weekly = DEFAULT_WEEKLY
        stats = DEFAULT_STATS

    (OUT / "activity-wave.svg").write_text(
        build_activity_wave(weekly, int(stats["contributions"])), encoding="utf-8"
    )
    (OUT / "stats.svg").write_text(build_stats_strip(stats), encoding="utf-8")

    (OUT / "connect-github.svg").write_text(
        build_connect_button("GITHUB", "github.com/IlyassaPutra-png", ORANGE, "CH-01"),
        encoding="utf-8",
    )
    (OUT / "connect-portfolio.svg").write_text(
        build_connect_button("PORTFOLIO", "ilyassa-portfolio-ochre.vercel.app", SAGE, "CH-02"),
        encoding="utf-8",
    )

    print("Generated animated studio SVGs in profile/:")
    for p in sorted(OUT.glob("*.svg")):
        print(f"  {p.name:28s} {p.stat().st_size / 1024:5.1f} KB")


if __name__ == "__main__":
    main()
