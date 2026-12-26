"""Generate flat, matte SVG GitHub statistics cards from real GitHub API data.

Uses only stdlib urllib + GITHUB_TOKEN (if set) so no external services or
custom secrets are required.

Outputs:
  - profile/stats.svg
  - profile/top-languages.svg
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

USERNAME = os.environ.get("GITHUB_ACTOR", "IlyassaPutra-png")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "profile"

# Flat, matte palette matching assets/banner.gif (zero gradients, zero glow)
BG = "#0E1116"
PANEL = "#151A22"
BORDER = "#262D38"
TEXT = "#E6EAF0"
TEXT_SUB = "#9099A8"
TEXT_MUTED = "#5A6373"
ACCENT = "#4E86C6"
TRACK = "#1F2631"

# Restrained, low-saturation flat bar colors for languages
LANG_COLORS = [
    "#4E86C6",  # Steel blue
    "#5A9E7D",  # Muted sage
    "#8E9BB0",  # Cool slate
    "#B0986C",  # Warm ochre
    "#6E7B91",  # Dusty pewter
    "#7A8C99",  # Mineral grey
]


def api_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-profile-stats",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_data() -> Dict[str, Any]:
    user = api_get(f"https://api.github.com/users/{USERNAME}")
    repos: List[Dict[str, Any]] = api_get(
        f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner"
    )
    own_repos = [r for r in repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in own_repos)

    lang_bytes: Dict[str, int] = {}
    for repo in own_repos:
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            data = api_get(lang_url)
            for lang, count in data.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
        except urllib.error.HTTPError:
            continue

    top_langs = sorted(lang_bytes.items(), key=lambda x: x[1], reverse=True)[:6]
    total_bytes = sum(v for _, v in top_langs) or 1

    return {
        "username": user.get("login", USERNAME),
        "public_repos": int(user.get("public_repos", len(repos))),
        "original_repos": len(own_repos),
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "stars": total_stars,
        "forks": total_forks,
        "languages": [
            {"name": k, "bytes": v, "pct": round((v / total_bytes) * 100, 1)}
            for k, v in top_langs
        ],
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d UTC"),
    }


def render_stats_svg(data: Dict[str, Any]) -> str:
    metrics = [
        ("ORIGINAL REPOS", str(data["original_repos"])),
        ("PUBLIC REPOS", str(data["public_repos"])),
        ("STARS EARNED", str(data["stars"])),
        ("FORKS", str(data["forks"])),
        ("FOLLOWERS", str(data["followers"])),
        ("FOLLOWING", str(data["following"])),
    ]

    cells = []
    col_w = 148
    for idx, (label, val) in enumerate(metrics):
        col = idx % 3
        row = idx // 3
        x = 24 + col * col_w
        y = 64 + row * 68
        cells.append(
            f'<text x="{x}" y="{y}" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" '
            f'font-size="10" letter-spacing="0.8">{label}</text>'
            f'<text x="{x}" y="{y + 28}" fill="{TEXT}" font-family="ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif" '
            f'font-size="24" font-weight="600">{val}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="214" viewBox="0 0 480 214" role="img" aria-label="GitHub Overview Statistics for {data["username"]}">
  <rect x="0.5" y="0.5" width="479" height="213" rx="6" fill="{PANEL}" stroke="{BORDER}" />
  <rect x="24" y="22" width="3" height="16" fill="{ACCENT}" />
  <text x="36" y="34" fill="{TEXT}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="12" font-weight="600" letter-spacing="1.2">GITHUB OVERVIEW</text>
  <text x="456" y="34" text-anchor="end" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10">{data["username"]}</text>
  <line x1="24" y1="48" x2="456" y2="48" stroke="{BORDER}" stroke-width="1" />
  {"".join(cells)}
  <line x1="24" y1="184" x2="456" y2="184" stroke="{TRACK}" stroke-width="1" />
  <text x="24" y="201" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="9.5">Source: GitHub REST API · public repositories</text>
  <text x="456" y="201" text-anchor="end" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="9.5">{data["updated"]}</text>
</svg>
'''


def render_languages_svg(data: Dict[str, Any]) -> str:
    langs = data["languages"]
    bar_w = 432
    bar_x = 24
    bar_y = 66

    segments = []
    cursor = float(bar_x)
    for i, item in enumerate(langs):
        seg_w = (item["pct"] / 100.0) * bar_w
        if i == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cursor)
        color = LANG_COLORS[i % len(LANG_COLORS)]
        segments.append(
            f'<rect x="{cursor:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="10" fill="{color}" />'
        )
        cursor += seg_w

    legend = []
    for i, item in enumerate(langs):
        col = i % 2
        row = i // 2
        lx = 24 + col * 224
        ly = 104 + row * 26
        color = LANG_COLORS[i % len(LANG_COLORS)]
        legend.append(
            f'<rect x="{lx}" y="{ly - 8}" width="8" height="8" rx="1" fill="{color}" />'
            f'<text x="{lx + 16}" y="{ly}" fill="{TEXT}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="11.5">{item["name"]}</text>'
            f'<text x="{lx + 198}" y="{ly}" text-anchor="end" fill="{TEXT_SUB}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="11">{item["pct"]:.1f}%</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="480" height="214" viewBox="0 0 480 214" role="img" aria-label="Top Programming Languages for {data["username"]}">
  <rect x="0.5" y="0.5" width="479" height="213" rx="6" fill="{PANEL}" stroke="{BORDER}" />
  <rect x="24" y="22" width="3" height="16" fill="{ACCENT}" />
  <text x="36" y="34" fill="{TEXT}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="12" font-weight="600" letter-spacing="1.2">TOP LANGUAGES</text>
  <text x="456" y="34" text-anchor="end" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="10">by bytes (non-fork)</text>
  <line x1="24" y1="48" x2="456" y2="48" stroke="{BORDER}" stroke-width="1" />
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="10" fill="{TRACK}" />
  {"".join(segments)}
  {"".join(legend)}
  <line x1="24" y1="184" x2="456" y2="184" stroke="{TRACK}" stroke-width="1" />
  <text x="24" y="201" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="9.5">Source: GitHub REST API · owned repositories</text>
  <text x="456" y="201" text-anchor="end" fill="{TEXT_MUTED}" font-family="ui-monospace, SFMono-Regular, Consolas, monospace" font-size="9.5">{data["updated"]}</text>
</svg>
'''


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = fetch_data()
    (OUT_DIR / "stats.svg").write_text(render_stats_svg(data), encoding="utf-8")
    (OUT_DIR / "top-languages.svg").write_text(render_languages_svg(data), encoding="utf-8")
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
