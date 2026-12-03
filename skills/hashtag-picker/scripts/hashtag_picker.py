#!/usr/bin/env python3
"""Pick a few post-specific, semi-niche hashtags that rotate, and catch misspelt ones.

Usage:
    python3 hashtag_picker.py pick  --vocab tags.txt --platform instagram --text "post text" \
        --own-brand "studio name,handle" [--history history.json] [--record] [--k 4]
    python3 hashtag_picker.py check --vocab tags.txt --text "caption with #tags" --own-brand "studio name,handle"

Vocabulary file, one tag per line, optional keywords that make the tag relevant to a post:
    # comment
    watercolour: paint, wash, brush
    plantbased: vegan, recipe, kitchen
    sourdough

Rules the picker enforces, and why:
    * a tag the post itself talks about comes first (post-specific, not a fixed set)
    * the rest rotate, least recently used first, so no two posts carry the same set
    * the account's own brand or handle is never a tag: nobody searches it, so it wastes a slot
    * broad mega tags (fyp, viral, love) are refused: too crowded to be found in
    * a per-platform cap, deliberately low
    * `check` catches misspellings: a tag not in the vocabulary but close to one is corrected

Standard library only.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# Conservative caps: more is allowed by the platforms, but fewer reads as more deliberate.
PLATFORM_CAPS: Dict[str, int] = {
    "instagram": 5, "tiktok": 5, "x": 2, "threads": 1, "linkedin": 3, "youtube": 3,
    "bluesky": 3, "facebook": 3, "pinterest": 5,
}
DEFAULT_CAP = 3
BROAD = set("""fyp foryou foryoupage viral trending explore reels shorts love instagood photooftheday follow like
followme instagram tiktok video reel new art life happy beautiful cute fun best""".split())
HISTORY_WINDOW = 8
MAX_SHARE = 0.6
FIX_RATIO = 0.8

TAG_RX = re.compile(r"(?<![\w#&])#([A-Za-z0-9_]+)")


def clean(tag: str) -> str:
    return tag.strip().lstrip("#").lower()


def load_vocab(path: str) -> Dict[str, List[str]]:
    """tag -> keywords. Lines starting # are comments only when followed by a space; '#tag' is also accepted."""
    vocab: Dict[str, List[str]] = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("# "):
                continue
            tag, _, kws = line.partition(":")
            tag = clean(tag)
            if tag:
                vocab[tag] = [k.strip().lower() for k in kws.split(",") if k.strip()]
    return vocab


def own_names(spec: str) -> List[str]:
    """Normalised own-brand strings: 'My Studio, @mystudio' -> ['mystudio'] (spaces, punctuation and case removed)."""
    out = []
    for part in (spec or "").split(","):
        n = re.sub(r"[^a-z0-9]", "", part.lower())
        if n:
            out.append(n)
    return out


def is_own(tag: str, names: Sequence[str]) -> bool:
    t = clean(tag)
    return any(n and (t == n or (len(n) >= 5 and (n in t or t in n and len(t) >= 5))) for n in names)


def relevance(tag: str, kws: Sequence[str], text: str) -> int:
    low = text.lower()
    hits = 0
    if re.search(r"\b" + re.escape(tag) + r"\b", low):
        hits += 2
    for k in kws:
        if re.search(r"\b" + re.escape(k) + r"\b", low):
            hits += 1
    return hits


def usage(history: Sequence[Sequence[str]]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for s in history[-HISTORY_WINDOW:]:
        for t in s:
            counts[clean(t)] = counts.get(clean(t), 0) + 1
    return counts


def last_used(history: Sequence[Sequence[str]]) -> Dict[str, int]:
    """Index of the most recent set each tag appeared in (higher is more recent; absent means never)."""
    pos: Dict[str, int] = {}
    for i, s in enumerate(history):
        for t in s:
            pos[clean(t)] = i
    return pos


def pick(vocab: Dict[str, List[str]], text: str, platform: str, own: Sequence[str] = (),
         history: Sequence[Sequence[str]] = (), k: Optional[int] = None) -> Dict:
    cap = k if k is not None else PLATFORM_CAPS.get(platform.lower(), DEFAULT_CAP)
    refused: List[Dict] = []
    pool: Dict[str, List[str]] = {}
    for tag, kws in vocab.items():
        if tag in BROAD:
            refused.append({"tag": tag, "why": "broad tag: too crowded to be found in"})
        elif is_own(tag, own):
            refused.append({"tag": tag, "why": "own brand or handle: nobody searches it"})
        else:
            pool[tag] = kws

    used = usage(history)
    n_hist = min(len(history), HISTORY_WINDOW)
    seen = last_used(history)
    ok, over = [], []
    for tag in pool:
        if n_hist >= 3 and used.get(tag, 0) / n_hist > MAX_SHARE:
            over.append(tag)
        else:
            ok.append(tag)

    scored = [(relevance(t, pool[t], text), t) for t in ok]
    # relevant first (most relevant first), then least recently used, then alphabetical for determinism
    specific = sorted([x for x in scored if x[0] > 0], key=lambda x: (-x[0], seen.get(x[1], -1), x[1]))
    rotating = sorted([x for x in scored if x[0] == 0], key=lambda x: (seen.get(x[1], -1), x[1]))
    max_specific = max(1, (cap + 1) // 2) if rotating else cap
    chosen = [t for _, t in specific[:max_specific]]
    chosen += [t for _, t in rotating][: cap - len(chosen)]
    if len(chosen) < cap:
        chosen += [t for _, t in specific[max_specific:]][: cap - len(chosen)]

    note = None
    recent = [sorted(clean(t) for t in s) for s in history[-HISTORY_WINDOW:]]
    if sorted(chosen) in recent and len(pool) > len(chosen):
        # identical to a recent set: swap the last rotating tag for the next least recently used one
        spare = [t for _, t in rotating if t not in chosen]
        if spare:
            chosen[-1] = spare[0]
            note = "swapped one tag: the set matched a recent post"
    for t in over:
        refused.append({"tag": t, "why": "already on more than 60% of recent posts"})
    return {"platform": platform, "cap": cap, "tags": chosen, "refused": refused, "note": note,
            "specific": [t for t in chosen if relevance(t, pool.get(t, []), text) > 0]}


def check(vocab: Dict[str, List[str]], text: str, own: Sequence[str]) -> List[Dict]:
    """Findings for every hashtag in the text: ok, fix (close to a known tag), unknown, own or broad."""
    out = []
    known = list(vocab)
    for m in TAG_RX.finditer(text):
        tag = m.group(1).lower()
        if is_own(tag, own):
            out.append({"tag": tag, "status": "own", "hint": "remove: your own name or handle is not a hashtag"})
        elif tag in BROAD:
            out.append({"tag": tag, "status": "broad", "hint": "swap for a semi-niche tag about this post"})
        elif tag in vocab:
            out.append({"tag": tag, "status": "ok"})
        else:
            close = [c for c in difflib.get_close_matches(tag, known, n=1, cutoff=FIX_RATIO) if c[0] == tag[0]]
            if close:
                out.append({"tag": tag, "status": "fix", "suggest": close[0],
                            "hint": f"probably a typo of #{close[0]}"})
            else:
                out.append({"tag": tag, "status": "unknown", "hint": "not in the vocabulary: add it if it is real, else drop it"})
    return out


def load_history(path: Optional[str]) -> List[List[str]]:
    if not path:
        return []
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return [list(s) for s in data if isinstance(s, list)]
    except (OSError, ValueError):
        return []


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("pick", "check"):
        sp = sub.add_parser(name)
        sp.add_argument("--vocab", required=True)
        sp.add_argument("--text", help="post text (default: stdin)")
        sp.add_argument("--own-brand", default="", help="comma list of your own names and handles")
        sp.add_argument("--json", action="store_true")
    pk = sub.choices["pick"]
    pk.add_argument("--platform", default="instagram")
    pk.add_argument("--k", type=int)
    pk.add_argument("--history", help="JSON file: a list of earlier tag lists")
    pk.add_argument("--record", action="store_true", help="append this set to the history file")
    args = ap.parse_args(list(argv) if argv is not None else None)

    text = args.text if args.text is not None else sys.stdin.read()
    vocab = load_vocab(args.vocab)
    own = own_names(args.own_brand)
    if args.cmd == "pick":
        hist = load_history(args.history)
        res = pick(vocab, text, args.platform, own, hist, args.k)
        if args.record and args.history:
            with open(args.history, "w", encoding="utf-8") as fh:
                json.dump(hist + [res["tags"]], fh)
        print(json.dumps(res, indent=2) if args.json else " ".join("#" + t for t in res["tags"]))
        return 0
    findings = check(vocab, text, own)
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            print(f"#{f['tag']}: {f['status']}" + (f"  {f['hint']}" if f.get("hint") else ""))
    return 1 if any(f["status"] != "ok" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
