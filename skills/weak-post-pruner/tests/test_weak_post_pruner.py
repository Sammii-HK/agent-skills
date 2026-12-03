import csv
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT))

import weak_post_pruner as wp  # noqa: E402

NOW = datetime(2030, 6, 1, 12, tzinfo=timezone.utc)


def post(pid, views, days=30, platform="instagram", account="studio", comments=0, saves=0, pinned=False):
    return {"id": pid, "account": account, "platform": platform, "posted_at": NOW - timedelta(days=days),
            "views": views, "comments": comments, "saves": saves, "pinned": pinned, "url": ""}


def lane(n=12, views=400, **kw):
    return [post(f"b{i}", views, days=20 + i, **kw) for i in range(n)]


def ids(rep):
    return [c["id"] for c in rep["candidates"]]


def test_far_below_median_is_candidate():
    rep = wp.prune(lane() + [post("weak", 7)], NOW)
    assert ids(rep) == ["weak"]
    assert "reversible" in rep["candidates"][0]["action"]


def test_middling_post_is_not():
    rep = wp.prune(lane() + [post("meh", 150)], NOW)
    assert ids(rep) == []


def test_needs_both_ratio_and_floor():
    # below 20% of a huge median but above the absolute floor: leave it
    rep = wp.prune(lane(views=5000) + [post("quiet", 300)], NOW)
    assert ids(rep) == []


def test_comments_saves_and_pins_are_protected():
    posts = lane() + [post("c", 5, comments=1), post("s", 5, saves=2), post("p", 5, pinned=True), post("plain", 5)]
    rep = wp.prune(posts, NOW)
    assert ids(rep) == ["plain"]
    assert {p["id"] for p in rep["protected"]} == {"c", "s", "p"}


def test_young_posts_are_never_judged():
    rep = wp.prune(lane() + [post("new", 2, days=3)], NOW)
    assert ids(rep) == [] and rep["skipped"]["too_early"] == 1


def test_zero_or_blank_views_are_missing_reads():
    rep = wp.prune(lane() + [post("zero", 0), post("blank", None)], NOW)
    assert ids(rep) == [] and rep["skipped"]["no_read"] == 2


def test_small_lane_has_no_baseline():
    rep = wp.prune(lane(n=4) + [post("weak", 5)], NOW)
    assert ids(rep) == [] and rep["skipped"]["no_baseline"] >= 1


def test_lanes_are_separate():
    posts = lane(platform="instagram", views=400) + lane(platform="tiktok", views=10) + [post("t", 5, platform="tiktok")]
    # 5 views against a tiktok median of 10 is half the median: fine
    assert ids(wp.prune(posts, NOW)) == []


def test_worst_first_and_cap_per_account():
    weak = [post(f"w{i}", 1 + i) for i in range(8)]
    rep = wp.prune(lane() + weak, NOW, max_per_account=3)
    assert ids(rep) == ["w0", "w1", "w2"] and rep["held_back"] == 5


def test_never_says_delete():
    rep = wp.prune(lane() + [post("weak", 7)], NOW)
    text = wp.render(rep) + json.dumps(rep, default=str)
    assert "delete" not in text.lower().replace("nothing recommends deletion", "")


def test_cli_reads_csv_and_json(tmp_path):
    rows = [{"account": "studio", "platform": "IG", "posted_at": (NOW - timedelta(days=20 + i)).isoformat(),
             "views": 400, "comments": 0, "saves": 0} for i in range(12)]
    rows.append({"account": "studio", "platform": "ig", "posted_at": (NOW - timedelta(days=30)).isoformat(),
                 "views": 6, "comments": 0, "saves": 0, "id": "weak"})
    c = tmp_path / "p.csv"
    with open(c, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys() | {"id"})
        w.writeheader()
        w.writerows(rows)
    j = tmp_path / "p.json"
    j.write_text(json.dumps(rows))
    for f in (c, j):
        p = subprocess.run([sys.executable, str(SCRIPT / "weak_post_pruner.py"), str(f), "--now", NOW.isoformat(), "--json"],
                           capture_output=True, text=True)
        assert p.returncode == 0
        assert [x["id"] for x in json.loads(p.stdout)["candidates"]] == ["weak"]
