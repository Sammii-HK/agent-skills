#!/usr/bin/env python3
"""Score a hook 0-100 against a six-part rubric and rewrite weak ones from the post's own strongest element.

Usage:
    python3 hook_score.py "Your hook line"
    python3 hook_score.py "Your hook line" --content post.txt --rewrite
    echo "Your hook line" | python3 hook_score.py --body "The full post text" --json

Rubric (100 points):
    first_three   15  the first three words earn the scroll (no warm-up, no filler)
    framing       10  a clear positive or negative stance, not a shrug
    address       15  speaks to one person ("you", or a specific "I")
    specificity   20  a number, a named thing or an everyday detail, not vague abstractions
    gap           15  an open loop that the content actually closes
    truth         25  everything the hook claims appears in the content

A hook that fails the truth check is capped at 25, whatever else it scores: a hook that
over-promises is worse than a dull one. Without --content or --body the truth and gap checks
cannot be proven, so they score half and say so.

Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Dict, Iterable, List, Optional

WEIGHTS = {"first_three": 15, "framing": 10, "address": 15, "specificity": 20, "gap": 15, "truth": 25}
TRUTH_CAP = 25

WARM_UPS = {
    "so", "hey", "hi", "hello", "welcome", "today", "okay", "ok", "well", "just", "um", "basically",
    "guys", "honestly", "literally", "in", "this", "here", "here's", "heres", "let", "let's", "lets",
}
WARM_UP_PHRASES = ("in this video", "in this post", "welcome back", "hey guys", "let me tell", "i want to talk",
                   "i wanted to share", "i'm excited", "here are some", "here is a")
POSITIVE = set("""love best easy gentle free win wins growth healing strong proud hope kind warm good great perfect
finally worth fun clarity calm joy better faster simple safe""".split())
NEGATIVE = set("""worst mistake mistakes wrong hate fear stuck drain ruin cost fail failed lie lies quit tired broken
pain never stop problem warning avoid lose losing regret mess hard bad""".split())
VAGUE = re.compile(r"\b(?:things|stuff|something|journey|amazing|incredible|game.?changer|secret|hack|"
                   r"everything|nobody|everyone|life.?changing|powerful)\b", re.I)
BAIT = re.compile(r"\b(?:you won'?t believe|shocking|insane|mind.?blowing|changed my life|"
                  r"doctors hate|one weird|number \d+ will)\b", re.I)
GAP_RX = re.compile(r"\b(?:why|how|what happens|the reason|here's what|turns out|until|but then|the truth|"
                    r"nobody tells|what i learned|the one thing)\b|\?\s*$|:\s*$|\.\.\.\s*$", re.I)
YOU_RX = re.compile(r"\b(?:you|your|you're|you've|you'll|yours)\b", re.I)
I_RX = re.compile(r"\b(?:i|i'm|i've|i'd|my|me)\b", re.I)
NUM_RX = re.compile(r"\d")
EVERYDAY_RX = re.compile(r"\b(?:inbox|phone|coffee|tea|bed|meeting|boss|desk|kitchen|train|bus|alarm|invoice|"
                         r"email|emails|subject line|commute|sunday|monday|friday|3am|deadline|calendar)\b", re.I)
STOP = set("""a an the and or but of to in on for with at by from is are was were be been it its this that these those
you your i my me we our they their he she as not no do does did have has had will would can could should so if
then than too very just about into over after before when what why how who which there here""".split())


def words(text: str) -> List[str]:
    return re.findall(r"[A-Za-z0-9']+", text)


def first_line(text: str) -> str:
    for line in text.strip().splitlines():
        if line.strip():
            return line.strip()
    return ""


def content_terms(text: str) -> set:
    return {w.lower() for w in words(text) if w.lower() not in STOP and len(w) > 2}


def proper_nouns(hook: str) -> List[str]:
    """Capitalised words that are not the first word of the hook or a stock pronoun."""
    toks = words(hook)
    return [w for i, w in enumerate(toks) if i > 0 and w[0].isupper() and w not in ("I", "I'm", "I've", "I'd")]


def score_first_three(hook: str) -> Dict:
    toks = [w.lower() for w in words(hook)]
    low = hook.lower()
    first3 = " ".join(toks[:3])
    pts, notes = WEIGHTS["first_three"], []
    if any(low.startswith(p) for p in WARM_UP_PHRASES) or (toks and toks[0] in WARM_UPS):
        pts -= 8
        notes.append(f"opens with warm-up ('{first3}'): start on the point")
    if len(toks) < 3:
        pts -= 5
        notes.append("fewer than three words: nothing to hold on to yet")
    if not any(NUM_RX.search(t) for t in toks[:3]) and not any(t in ("you", "your", "i", "my", "stop", "never") for t in toks[:3]) \
            and not any(w[0].isupper() for w in words(hook)[:3]):
        pts -= 3
        notes.append("first three words have no number, person or named thing")
    if len(toks) > 16:
        pts -= 4
        notes.append(f"{len(toks)} words: long hooks get cut off on screen")
    if not notes:
        notes.append(f"'{first3}' gets to the point")
    return {"points": max(pts, 0), "max": WEIGHTS["first_three"], "notes": notes}


def score_framing(hook: str) -> Dict:
    toks = [w.lower() for w in words(hook)]
    pos = sum(t in POSITIVE for t in toks)
    neg = sum(t in NEGATIVE for t in toks)
    if pos > neg:
        label, pts, note = "positive", 10, "positive framing: a promise of something gained"
    elif neg > pos:
        label, pts, note = "negative", 10, "negative framing: loss or warning. Fine, but the content must be as honest as it sounds"
    elif pos:
        label, pts, note = "mixed", 7, "mixed framing: pick one direction"
    else:
        label, pts, note = "neutral", 4, "neutral framing: no stance, nothing at stake"
    return {"points": pts, "max": WEIGHTS["framing"], "label": label, "notes": [note]}


def score_address(hook: str) -> Dict:
    you, me = bool(YOU_RX.search(hook)), bool(I_RX.search(hook))
    if you:
        return {"points": 15, "max": 15, "notes": ["speaks to one person directly"]}
    if me:
        return {"points": 9, "max": 15, "notes": ["first person only: it is about you, not yet about them. Add what the reader gets"]}
    return {"points": 3, "max": 15, "notes": ["no person in it: reads as a headline, not a message to someone"]}


def score_specificity(hook: str) -> Dict:
    pts, notes = 0, []
    if NUM_RX.search(hook):
        pts += 8
        notes.append("has a number")
    if proper_nouns(hook):
        pts += 6
        notes.append("names a specific thing")
    if EVERYDAY_RX.search(hook):
        pts += 6
        notes.append("uses an everyday detail")
    if pts == 0:
        pts = 4
        notes.append("nothing concrete: add a number, a name or a real moment")
    if VAGUE.search(hook):
        pts = max(pts - 6, 0)
        notes.append("vague word found (" + VAGUE.search(hook).group(0) + "): swap for the real thing")
    return {"points": min(pts, WEIGHTS["specificity"]), "max": WEIGHTS["specificity"], "notes": notes}


def hook_claims(hook: str) -> List[str]:
    """The checkable bits of a hook: numbers and capitalised names."""
    claims = re.findall(r"\d[\d,.]*%?", hook)
    claims += [w for w in proper_nouns(hook)]
    return claims


def score_truth(hook: str, body: Optional[str]) -> Dict:
    mx = WEIGHTS["truth"]
    if not body or not body.strip():
        return {"points": mx // 2, "max": mx, "verified": False, "failed": False,
                "notes": ["no content supplied: truth cannot be proven (half marks). Re-run with --content"]}
    body_l = body.lower()
    missing = [c for c in hook_claims(hook) if c.lower().rstrip("%") not in body_l]
    notes = []
    if BAIT.search(hook):
        missing.append(BAIT.search(hook).group(0))
        notes.append("bait phrase: promises more than any post can honestly pay")
    if missing:
        notes.append("hook claims not found in the content: " + ", ".join(sorted(set(missing))))
        return {"points": 0, "max": mx, "verified": True, "failed": True, "notes": notes}
    return {"points": mx, "max": mx, "verified": True, "failed": False, "notes": ["every number and name in the hook appears in the content"]}


def score_gap(hook: str, body: Optional[str]) -> Dict:
    mx = WEIGHTS["gap"]
    has_gap = bool(GAP_RX.search(hook))
    if not has_gap:
        return {"points": 4, "max": mx, "notes": ["no open loop: the hook says everything, so there is no reason to read on"]}
    if not body or not body.strip():
        return {"points": mx // 2, "max": mx, "notes": ["open loop found, but without content it cannot be shown to pay off"]}
    hook_terms = content_terms(hook)
    overlap = hook_terms & content_terms(body)
    body_sentences = [s for s in re.split(r"(?<=[.!?])\s+|\n+", body.strip()) if s.strip()]
    if len(body_sentences) < 2 or len(overlap) < 1:
        return {"points": 3, "max": mx, "notes": ["open loop, but the content does not return to its subject: this is bait"]}
    return {"points": mx, "max": mx, "notes": ["open loop that the content answers"]}


def score_hook(hook: str, body: Optional[str] = None) -> Dict:
    hook = hook.strip()
    parts = {
        "first_three": score_first_three(hook),
        "framing": score_framing(hook),
        "address": score_address(hook),
        "specificity": score_specificity(hook),
        "gap": score_gap(hook, body),
        "truth": score_truth(hook, body),
    }
    total = sum(p["points"] for p in parts.values())
    capped = False
    if parts["truth"]["failed"]:
        total, capped = min(total, TRUTH_CAP), True
    verdict = "ship" if total >= 70 else "rewrite" if total >= 40 else "weak"
    if capped:
        verdict = "untrue"
    return {"hook": hook, "score": total, "verdict": verdict, "capped_for_truth": capped,
            "words": len(words(hook)), "criteria": parts}


def sentence_strength(s: str) -> int:
    n = len(words(s))
    pts = 0
    pts += 3 if NUM_RX.search(s) else 0
    pts += 2 if proper_nouns(s) else 0
    pts += 1 if YOU_RX.search(s) else 0
    pts += 2 if 4 <= n <= 14 else (-1 if n > 20 else 0)
    pts += 1 if re.search(r"\b(?:but|instead|not|never|only)\b", s, re.I) else 0
    pts -= 2 if VAGUE.search(s) else 0
    pts -= 2 if words(s) and words(s)[0].lower() in WARM_UPS else 0
    return pts


def trim(s: str, limit: int = 14) -> str:
    toks = s.strip().rstrip(".!").split()
    return " ".join(toks[:limit])


def rewrites(body: str, n: int = 3) -> List[Dict]:
    """Candidates built only from sentences that already exist in the body, so they are true by construction."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", body.strip()) if len(words(s)) >= 3]
    ranked = sorted(sentences, key=lambda s: -sentence_strength(s))
    out, seen = [], set()
    for s in ranked:
        cand = trim(s)
        key = cand.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append({"hook": cand, "source": s, "strength": sentence_strength(s), "score": score_hook(cand, body)["score"]})
        if len(out) >= n:
            break
    return sorted(out, key=lambda r: -r["score"])


def render(result: Dict, suggestions: Optional[List[Dict]]) -> str:
    lines = [f"score {result['score']}/100  ({result['verdict']})  {result['hook']!r}"]
    for name, part in result["criteria"].items():
        lines.append(f"  {name:<12} {part['points']:>2}/{part['max']:<2}  " + "; ".join(part["notes"]))
    if result["capped_for_truth"]:
        lines.append(f"  capped at {TRUTH_CAP}: the hook is not true to the content")
    if suggestions:
        lines.append("rewrites from the post's own strongest lines:")
        for s in suggestions:
            lines.append(f"  {s['score']:>3}  {s['hook']}")
    return "\n".join(lines)


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hook", nargs="?", help="the hook text (default: first line of stdin)")
    ap.add_argument("--content", help="file holding the post the hook introduces")
    ap.add_argument("--body", help="the post text inline")
    ap.add_argument("--rewrite", action="store_true", help="suggest rewrites from the content")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-score", type=int, help="exit 1 when the score is below this")
    args = ap.parse_args(list(argv) if argv is not None else None)

    hook = args.hook if args.hook is not None else first_line(sys.stdin.read())
    body = args.body
    if args.content:
        with open(args.content, encoding="utf-8") as fh:
            body = fh.read()
    result = score_hook(hook, body)
    suggestions = rewrites(body) if (args.rewrite and body) else None
    if args.json:
        print(json.dumps({**result, "rewrites": suggestions}, indent=2))
    else:
        print(render(result, suggestions))
    if args.min_score is not None and result["score"] < args.min_score:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
