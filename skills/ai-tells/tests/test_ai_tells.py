import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import ai_tells  # noqa: E402

EM = chr(0x2014)  # em dash
EN = chr(0x2013)  # en dash


def rules(text, **kw):
    return [f.rule for f in ai_tells.lint(text, **kw)]


def test_clean_copy_passes():
    text = "I rebuilt the settings page this week.\nIt loads in half the time now."
    assert ai_tells.lint(text) == []


def test_placeholders_are_caught():
    for text in ("Thanks for joining, [NAME].", "Hi {first_name}, welcome.", "Book at {{ link }} today.",
                 "Price is £XX per month.", "TODO add the stat here.", "Your <favourite colour> matters.",
                 "Your undefined plan is ready."):
        assert "placeholder" in rules(text), text


def test_markdown_links_and_html_are_not_placeholders():
    assert "placeholder" not in rules("See [DOCS](https://example.com) for more.")
    assert "placeholder" not in rules("Wrap it in <p> and you are done.")
    assert "placeholder" not in rules("If 1 < 2 and 3 > 2 the test passes.")


def test_code_is_ignored():
    assert ai_tells.lint("Call the route with `{id}` set.\n```\n// TODO later\n```\nDone.") == []


def test_model_chatter():
    for text in ("Certainly! Here is your post.", "As an AI, I think this works.",
                 "Let me know if you want changes.", "Here's a revised version of the caption."):
        assert "chatter" in rules(text), text


def test_scaffolding_labels():
    assert "scaffolding" in rules("Hook: you are doing this wrong.")
    assert "scaffolding" in rules("CAPTION: three tips for faster builds.")
    assert "scaffolding" in rules("Short and sharp. (42 words)")
    assert "scaffolding" not in rules("PSA: the build is green again.")


def test_truncated_lines():
    assert "truncated" in rules("This is the one thing that changed my")
    assert "truncated" in rules("Here is what I learned when we")
    assert "truncated" not in rules("Read the full write-up at https://example.com/post")
    assert "truncated" not in rules("#design #webdev")


def test_dashes_found_and_fixed():
    text = f"It works {EM} mostly.\nPages 3{EN}5 cover it."
    assert rules(text).count("dash") == 2
    fixed = ai_tells.fix(text)
    assert EM not in fixed and EN not in fixed
    assert "It works, mostly." in fixed
    assert "3-5" in fixed


def test_fix_straightens_quotes():
    assert ai_tells.fix("“It’s fine”") == "\"It's fine\""


def test_overused_words():
    assert "overused" in rules("Let's delve into the details.")


def test_spelling_option():
    assert "spelling" in rules("My favorite color is grey.", spelling="uk")
    assert "spelling" not in rules("My favourite colour is grey.", spelling="uk")
    assert "spelling" in rules("We organise the colour palette.", spelling="us")
    assert "spelling" not in rules("My favorite color.")


def test_cli_exit_codes(tmp_path, monkeypatch, capsys):
    clean = tmp_path / "clean.txt"
    clean.write_text("A short, finished sentence.\n")
    assert ai_tells.main([str(clean)]) == 0
    dirty = tmp_path / "dirty.txt"
    dirty.write_text(f"Fast {EM} really fast.\n")
    assert ai_tells.main([str(dirty)]) == 1
    assert ai_tells.main(["--fix", str(dirty)]) == 0
    assert dirty.read_text() == "Fast, really fast.\n"
    monkeypatch.setattr(sys, "stdin", io.StringIO("Hi [NAME]."))
    assert ai_tells.main([]) == 1
    assert "placeholder" in capsys.readouterr().out
