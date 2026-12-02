import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import median_verdict as mv  # noqa: E402

NOW = datetime(2026, 3, 1, 12, tzinfo=timezone.utc)


def post(views, hours_ago, platform="instagram", account="studio", pid=""):
    return mv.Post(account, platform, NOW - timedelta(hours=hours_ago), views, pid)


def lane(n=10, views=100, platform="instagram", account="studio"):
    return [post(views, 100 + i, platform, account, f"base{i}") for i in range(n)]


def verdict_of(posts, pid):
    return next(v for v in mv.judge(posts, NOW) if v.id == pid).verdict


def test_bands():
    for views, expected in ((350, "breakout"), (250, "strong"), (100, "normal"), (40, "weak")):
        posts = lane() + [post(views, 80, pid="p")]
        assert verdict_of(posts, "p") == expected, views


def test_zero_before_settle_is_not_a_flop():
    posts = lane() + [post(0, 5, pid="p")]
    assert verdict_of(posts, "p") == "too_early"


def test_zero_after_settle_is_a_missing_read():
    posts = lane() + [post(0, 100, pid="p")]
    assert verdict_of(posts, "p") == "no_read"
    posts = lane() + [post(None, 100, pid="q")]
    assert verdict_of(posts, "q") == "no_read"


def test_settle_window_is_per_platform():
    # 30 hours: settled on Threads (18h), not on TikTok (72h) or Pinterest (9 days)
    posts = lane(platform="threads") + lane(platform="tiktok") + lane(platform="pinterest", views=100)
    posts += [post(100, 30, "threads", pid="t"), post(100, 30, "tiktok", pid="k"), post(100, 30, "pinterest", pid="n")]
    assert verdict_of(posts, "t") == "normal"
    assert verdict_of(posts, "k") == "too_early"
    assert verdict_of(posts, "n") == "too_early"


def test_lanes_are_separate():
    # a big account's median must not make a small account look weak
    posts = lane(views=10000, account="big") + lane(views=50, account="small") + [post(120, 80, account="small", pid="p")]
    assert verdict_of(posts, "p") == "strong"


def test_breakout_floor():
    posts = lane(views=4) + [post(20, 80, pid="p")]
    assert verdict_of(posts, "p") == "strong"  # 5x, but 20 views is under the floor


def test_no_baseline_with_thin_lane():
    posts = lane(n=3) + [post(500, 80, pid="p")]
    assert verdict_of(posts, "p") == "no_baseline"


def test_unsettled_and_unread_posts_do_not_move_the_median():
    posts = lane() + [post(0, 100, pid=f"z{i}") for i in range(20)] + [post(5000, 2, pid=f"f{i}") for i in range(20)]
    posts.append(post(250, 80, pid="p"))
    assert verdict_of(posts, "p") == "strong"


def test_cli_csv(tmp_path, capsys):
    rows = ["account,platform,posted_at,views,id"]
    for i in range(10):
        rows.append(f"studio,Twitter,{(NOW - timedelta(days=3 + i)).isoformat()},200,b{i}")
    rows.append(f"studio,twitter,{(NOW - timedelta(days=2)).isoformat()},700,hit")
    f = tmp_path / "posts.csv"
    f.write_text("\n".join(rows))
    assert mv.main([str(f), "--now", NOW.isoformat(), "--json"]) == 0
    out = json.loads(capsys.readouterr().out)
    hit = next(r for r in out if r["id"] == "hit")
    assert hit["verdict"] == "breakout" and hit["platform"] == "x" and hit["multiple"] == 3.5
