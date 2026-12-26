"""Generate flat, matte, non-AI-slop GitHub profile visual assets.

Outputs:
  - assets/banner.gif              (1200x400, 12 FPS, 60 frames = 5.0s, seamless loop)
  - assets/banner-static.png       (1200x400, static fallback)
  - assets/developer-animation.gif (680x220, 10 FPS, 48 frames = 4.8s, seamless loop)
  - assets/social-preview.png      (1280x640, GitHub social preview)

Design philosophy:
  Pure solid matte surfaces, 1px hairline borders, crisp typography,
  restrained single-accent palette. Zero gradients, zero neon glow.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
from typing import List, Tuple

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Palette — flat, matte, editorial dark (no gradients, no neon glow)
# ---------------------------------------------------------------------------
BG = (14, 17, 22)          # #0E1116 Obsidian charcoal canvas
PANEL = (21, 26, 34)       # #151A22 Elevated matte panel
PANEL_TOP = (25, 31, 41)   # #191F29 Terminal header bar
BORDER = (38, 45, 56)      # #262D38 Hairline border
GRID = (24, 29, 38)        # #181D26 Subtle background grid
GRID_MAJOR = (31, 38, 49)  # #1F2631 Major tick line

TEXT = (230, 234, 240)     # #E6EAF0 Primary off-white
TEXT_SUB = (144, 153, 168) # #9099A8 Secondary pewter
TEXT_MUTED = (90, 99, 115) # #5A6373 Muted slate

ACCENT = (78, 134, 198)    # #4E86C6 Restrained steel blue (single accent)
ACCENT_DIM = (48, 72, 102) # #304866 Muted steel blue for ticks/cursors
OK_DOT = (90, 158, 125)    # #5A9E7D Calm muted sage for status indicator
WARN_TXT = (176, 152, 108) # #B0986C Restrained warm ochre for strings

DOT_RED = (72, 78, 90)     # Monochrome window controls (flat, quiet)
DOT_YEL = (72, 78, 90)
DOT_GRN = (72, 78, 90)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_DIR = Path(r"C:\Windows\Fonts")


def load_font(candidates: List[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        path = FONT_DIR / name
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


# Typography
F_DISPLAY_LG = load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 62)
F_DISPLAY_XL = load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 76)
F_SUB = load_font(["segoeui.ttf", "arial.ttf"], 19)
F_TAG = load_font(["segoeui.ttf", "arial.ttf"], 17)
F_MONO_SM = load_font(["consola.ttf", "cour.ttf"], 13)
F_MONO = load_font(["consola.ttf", "cour.ttf"], 15)
F_MONO_B = load_font(["consolab.ttf", "consola.ttf", "cour.ttf"], 15)
F_MONO_XS = load_font(["consola.ttf", "cour.ttf"], 12)


def draw_tracked_text(
    draw: ImageDraw.ImageDraw,
    xy: Tuple[int, int],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: Tuple[int, int, int],
    tracking: int = 0,
) -> int:
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        bbox = draw.textbbox((x, y), ch, font=font)
        x += (bbox[2] - bbox[0]) + tracking
    return x


def draw_flat_grid(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    step: int = 40,
    major_every: int = 4,
    offset_x: int = 0,
) -> None:
    """Crisp flat architectural grid (1px lines, zero glow)."""
    for x in range(offset_x % step, w, step):
        is_major = ((x - offset_x) // step) % major_every == 0
        draw.line([(x, 0), (x, h)], fill=GRID_MAJOR if is_major else GRID, width=1)
    for y in range(0, h, step):
        is_major = (y // step) % major_every == 0
        draw.line([(0, y), (w, y)], fill=GRID_MAJOR if is_major else GRID, width=1)


def draw_corner_marks(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    size: int = 10,
    color: Tuple[int, int, int] = BORDER,
) -> None:
    """Minimal blueprint corner brackets."""
    # Top-left
    draw.line([(x0, y0), (x0 + size, y0)], fill=color, width=1)
    draw.line([(x0, y0), (x0, y0 + size)], fill=color, width=1)
    # Top-right
    draw.line([(x1 - size, y0), (x1, y0)], fill=color, width=1)
    draw.line([(x1, y0), (x1, y0 + size)], fill=color, width=1)
    # Bottom-left
    draw.line([(x0, y1 - size), (x0, y1)], fill=color, width=1)
    draw.line([(x0, y1), (x0 + size, y1)], fill=color, width=1)
    # Bottom-right
    draw.line([(x1 - size, y1), (x1, y1)], fill=color, width=1)
    draw.line([(x1, y1 - size), (x1, y1)], fill=color, width=1)


# Terminal code lines for the hero banner
BANNER_CODE: List[Tuple[str, List[Tuple[str, Tuple[int, int, int]]]]] = [
    ("01", [("const ", ACCENT), ("developer ", TEXT), ("= {", TEXT_SUB)]),
    ("02", [("  name: ", TEXT_SUB), ('"Ilyassa Putra"', WARN_TXT), (",", TEXT_SUB)]),
    ("03", [("  role: ", TEXT_SUB), ('"Software Developer"', WARN_TXT), (",", TEXT_SUB)]),
    ("04", [("  focus: [", TEXT_SUB), ('"Web"', WARN_TXT), (", ", TEXT_SUB), ('"Systems"', WARN_TXT), (", ", TEXT_SUB), ('"UI/UX"', WARN_TXT), ("],", TEXT_SUB)]),
    ("05", [("  stack: [", TEXT_SUB), ('"TypeScript"', WARN_TXT), (", ", TEXT_SUB), ('"PHP"', WARN_TXT), (", ", TEXT_SUB), ('"Python"', WARN_TXT), ("],", TEXT_SUB)]),
    ("06", [("  mode: ", TEXT_SUB), ('"always-learning"', WARN_TXT)]),
    ("07", [("};", TEXT_SUB)]),
    ("08", [("", TEXT)]),
    ("09", [("$ ", OK_DOT), ("status --check", TEXT)]),
    ("10", [("ready · building practical software", TEXT_MUTED)]),
]

# Deterministic quiet drifting tick coordinates (flat 3x3 squares)
PARTICLES = [
    (640, 42, 0.0, 1),
    (715, 360, 0.25, 1),
    (835, 38, 0.5, 2),
    (960, 365, 0.72, 1),
    (1125, 48, 0.12, 1),
    (590, 345, 0.85, 1),
    (480, 52, 0.4, 1),
    (1152, 348, 0.62, 2),
]


def render_banner_frame(frame_idx: int, total_frames: int, static: bool = False) -> Image.Image:
    w, h = 1200, 400
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    t = 0.0 if static else frame_idx / total_frames  # 0.0 .. 1.0

    # Subtle architectural grid (slow 40px seamless horizontal drift)
    grid_shift = 0 if static else int(round(t * 40)) % 40
    draw_flat_grid(draw, w, h, step=40, major_every=4, offset_x=grid_shift)

    # Outer flat hairline frame (quiet border framing the whole banner)
    draw.rectangle([16, 16, w - 17, h - 17], outline=BORDER, width=1)
    draw_corner_marks(draw, 16, 16, w - 17, h - 17, size=14, color=ACCENT_DIM)

    # Subtle flat vertical scan hairline (1px, calm, sweeps smoothly right of divider)
    if not static:
        scan_x = 580 + int(t * (w - 600))
        draw.line([(scan_x, 17), (scan_x, h - 18)], fill=(29, 36, 48), width=1)

    # Quiet drifting flat ticks (no glow, no blur)
    for px, py, phase, size in PARTICLES:
        dy = 0 if static else int(round(math.sin((t + phase) * 2 * math.pi) * 6))
        color = ACCENT_DIM if size == 2 else (44, 53, 66)
        draw.rectangle([px, py + dy, px + size, py + dy + size], fill=color)

    # Left vertical accent rail (2px flat steel blue)
    draw.rectangle([48, 92, 50, 298], fill=ACCENT)

    # Top metadata line
    draw_tracked_text(draw, (68, 88), "DEVELOPER PROFILE", F_MONO_XS, TEXT_MUTED, tracking=2)
    draw.rectangle([232, 95, 290, 95], fill=BORDER)
    draw_tracked_text(draw, (302, 88), "01", F_MONO_XS, ACCENT, tracking=1)

    # Main Name (solid crisp off-white, always fully readable)
    draw_tracked_text(draw, (66, 118), "ILYASSA", F_DISPLAY_LG, TEXT, tracking=3)
    draw_tracked_text(draw, (66, 180), "PUTRA", F_DISPLAY_LG, TEXT, tracking=3)

    # Solid hairline divider + short steel-blue segment
    draw.rectangle([68, 256, 492, 256], fill=BORDER)
    bar_w = 120 if static else 96 + int(round((math.sin(t * 2 * math.pi) * 0.5 + 0.5) * 44))
    draw.rectangle([68, 255, 68 + bar_w, 257], fill=ACCENT)

    # Subtitle
    draw_tracked_text(draw, (68, 271), "SOFTWARE DEVELOPER", F_SUB, ACCENT, tracking=3)

    # Tagline
    draw.text((68, 304), "Building ideas into meaningful digital experiences.", font=F_TAG, fill=TEXT_SUB)

    # Bottom status line on left
    draw.rectangle([68, 349, 75, 356], fill=OK_DOT)
    draw_tracked_text(draw, (84, 345), "github.com/IlyassaPutra-png", F_MONO_XS, TEXT_MUTED, tracking=1)

    # Vertical hairline separator between hero typography and terminal panel
    draw.line([(574, 48), (574, h - 49)], fill=GRID_MAJOR, width=1)

    # Right side: Flat matte terminal window
    tx0, ty0, tx1, ty1 = 608, 56, 1152, 348
    draw.rectangle([tx0, ty0, tx1, ty1], fill=PANEL, outline=BORDER, width=1)
    # Header bar
    draw.rectangle([tx0 + 1, ty0 + 1, tx1 - 1, ty0 + 34], fill=PANEL_TOP)
    draw.line([(tx0, ty0 + 34), (tx1, ty0 + 34)], fill=BORDER, width=1)

    # Quiet monochrome window controls
    for i, c in enumerate((DOT_RED, DOT_YEL, DOT_GRN)):
        cx = tx0 + 18 + i * 16
        cy = ty0 + 17
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=c)

    # Terminal title
    draw.text((tx0 + 74, ty0 + 10), "profile.ts", font=F_MONO_XS, fill=TEXT_SUB)
    draw.text((tx1 - 92, ty0 + 10), "UTF-8 · LF", font=F_MONO_XS, fill=TEXT_MUTED)

    # Subtle animated indicator line on terminal header (flat 2px)
    if not static:
        prog_w = int(round((tx1 - tx0 - 2) * (0.15 + 0.85 * (0.5 - 0.5 * math.cos(t * 2 * math.pi)))))
        draw.rectangle([tx0 + 1, ty0 + 33, tx0 + 1 + prog_w, ty0 + 34], fill=ACCENT)
    else:
        draw.rectangle([tx0 + 1, ty0 + 33, tx1 - 1, ty0 + 34], fill=ACCENT_DIM)

    # Typing / reveal logic:
    # Full text is shown for most of the loop so it stays readable and calm;
    # lines 09 & 10 smoothly type/cycle at the end.
    cmd_text = "status --check"
    if static:
        typed_len = len(cmd_text)
        show_output = True
        cursor_on = True
    else:
        if t < 0.45:
            typed_len = int(min(len(cmd_text), (t / 0.35) * len(cmd_text)))
            show_output = False
        elif t < 0.88:
            typed_len = len(cmd_text)
            show_output = True
        else:
            typed_len = len(cmd_text)
            show_output = t < 0.94
        # Crisp ~2Hz blinking cursor
        cursor_on = (frame_idx // 6) % 2 == 0

    line_y = ty0 + 50
    line_h = 21
    for idx, (lineno, segments) in enumerate(BANNER_CODE):
        draw.text((tx0 + 16, line_y), lineno, font=F_MONO_XS, fill=TEXT_MUTED)
        x = tx0 + 44
        if idx == 8:
            # Animated command line
            draw.text((x, line_y), "$ ", font=F_MONO, fill=OK_DOT)
            x += draw.textbbox((0, 0), "$ ", font=F_MONO)[2]
            shown = cmd_text[:typed_len]
            draw.text((x, line_y), shown, font=F_MONO, fill=TEXT)
            x += draw.textbbox((0, 0), shown, font=F_MONO)[2]
            if cursor_on and not show_output:
                draw.rectangle([x + 2, line_y + 2, x + 10, line_y + 16], fill=ACCENT)
        elif idx == 9:
            if show_output:
                draw.rectangle([x, line_y + 5, x + 6, line_y + 11], fill=OK_DOT)
                draw.text((x + 14, line_y), "ready · building practical software", font=F_MONO_SM, fill=TEXT_SUB)
                end_x = x + 14 + draw.textbbox((0, 0), "ready · building practical software", font=F_MONO_SM)[2]
                if cursor_on:
                    draw.rectangle([end_x + 6, line_y + 2, end_x + 14, line_y + 15], fill=ACCENT)
        else:
            for chunk, color in segments:
                if not chunk:
                    continue
                draw.text((x, line_y), chunk, font=F_MONO, fill=color)
                x += draw.textbbox((0, 0), chunk, font=F_MONO)[2]
        line_y += line_h

    # Terminal subtle footer bar
    draw.line([(tx0, ty1 - 30), (tx1, ty1 - 30)], fill=BORDER, width=1)
    draw.text((tx0 + 16, ty1 - 21), "branch: main", font=F_MONO_XS, fill=TEXT_MUTED)
    status_label = "STATUS: ACTIVE" if (static or (frame_idx // 15) % 2 == 0) else "STATUS: READY "
    draw.text((tx1 - 116, ty1 - 21), status_label, font=F_MONO_XS, fill=TEXT_SUB)

    return img


def render_mini_terminal_frame(frame_idx: int, total_frames: int) -> Image.Image:
    w, h = 680, 220
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    t = frame_idx / total_frames
    cursor_on = (frame_idx // 5) % 2 == 0

    # Flat matte window container
    draw.rectangle([2, 2, w - 3, h - 3], fill=PANEL, outline=BORDER, width=1)
    draw.rectangle([3, 3, w - 4, 34], fill=PANEL_TOP)
    draw.line([(2, 34), (w - 3, 34)], fill=BORDER, width=1)

    for i in range(3):
        cx = 18 + i * 15
        draw.ellipse([cx - 3.5, 14.5, cx + 3.5, 21.5], fill=DOT_RED)

    draw.text((68, 11), "ilyassa@dev — bash", font=F_MONO_XS, fill=TEXT_SUB)
    draw.text((w - 86, 11), "session: 01", font=F_MONO_XS, fill=TEXT_MUTED)

    script = [
        ("cmd", "whoami"),
        ("out", "Ilyassa Putra — Software Developer"),
        ("cmd", "cat focus.txt"),
        ("out", "Web · Backend · Database · UI/UX · AI"),
        ("cmd", "git log -1 --oneline"),
        ("out", "feat: keep learning, keep building"),
    ]

    # Timeline across 48 frames (4.8s)
    # 0..38: reveal progressively; 38..48: hold full output cleanly
    steps = [
        (0.02, 0.14),  # whoami
        (0.18, 0.34),  # cat focus.txt
        (0.38, 0.58),  # git log
    ]

    y = 50
    lh = 25
    cmd_idx = 0
    active_cursor_xy: Tuple[int, int] | None = None

    for kind, text in script:
        if kind == "cmd":
            start, end = steps[cmd_idx]
            cmd_idx += 1
            if t < start:
                break
            draw.text((20, y), "›", font=F_MONO_B, fill=OK_DOT)
            draw.text((34, y), " ", font=F_MONO, fill=TEXT)
            prog = min(1.0, (t - start) / max(0.001, end - start))
            n = int(round(prog * len(text)))
            shown = text[:n]
            draw.text((40, y), shown, font=F_MONO, fill=TEXT)
            cx = 40 + draw.textbbox((0, 0), shown, font=F_MONO)[2]
            if prog < 1.0:
                active_cursor_xy = (cx + 2, y + 2)
                break
        else:
            prev_end = steps[cmd_idx - 1][1]
            if t >= prev_end + 0.04:
                color = ACCENT if "feat:" in text else TEXT_SUB
                draw.text((40, y), text, font=F_MONO_SM, fill=color)
                if cmd_idx == len(steps):
                    cx = 40 + draw.textbbox((0, 0), text, font=F_MONO_SM)[2]
                    active_cursor_xy = (cx + 6, y + 2)
        y += lh

    if active_cursor_xy and cursor_on:
        ax, ay = active_cursor_xy
        draw.rectangle([ax, ay, ax + 8, ay + 14], fill=ACCENT)

    return img


def render_social_preview() -> Image.Image:
    w, h = 1280, 640
    img = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(img)

    draw_flat_grid(draw, w, h, step=40, major_every=4)
    draw.rectangle([28, 28, w - 29, h - 29], outline=BORDER, width=1)
    draw_corner_marks(draw, 28, 28, w - 29, h - 29, size=18, color=ACCENT_DIM)

    draw.rectangle([86, 175, 89, 445], fill=ACCENT)
    draw_tracked_text(draw, (118, 172), "GITHUB.COM / ILYASSAPUTRA-PNG", F_MONO_SM, TEXT_MUTED, tracking=2)

    draw_tracked_text(draw, (116, 212), "ILYASSA", F_DISPLAY_XL, TEXT, tracking=4)
    draw_tracked_text(draw, (116, 290), "PUTRA", F_DISPLAY_XL, TEXT, tracking=4)

    draw.rectangle([118, 384, 520, 384], fill=BORDER)
    draw.rectangle([118, 383, 250, 386], fill=ACCENT)

    draw_tracked_text(draw, (118, 408), "SOFTWARE DEVELOPER", F_SUB, ACCENT, tracking=3)
    draw.text(
        (118, 446),
        "Building ideas into meaningful digital experiences.",
        font=F_TAG,
        fill=TEXT_SUB,
    )

    # Right side compact matte card
    cx0, cy0, cx1, cy1 = 790, 190, 1188, 448
    draw.rectangle([cx0, cy0, cx1, cy1], fill=PANEL, outline=BORDER, width=1)
    draw.rectangle([cx0 + 1, cy0 + 1, cx1 - 1, cy0 + 36], fill=PANEL_TOP)
    draw.line([(cx0, cy0 + 36), (cx1, cy0 + 36)], fill=BORDER, width=1)
    draw.text((cx0 + 20, cy0 + 12), "overview.json", font=F_MONO_XS, fill=TEXT_SUB)

    rows = [
        ("focus", '"Web · Backend · UI/UX"'),
        ("languages", '"TS · PHP · Python · C++"'),
        ("approach", '"Clean, practical, readable"'),
        ("status", '"Open to learning"'),
    ]
    ry = cy0 + 62
    for key, val in rows:
        draw.text((cx0 + 24, ry), f'"{key}":', font=F_MONO_SM, fill=TEXT_MUTED)
        draw.text((cx0 + 128, ry), val, font=F_MONO_SM, fill=TEXT)
        draw.line([(cx0 + 24, ry + 26), (cx1 - 24, ry + 26)], fill=GRID_MAJOR, width=1)
        ry += 44

    # Bottom footer inside frame
    draw.rectangle([118, 560, 126, 568], fill=OK_DOT)
    draw_tracked_text(draw, (136, 557), "CREATIVE PROFESSIONAL · DARK MATTE", F_MONO_XS, TEXT_MUTED, tracking=2)

    return img


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)

    # 1. Animated hero banner: 1200x400, 12 FPS, 60 frames = 5.0s
    banner_frames_total = 60
    print("Rendering assets/banner.gif ...")
    banner_frames = [
        render_banner_frame(i, banner_frames_total, static=False)
        for i in range(banner_frames_total)
    ]
    # Quantize with a shared adaptive palette for crisp flat colors and tiny file size
    pal_img = banner_frames[0].quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized_banner = [
        f.quantize(palette=pal_img, dither=Image.Dither.NONE) for f in banner_frames
    ]
    banner_gif_path = ASSETS / "banner.gif"
    quantized_banner[0].save(
        banner_gif_path,
        save_all=True,
        append_images=quantized_banner[1:],
        duration=83,  # ~12 FPS (60 * 83ms ≈ 4.98s)
        loop=0,
        optimize=True,
        disposal=2,
    )

    # 2. Static fallback PNG
    print("Rendering assets/banner-static.png ...")
    static_banner = render_banner_frame(0, 1, static=True)
    static_png_path = ASSETS / "banner-static.png"
    static_banner.save(static_png_path, format="PNG", optimize=True)

    # 3. Lightweight mini terminal GIF: 680x220, 10 FPS, 48 frames = 4.8s
    mini_total = 48
    print("Rendering assets/developer-animation.gif ...")
    mini_frames = [render_mini_terminal_frame(i, mini_total) for i in range(mini_total)]
    mini_pal = mini_frames[0].quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    quantized_mini = [
        f.quantize(palette=mini_pal, dither=Image.Dither.NONE) for f in mini_frames
    ]
    mini_gif_path = ASSETS / "developer-animation.gif"
    quantized_mini[0].save(
        mini_gif_path,
        save_all=True,
        append_images=quantized_mini[1:],
        duration=100,  # 10 FPS (4.8s)
        loop=0,
        optimize=True,
        disposal=2,
    )

    # 4. Social preview PNG: 1280x640
    print("Rendering assets/social-preview.png ...")
    social_path = ASSETS / "social-preview.png"
    render_social_preview().save(social_path, format="PNG", optimize=True)

    print("Done! File sizes:")
    for p in (banner_gif_path, static_png_path, mini_gif_path, social_path):
        kb = os.path.getsize(p) / 1024
        print(f"  {p.relative_to(ROOT)}: {kb:.1f} KB")


if __name__ == "__main__":
    main()
