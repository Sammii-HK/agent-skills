import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT))

import hook_score as hs  # noqa: E402

BODY = ("I sent 40 invoices last quarter and 12 were paid late. Late payers all had one thing in common: "
        "no due date in the subject line. I added the date to every subject line. Payment time halved in a month.")


def test_good_hook_scores_high():
    r = hs.score_hook("Your invoices are late because of one subject line", BODY)
    assert r["score"] >= 55
    assert not r["capped_for_truth"]


def test_warm_up_penalised():
    r = hs.score_hook("So today I want to talk about invoices", BODY)
    assert r["criteria"]["first_three"]["points"] < 10


def test_untrue_hook_is_capped():
    r = hs.score_hook("You will earn 500 more from invoices, says Stripe", BODY)
    assert r["capped_for_truth"] and r["score"] <= hs.TRUTH_CAP
    assert r["verdict"] == "untrue"


def test_numbers_must_appear_in_content():
    ok = hs.score_hook("I sent 40 invoices and 12 were late", BODY)
    bad = hs.score_hook("I sent 400 invoices and 12 were late", BODY)
    assert ok["criteria"]["truth"]["points"] == hs.WEIGHTS["truth"]
    assert bad["criteria"]["truth"]["failed"]


def test_bait_phrase_fails_truth():
    r = hs.score_hook("You won't believe what late invoices do", BODY)
    assert r["criteria"]["truth"]["failed"]


def test_no_content_is_unverified_not_failed():
    r = hs.score_hook("Why your invoices are late")
    t = r["criteria"]["truth"]
    assert not t["failed"] and not t["verified"]
    assert t["points"] == hs.WEIGHTS["truth"] // 2


def test_gap_needs_payoff():
    paid = hs.score_gap("Why are your invoices late?", BODY)
    unrelated = hs.score_gap("Why are cats so smug?", BODY)
    assert paid["points"] > unrelated["points"]


def test_framing_labels():
    assert hs.score_framing("The easy way to get paid")["label"] == "positive"
    assert hs.score_framing("Stop making this invoice mistake")["label"] == "negative"
    assert hs.score_framing("Notes on invoices")["label"] == "neutral"


def test_address_levels():
    assert hs.score_address("Your invoices")["points"] > hs.score_address("My invoices")["points"] > hs.score_address("Invoices")["points"]


def test_rewrites_come_from_the_body():
    for r in hs.rewrites(BODY, 3):
        assert any(r["hook"].lower() in s.lower() or r["source"].lower() in BODY.lower() for s in [BODY])
        assert r["source"] in BODY


def test_rewrite_prefers_concrete_sentence():
    top = hs.rewrites(BODY, 1)[0]
    assert any(ch.isdigit() for ch in top["hook"])


def test_cli_json_and_exit_code(tmp_path):
    f = tmp_path / "post.txt"
    f.write_text(BODY)
    p = subprocess.run([sys.executable, str(SCRIPT / "hook_score.py"), "Welcome back guys", "--content", str(f),
                        "--json", "--min-score", "60"], capture_output=True, text=True)
    assert p.returncode == 1
    data = json.loads(p.stdout)
    assert data["score"] < 60 and "criteria" in data


def test_cli_stdin():
    p = subprocess.run([sys.executable, str(SCRIPT / "hook_score.py")], input="Your inbox is lying to you\nmore",
                       capture_output=True, text=True)
    assert p.returncode == 0 and "score" in p.stdout
