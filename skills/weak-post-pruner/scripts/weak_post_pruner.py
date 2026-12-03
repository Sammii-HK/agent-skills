#!/usr/bin/env python3
"""List settled posts far below their account's median that are candidates to hide or archive.

Usage:
    python3 weak_post_pruner.py posts.csv
    python3 weak_post_pruner.py posts.json --ratio 0.2 --floor 40 --json

Input: CSV with a header, or a JSON array, with fields
    account, platform, posted_at (ISO 8601), views, comments, saves
and optionally id, url, pinned (true/1/yes).

A post is a candidate only when ALL of these hold:
    * it is older than the platform's settle window plus a grace period (default 14 days minimum)
    * its views are a real read (blank or 0 is a missing read, never a flop)
    * its views are under ratio x the lane median (default 0.2) AND under the absolute floor (default 50)
    * its lane (account + platform) has at least --min-lane settled, read posts, so the median means something

It is never a candidate when it has any comment, any save, or is pinned: those are signs that someone
valued it. Candidates are advice to hide or archive (both reversible). This script recommends deletion
of nothing, edits nothing and calls no API.

Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import statistics
import sys
from datetime import datetime, timedelta, timezone
from typing import Dict, Iterable, List, Optional, Tuple

SETTLE_HOURS: Dict[str, float] = {
    "threads": 18, "x": 24, "bluesky": 24, "instagram": 48, "facebook": 48,
    "tiktok": 72, "youtube": 72, "linkedin": 72, "pinterest": 9 * 24,
}
DEFAULT_SETTLE_HOURS = 48
ALIASES = {"twitter": "x", "ig": "instagram", "yt": "youtube", "fb": "facebook", "tt": "tiktok"}

MIN_AGE_DAYS = 14
LOOKBACK_DAYS = 90
RATIO = 0.2
FLOOR = 50
MIN_LANE = 10
MAX_PER_ACCOUNT = 5


def platform_of(value: object) -> str:
    p = str(value or "").strip().lower()
    return ALIASES.get(p, p)


def parse_time(value: object) -> datetime:
    dt = datetime.fromisoformat(str(value).strip().replace("Z", "+00:00"))
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def num(value: object) -> Optional[float]:
    if value is None or str(value).strip() == "":
        return None
    try:
        return float(str(value).replace(",", ""))
    except ValueError:
        return None


def truthy(value: object) -> bool:
    return str(value or "").strip().lower() in ("1", "true", "yes", "y", "pinned")


def load(path: str) -> List[Dict]:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    rows = json.loads(raw) if raw.lstrip().startswith("[") else list(csv.DictReader(io.StringIO(raw)))
    posts = []
    for i, r in enumerate(rows):
        posts.append({
            "id": str(r.get("id") or i),
            "account": str(r.get("account", "")).strip(),
            "platform": platform_of(r.get("platform")),
            "posted_at": parse_time(r["posted_at"]),
            "views": num(r.get("views")),
            "comments": num(r.get("comments")) or 0,
            "saves": num(r.get("saves")) or 0,
            "pinned": truthy(r.get("pinned")),
            "url": str(r.get("url") or ""),
        })
    return posts


def settle_hours(platform: str) -> float:
    return SETTLE_HOURS.get(platform, DEFAULT_SETTLE_HOURS)


def age_days(p: Dict, now: datetime) -> float:
    return (now - p["posted_at"]).total_seconds() / 86400.0


def is_settled(p: Dict, now: datetime, min_age_days: float) -> bool:
    return (now - p["posted_at"]).total_seconds() / 3600.0 >= max(settle_hours(p["platform"]), min_age_days * 24)


def lane_median(posts: List[Dict], now: datetime, lookback_days: int, min_age_days: float) -> Dict[Tuple[str, str], List[float]]:
    lanes: Dict[Tuple[str, str], List[float]] = {}
    for p in posts:
        if p["views"] and p["views"] > 0 and is_settled(p, now, min_age_days) and age_days(p, now) <= lookback_days:
            lanes.setdefault((p["account"], p["platform"]), []).append(p["views"])
    return lanes


def protected_reason(p: Dict) -> Optional[str]:
    if p["comments"] > 0:
        return "has comments: a conversation started here"
    if p["saves"] > 0:
        return "has saves: someone wanted to keep it"
    if p["pinned"]:
        return "pinned on purpose"
    return None


def prune(posts: List[Dict], now: Optional[datetime] = None, ratio: float = RATIO, floor: float = FLOOR,
          min_lane: int = MIN_LANE, min_age_days: float = MIN_AGE_DAYS, lookback_days: int = LOOKBACK_DAYS,
          max_per_account: int = MAX_PER_ACCOUNT) -> Dict:
    now = now or datetime.now(timezone.utc)
    lanes = lane_median(posts, now, lookback_days, min_age_days)
    candidates, protected, skipped = [], [], {"too_early": 0, "no_read": 0, "no_baseline": 0, "healthy": 0}
    for p in posts:
        if not is_settled(p, now, min_age_days):
            skipped["too_early"] += 1
            continue
        if not p["views"] or p["views"] <= 0:
            skipped["no_read"] += 1
            continue
        peers = lanes.get((p["account"], p["platform"]), [])
        if len(peers) < min_lane:
            skipped["no_baseline"] += 1
            continue
        med = statistics.median(peers)
        multiple = p["views"] / max(med, 1.0)
        if not (p["views"] < ratio * med and p["views"] < floor):
            skipped["healthy"] += 1
            continue
        row = {"id": p["id"], "account": p["account"], "platform": p["platform"], "url": p["url"],
               "views": p["views"], "lane_median": round(med, 1), "multiple": round(multiple, 3),
               "age_days": round(age_days(p, now), 1)}
        why = protected_reason(p)
        if why:
            protected.append({**row, "kept_because": why})
        else:
            candidates.append({**row, "action": "hide or archive (reversible)"})
    candidates.sort(key=lambda r: (r["multiple"], r["views"]))
    per: Dict[Tuple[str, str], int] = {}
    shown, held_back = [], 0
    for c in candidates:
        key = (c["account"], c["platform"])
        if per.get(key, 0) < max_per_account:
            per[key] = per.get(key, 0) + 1
            shown.append(c)
        else:
            held_back += 1
    return {"candidates": shown, "held_back": held_back, "protected": protected, "skipped": skipped,
            "settings": {"ratio": ratio, "floor": floor, "min_lane": min_lane, "min_age_days": min_age_days,
                         "max_per_account": max_per_account}}


def render(rep: Dict) -> str:
    lines = ["Candidates to hide or archive (worst first). Nothing has been changed."]
    if not rep["candidates"]:
        lines.append("  none")
    for c in rep["candidates"]:
        lines.append(f"  {c['account']}/{c['platform']}  {c['id']}  {c['views']:.0f} views vs median {c['lane_median']:.0f} "
                     f"({c['multiple']:.2f}x)  {c['age_days']:.0f}d old  {c['url']}".rstrip())
    if rep["held_back"]:
        lines.append(f"  {rep['held_back']} more held back by the per-account cap")
    if rep["protected"]:
        lines.append(f"Kept, though weak ({len(rep['protected'])}):")
        for p in rep["protected"]:
            lines.append(f"  {p['account']}/{p['platform']}  {p['id']}  {p['kept_because']}")
    s = rep["skipped"]
    lines.append(f"Not judged: {s['too_early']} too early, {s['no_read']} no view read, "
                 f"{s['no_baseline']} lane too small, {s['healthy']} above the bar")
    return "\n".join(lines)


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", help="CSV or JSON of posts, - for stdin")
    ap.add_argument("--now", help="judge as of this ISO time (default: now, UTC)")
    ap.add_argument("--ratio", type=float, default=RATIO, help="views must be under this x the lane median")
    ap.add_argument("--floor", type=float, default=FLOOR, help="and under this many views outright")
    ap.add_argument("--min-lane", type=int, default=MIN_LANE)
    ap.add_argument("--min-age-days", type=float, default=MIN_AGE_DAYS)
    ap.add_argument("--max-per-account", type=int, default=MAX_PER_ACCOUNT)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(list(argv) if argv is not None else None)
    rep = prune(load(args.path), parse_time(args.now) if args.now else None, args.ratio, args.floor,
                args.min_lane, args.min_age_days, max_per_account=args.max_per_account)
    print(json.dumps(rep, indent=2) if args.json else render(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
