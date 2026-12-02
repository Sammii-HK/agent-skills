#!/usr/bin/env python3
"""Catch near-duplicate posts and hooks before publishing, and pick the most distinct variant.

Usage:
    python3 repeat_check.py check draft.txt --history history.txt [--purpose post|hook|topic]
    python3 repeat_check.py pick variants.txt --history history.txt [--purpose post]
    echo "my draft" | python3 repeat_check.py check - --history history.json

History and variant files are either a JSON array of strings, or plain text with one item per
block separated by a line containing only `---`.

Exit status: 0 when clear, 1 when a repeat is found (check) or no variant is clear (pick).
Standard library only.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

ZERO_WIDTH_RE = re.compile("[​‌‍⁠﻿]")
URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
TAG_RE = re.compile(r"(?<!\w)[@#]\w+")
WORD_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset(
    "a an the and or but if so of to in on at by for with from as is are was were be been being "
    "it its this that these those i you we they he she my your our their me us them do does did "
    "have has had not no just very really can will would should could about into than then there "
    "here what when how why who which all any more most some one get got".split()
)


@dataclass(frozen=True)
class Purpose:
    """How to compare two texts for one job, and the score at which they count as a repeat."""
    view: str          # "body" | "hook" | "topic"
    measure: str       # "jaccard" | "smaller"
    threshold: float
    note: str


PURPOSES: Dict[str, Purpose] = {
    # Two whole posts: the higher of word 3-shingle Jaccard (catches copy-paste with edits) and word-set Jaccard
    # (catches a light reword that breaks shingles). 0.8 flags a reword, leaves a new post on the same subject.
    "post": Purpose("body", "jaccard", 0.80, "whole post, max of 3-shingle and word-set Jaccard"),
    # Opening lines: the hook is what the feed shows, so it is held to a tighter rule.
    "hook": Purpose("hook", "jaccard", 0.60, "first line, content words"),
    # Same subject, different words: content-word overlap measured against the shorter text.
    "topic": Purpose("topic", "smaller", 0.50, "content words, overlap of the shorter"),
}
HOOK_SIG_CHARS = 45     # opening signature length: identical signatures are always a repeat
HOOK_SIG_MIN = 12       # shorter signatures ("Hi!", "New post") never count
HOOK_MIN_WORDS = 3      # a first line with fewer content words is never judged on overlap
SHINGLE_N = 3
SHINGLE_MIN_WORDS = 8   # under this many words a post falls back to its word set


def normalise(text: object) -> str:
    """Lower case, accents folded, invisible marks, links and tags removed, words joined by single spaces."""
    t = unicodedata.normalize("NFKD", ZERO_WIDTH_RE.sub("", str(text or "")))
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = TAG_RE.sub(" ", URL_RE.sub(" ", t.lower()))
    return " ".join(WORD_RE.findall(t))


def first_line(text: object) -> str:
    for ln in str(text or "").splitlines():
        if ln.strip():
            return ln.strip()
    return ""


def hook_signature(text: object) -> str:
    """Alphanumerics of the opening, first HOOK_SIG_CHARS characters."""
    return normalise(first_line(text)).replace(" ", "")[:HOOK_SIG_CHARS]


def shingles(words: Sequence[str], n: int = SHINGLE_N) -> Set[str]:
    if len(words) < n:
        return {" ".join(words)} if words else set()
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def content_words(text: object) -> Set[str]:
    return {w for w in normalise(text).split() if w not in STOPWORDS and len(w) > 1}


def features(text: object, view: str) -> Set[str]:
    if view == "hook":
        return content_words(first_line(text))
    if view == "topic":
        return content_words(text)
    words = normalise(text).split()
    return shingles(words) if len(words) >= SHINGLE_MIN_WORDS else set(words)


def jaccard(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def overlap_of_smaller(a: Set[str], b: Set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def similarity(a: object, b: object, purpose: str = "post") -> float:
    p = PURPOSES[purpose]
    if p.view == "hook":
        sa, sb = hook_signature(a), hook_signature(b)
        if len(sa) >= HOOK_SIG_MIN and sa == sb:
            return 1.0
    fa, fb = features(a, p.view), features(b, p.view)
    if p.view == "hook" and min(len(fa), len(fb)) < HOOK_MIN_WORDS:
        return 0.0  # "Hi!" and "New post" are too short to be a repeated hook
    if p.view == "body":
        wa, wb = set(normalise(a).split()), set(normalise(b).split())
        return max(jaccard(fa, fb), jaccard(wa, wb))
    return overlap_of_smaller(fa, fb) if p.measure == "smaller" else jaccard(fa, fb)


@dataclass
class Match:
    index: int
    score: float
    text: str


def closest(text: object, history: Iterable[object], purpose: str = "post") -> Optional[Match]:
    """The most similar history item, or None for an empty history."""
    best: Optional[Match] = None
    for i, prior in enumerate(history):
        s = similarity(text, prior, purpose)
        if best is None or s > best.score:
            best = Match(i, s, str(prior))
    return best


def is_repeat(text: object, history: Iterable[object], purpose: str = "post",
              threshold: Optional[float] = None) -> Optional[Match]:
    """The closest history item when it meets the purpose's threshold, else None."""
    limit = PURPOSES[purpose].threshold if threshold is None else threshold
    m = closest(text, history, purpose)
    return m if m is not None and m.score >= limit else None


def pick_distinct(variants: Sequence[object], history: Sequence[object], purpose: str = "post",
                  threshold: Optional[float] = None) -> Tuple[Optional[int], List[float]]:
    """Index of the variant furthest from everything in history (lowest worst-case score), if it is under the
    threshold; and each variant's worst score. Ties go to the earlier variant, so list your favourite first."""
    limit = PURPOSES[purpose].threshold if threshold is None else threshold
    worst: List[float] = []
    for v in variants:
        m = closest(v, history, purpose)
        worst.append(m.score if m else 0.0)
    if not worst:
        return None, worst
    best = min(range(len(worst)), key=lambda i: (worst[i], i))
    return (best if worst[best] < limit else None), worst


def read_items(path: str) -> List[str]:
    raw = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    stripped = raw.strip()
    if stripped.startswith("["):
        return [str(x) for x in json.loads(stripped) if str(x).strip()]
    return [b.strip() for b in re.split(r"^---\s*$", raw, flags=re.MULTILINE) if b.strip()]


def _short(text: str, n: int = 70) -> str:
    one = " ".join(text.split())
    return one if len(one) <= n else one[: n - 3] + "..."


def main(argv: Optional[Iterable[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "pick"):
        sp = sub.add_parser(name)
        sp.add_argument("path", help="draft (check) or variants file (pick); - for stdin")
        sp.add_argument("--history", required=True, help="recent posts: JSON array or ---separated text")
        sp.add_argument("--purpose", choices=sorted(PURPOSES), default="post")
        sp.add_argument("--threshold", type=float, help="override the purpose's threshold")
    args = ap.parse_args(list(argv) if argv is not None else None)

    history = read_items(args.history)
    p = PURPOSES[args.purpose]
    limit = p.threshold if args.threshold is None else args.threshold

    if args.cmd == "check":
        draft = "\n\n".join(read_items(args.path))
        m = closest(draft, history, args.purpose)
        if m is None:
            print("clear: history is empty")
            return 0
        verdict = "REPEAT" if m.score >= limit else "clear"
        print(f"{verdict}: {args.purpose} score {m.score:.2f} (threshold {limit:.2f}) vs history #{m.index}: "
              f"{_short(m.text)}")
        return 1 if m.score >= limit else 0

    variants = read_items(args.path)
    best, worst = pick_distinct(variants, history, args.purpose, limit)
    for i, s in enumerate(worst):
        mark = "<- pick" if i == best else ("REPEAT" if s >= limit else "")
        print(f"#{i}  worst {s:.2f}  {_short(variants[i], 60)}  {mark}".rstrip())
    if best is None:
        print(f"no variant is under the {args.purpose} threshold {limit:.2f}: rewrite")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
