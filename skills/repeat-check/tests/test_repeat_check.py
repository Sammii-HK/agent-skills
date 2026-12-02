import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import repeat_check as rc  # noqa: E402

HISTORY = [
    "I deleted half our CSS last week and the page got faster. Nobody noticed the missing rules, "
    "which tells you how many of them were doing nothing.",
    "Three things I check before any component ships: keyboard focus, reduced motion, and what it "
    "looks like with no data at all.",
]


def test_normalise_strips_noise():
    assert rc.normalise("Hello​, WORLD! https://x.y/z #tag @you") == "hello world"
    assert rc.normalise("Café") == "cafe"


def test_light_reword_is_a_repeat():
    reword = ("I deleted half of our CSS last week and the page got faster. Nobody noticed the missing rules, "
              "which tells you how many of them were doing nothing at all.")
    m = rc.is_repeat(reword, HISTORY, "post")
    assert m is not None and m.index == 0


def test_new_post_on_same_subject_is_clear():
    fresh = "Our stylesheet had grown for four years. This week I measured which selectors ever matched."
    assert rc.is_repeat(fresh, HISTORY, "post") is None


def test_same_hook_different_body():
    a = "Three things I check before any component ships:\nfocus, motion, empty states."
    b = "Three things I check before any component ships!\nnaming, tests, docs."
    assert rc.similarity(a, b, "hook") == 1.0
    assert rc.similarity("Hi!\nbody one", "Hi!\nbody two", "hook") < 1.0  # too short to count


def test_topic_overlap():
    a = "Reduced motion settings and keyboard focus for components"
    b = "Keyboard focus and reduced motion: a components checklist with examples and notes"
    assert rc.similarity(a, b, "topic") >= rc.PURPOSES["topic"].threshold


def test_pick_distinct_prefers_furthest_variant():
    variants = [HISTORY[0] + " Really.", "A totally different idea about spacing scales in design systems."]
    best, worst = rc.pick_distinct(variants, HISTORY)
    assert best == 1
    assert worst[0] > worst[1]


def test_pick_returns_none_when_all_repeat():
    best, _ = rc.pick_distinct([HISTORY[0], HISTORY[1]], HISTORY)
    assert best is None


def test_cli(tmp_path, capsys):
    hist = tmp_path / "history.json"
    hist.write_text(json.dumps(HISTORY))
    draft = tmp_path / "draft.txt"
    draft.write_text(HISTORY[1])
    assert rc.main(["check", str(draft), "--history", str(hist)]) == 1
    assert "REPEAT" in capsys.readouterr().out
    draft.write_text("Something new about grid layouts and container queries in practice.")
    assert rc.main(["check", str(draft), "--history", str(hist)]) == 0
    variants = tmp_path / "variants.txt"
    variants.write_text(HISTORY[0] + "\n---\nA fresh take on colour contrast in dark mode.\n")
    assert rc.main(["pick", str(variants), "--history", str(hist)]) == 0
    assert "#1" in capsys.readouterr().out
