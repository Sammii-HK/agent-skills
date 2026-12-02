#!/usr/bin/env python3
"""Judge each post's reach against its own account and platform median, only once views have settled.

Usage:
    python3 median_verdict.py posts.csv
    python3 median_verdict.py posts.json --now 2026-01-10T12:00:00Z --json

Input: CSV with a header row, or a JSON array of objects, with fields
    account, platform, posted_at (ISO 8601), views    and optionally id, text.

Verdicts:
    breakout   views >= 3x the lane median (and at least the breakout floor)
    strong     views >= 2x
    normal     between 0.5x and 2x
    weak       under 0.5x
    too_early  younger than the platform's settle window: no verdict yet
    no_read    settled but views missing or 0: a missing read, not a flop
    no_baseline  fewer than --min-posts other settled posts in the lane

Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import statistics
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Tuple

# Hours after posting before a view count is worth judging. Reads before this are still climbing.
SETTLE_HOURS: Dict[str, float] = {
    "threads": 18,          # most reach arrives within the first day
    "x": 24,
    "bluesky": 24,
    "instagram": 48,
    "facebook": 48,
    "tiktok": 72,           # the For You page can pick a post up on day two or three
    "youtube": 72,
    "linkedin": 72,         # slow feed, and analytics are often read weekly
    "pinterest": 9 * 24,    # pins commonly show near zero for a week, then ramp
}
DEFAULT_SETTLE_HOURS = 48
PLATFORM_ALIASES = {"twitter": "x", "ig": "instagram", "yt": "youtube", "fb": "facebook", "tt": "tiktok"}

STRONG = 2.0
BREAKOUT = 3.0
WEAK = 0.5
BREAKOUT_FLOOR = 50       # 3x a median of 4 views is 12 views: noise, not a breakout
MIN_POSTS = 8             # settled posts needed before a lane median means anything


@dataclass
class Post:
    account: str
    platform: str
    posted_at: datetime
    views: Optional[float]
    id: str = ""
    text: str = ""


@dataclass
class Verdict:
    id: str
    account: str
    platform: str
    posted_at: str
    views: Optional[float]
    age_h: float
    median: Optional[float]
    multiple: Optional[float]
    verdict: str


def norm_platform(p: str) -> str:
    p = (p or "").strip().lower()
    return PLATFORM_ALIASES.get(p, p)


def settle_hours(platform: str) -> float:
    return SETTLE_HOURS.get(norm_platform(platform), DEFAULT_SETTLE_HOURS)


def parse_time(value: str) -> datetime:
    v = str(value).strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(v)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def parse_views(value: object) -> Optional[float]:
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def load(path: str) -> List[Post]:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    rows = json.loads(raw) if raw.lstrip().startswith("[") else list(csv.DictReader(io.StringIO(raw)))
    posts = []
    for i, r in enumerate(rows):
        posts.append(Post(
            account=str(r.get("account", "")).strip(),
            platform=norm_platform(str(r.get("platform", ""))),
            posted_at=parse_time(r["posted_at"]),
            views=parse_views(r.get("views")),
            id=str(r.get("id") or i),
            text=str(r.get("text") or ""),
        ))
    return posts


def is_settled(post: Post, now: datetime) -> bool:
    return (now - post.posted_at).total_seconds() / 3600 >= settle_hours(post.platform)


def judge(posts: List[Post], now: Optional[datetime] = None, min_posts: int = MIN_POSTS,
          breakout_floor: float = BREAKOUT_FLOOR) -> List[Verdict]:
    """One verdict per post, each against the median of the OTHER settled, read posts in its lane."""
    now = now or datetime.now(timezone.utc)
    lanes: Dict[Tuple[str, str], List[Post]] = {}
    for p in posts:
        lanes.setdefault((p.account, p.platform), []).append(p)

    out: List[Verdict] = []
    for p in posts:
        age_h = (now - p.posted_at).total_seconds() / 3600
        base = dict(id=p.id, account=p.account, platform=p.platform, posted_at=p.posted_at.isoformat(),
                    views=p.views, age_h=round(age_h, 1))
        if not is_settled(p, now):
            out.append(Verdict(**base, median=None, multiple=None, verdict="too_early"))
            continue
        if not p.views:
            out.append(Verdict(**base, median=None, multiple=None, verdict="no_read"))
            continue
        peers = [q.views for q in lanes[(p.account, p.platform)]
                 if q is not p and q.views and is_settled(q, now)]
        if len(peers) < min_posts:
            out.append(Verdict(**base, median=None, multiple=None, verdict="no_baseline"))
            continue
        med = statistics.median(peers)
        multiple = p.views / max(med, 1.0)
        if multiple >= BREAKOUT and p.views >= breakout_floor:
            verdict = "breakout"
        elif multiple >= STRONG:
            verdict = "strong"
        elif multiple < WEAK:
            verdict = "weak"
        else:
            verdict = "normal"
        out.append(Verdict(**base, median=round(med, 1), multiple=round(multiple, 2), verdict=verdict))
    return out


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", help="CSV or JSON file of posts, - for stdin")
    ap.add_argument("--now", help="judge as of this ISO time (default: now, UTC)")
    ap.add_argument("--min-posts", type=int, default=MIN_POSTS)
    ap.add_argument("--breakout-floor", type=float, default=BREAKOUT_FLOOR)
    ap.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = ap.parse_args(list(argv) if argv is not None else None)

    now = parse_time(args.now) if args.now else None
    verdicts = judge(load(args.path), now, args.min_posts, args.breakout_floor)
    if args.json:
        print(json.dumps([asdict(v) for v in verdicts], indent=2))
        return 0
    print(f"{'id':<10} {'account':<14} {'platform':<10} {'age_h':>7} {'views':>9} {'median':>8} {'x':>6}  verdict")
    for v in verdicts:
        views = "" if v.views is None else f"{v.views:.0f}"
        med = "" if v.median is None else f"{v.median:.0f}"
        mult = "" if v.multiple is None else f"{v.multiple:.2f}"
        print(f"{v.id:<10} {v.account:<14} {v.platform:<10} {v.age_h:>7.1f} {views:>9} {med:>8} {mult:>6}  {v.verdict}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
