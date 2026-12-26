"""Fetch real GitHub stats and regenerate Analog Studio SVGs.

Uses stdlib urllib + GITHUB_TOKEN (provided automatically by GitHub Actions).
Falls back cleanly to REST API if GraphQL is unavailable (e.g. no token).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

USERNAME = os.environ.get("GITHUB_ACTOR", "IlyassaPutra-png")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "profile" / "stats-data.json"


def rest_get(url: str) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{USERNAME}-studio-profile",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql_query(query: str, variables: Dict[str, Any]) -> Any:
    headers = {
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {TOKEN}",
        "User-Agent": f"{USERNAME}-studio-profile",
    }
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=payload, headers=headers, method="POST"
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    user = rest_get(f"https://api.github.com/users/{USERNAME}")
    repos = rest_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    own_repos = [r for r in repos if not r.get("fork")]

    stats: Dict[str, Any] = {
        "username": user.get("login", USERNAME),
        "public_repos": int(user.get("public_repos", len(repos))),
        "original_repos": len(own_repos),
        "forks": sum(int(r.get("forks_count", 0)) for r in own_repos),
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }

    if DATA_PATH.exists():
        prev = json.loads(DATA_PATH.read_text(encoding="utf-8"))
        stats["contributions"] = prev.get("contributions", 211)
        if "weekly" in prev:
            stats["weekly"] = prev["weekly"]

    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                  }
                }
              }
            }
          }
        }
        """
        try:
            gql = graphql_query(query, {"login": USERNAME})
            cal = gql["data"]["user"]["contributionsCollection"]["contributionCalendar"]
            stats["contributions"] = int(cal["totalContributions"])
            stats["weekly"] = [
                sum(d["contributionCount"] for d in w["contributionDays"])
                for w in cal["weeks"]
            ]
        except (urllib.error.HTTPError, KeyError, TypeError) as exc:
            print(f"GraphQL skipped: {exc}", file=sys.stderr)

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    DATA_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")

    # Regenerate cohesive Analog Studio SVGs using the updated snapshot
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "generate_studio_svgs.py")])


if __name__ == "__main__":
    main()
