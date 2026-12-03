import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT))

import hashtag_picker as hp  # noqa: E402

VOCAB_TEXT = """# comment line
watercolour: paint, wash, brush
sourdough: loaf, starter
plantbased: vegan, recipe
ceramics: clay, kiln
bookbinding: stitch, signature
studiolife
linocut: print, block
fyp
brightstudio
"""


def vocab(tmp_path):
    f = tmp_path / "v.txt"
    f.write_text(VOCAB_TEXT)
    return hp.load_vocab(str(f))


def test_load_vocab_keywords_and_comments(tmp_path):
    v = vocab(tmp_path)
    assert "comment" not in v and v["watercolour"] == ["paint", "wash", "brush"]


def test_post_specific_tag_comes_first(tmp_path):
    r = hp.pick(vocab(tmp_path), "Testing a new wash with my brush", "instagram")
    assert r["tags"][0] == "watercolour"


def test_cap_per_platform(tmp_path):
    v = vocab(tmp_path)
    assert len(hp.pick(v, "x", "threads")["tags"]) == 1
    assert len(hp.pick(v, "x", "x")["tags"]) == 2
    assert len(hp.pick(v, "x", "instagram")["tags"]) <= 5


def test_own_brand_and_broad_never_returned(tmp_path):
    r = hp.pick(vocab(tmp_path), "bright studio day", "instagram", own=hp.own_names("Bright Studio, @brightstudio"), k=8)
    assert "brightstudio" not in r["tags"] and "fyp" not in r["tags"]
    whys = {x["tag"]: x["why"] for x in r["refused"]}
    assert "own brand" in whys["brightstudio"] and "broad" in whys["fyp"]


def test_rotation_prefers_least_recently_used(tmp_path):
    v = vocab(tmp_path)
    first = hp.pick(v, "nothing relevant here", "instagram", k=3)["tags"]
    second = hp.pick(v, "nothing relevant here", "instagram", history=[first], k=3)["tags"]
    assert not set(first) & set(second)


def test_never_identical_to_recent_set(tmp_path):
    v = vocab(tmp_path)
    history = []
    for _ in range(6):
        tags = hp.pick(v, "nothing relevant here", "instagram", history=history, k=2)["tags"]
        assert sorted(tags) not in [sorted(h) for h in history[-hp.HISTORY_WINDOW:]]
        history.append(tags)


def test_overused_tag_dropped(tmp_path):
    v = vocab(tmp_path)
    history = [["watercolour", "ceramics"]] * 5
    r = hp.pick(v, "wash and brush paint", "instagram", history=history, k=3)
    assert "watercolour" not in r["tags"]
    assert any(x["tag"] == "watercolour" for x in r["refused"])


def test_check_fixes_misspelling(tmp_path):
    v = vocab(tmp_path)
    res = {f["tag"]: f for f in hp.check(v, "loaf #sourdogh #watercolour #zzzz #fyp #brightstudio", hp.own_names("Bright Studio"))}
    assert res["sourdogh"]["status"] == "fix" and res["sourdogh"]["suggest"] == "sourdough"
    assert res["watercolour"]["status"] == "ok"
    assert res["zzzz"]["status"] == "unknown"
    assert res["fyp"]["status"] == "broad"
    assert res["brightstudio"]["status"] == "own"


def test_is_own_handles_spaces_and_case():
    names = hp.own_names("Clay & Co, @clayandco")
    assert hp.is_own("ClayAndCo", names) and not hp.is_own("ceramics", names)


def test_deterministic(tmp_path):
    v = vocab(tmp_path)
    a = hp.pick(v, "kiln and clay", "tiktok", history=[["linocut"]])
    b = hp.pick(v, "kiln and clay", "tiktok", history=[["linocut"]])
    assert a == b


def test_cli_record_and_check_exit(tmp_path):
    vf = tmp_path / "v.txt"
    vf.write_text(VOCAB_TEXT)
    hist = tmp_path / "h.json"
    p = subprocess.run([sys.executable, str(SCRIPT / "hashtag_picker.py"), "pick", "--vocab", str(vf), "--text",
                        "clay in the kiln", "--platform", "tiktok", "--history", str(hist), "--record"],
                       capture_output=True, text=True)
    assert p.returncode == 0 and p.stdout.startswith("#")
    assert len(json.loads(hist.read_text())) == 1
    bad = subprocess.run([sys.executable, str(SCRIPT / "hashtag_picker.py"), "check", "--vocab", str(vf), "--text",
                          "hello #sourdogh"], capture_output=True, text=True)
    assert bad.returncode == 1 and "sourdough" in bad.stdout
