#!/usr/bin/env python3
"""Lint copy for the things that make text read as machine-written or broken.

Usage:
    python3 ai_tells.py draft.txt
    cat draft.txt | python3 ai_tells.py
    python3 ai_tells.py --spelling uk draft.txt
    python3 ai_tells.py --fix draft.txt        # rewrites the file in place
    cat draft.txt | python3 ai_tells.py --fix  # prints the fixed text to stdout

Exit status: 0 when clean, 1 when anything is found (after fixing, if --fix).
Standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from typing import Iterable, List

EM_DASH = "\u2014"
EN_DASH = "\u2013"

# ---------------------------------------------------------------- placeholders
# Common HTML element names, so "<div>" or "<br>" in copy is never read as a slot.
_HTML = (
    "a abbr b br blockquote code div em h1 h2 h3 h4 h5 h6 hr i img li ol p pre "
    "small span strong sub sup table td th tr u ul"
).split()
_HTML_ALT = "|".join(sorted(_HTML, key=len, reverse=True))

PLACEHOLDER_RE = re.compile(
    r"\[[A-Z][A-Z _]{1,24}\](?![(\[:])"           # [NAME], [PRODUCT NAME] (not a markdown link)
    r"|\{[a-z_][a-z0-9_ ]{1,30}\}"                 # {name}, {first_name}
    r"|\{\{\s*[A-Za-z_][\w. ]{0,30}\}\}"           # {{ user.name }}
    r"|[\[<{(]\s*(?:insert|placeholder|todo|tbd)\b"  # [insert link], <placeholder>
    rf"|<(?!(?:{_HTML_ALT})>)[a-z][a-z'_-]+(?:[ ][a-z'_-]+){{0,7}}>"  # <your city>, not <p> or 1 < 2
    r"|\blorem\s+ipsum\b",
    re.IGNORECASE,
)
# Case sensitive on purpose: lower-case "xx" is a sign-off, not a blank.
SLOT_WORD_RE = re.compile(
    r"\b(?:TODO|TBD|FIXME|TKTK)\b"
    r"|(?:[£$€#]\s?)X{2,}\b"           # £XX, #XX
    r"|\bX{2,}(?=\s?%)"                # XX%
    r"|\bX{2,}[/:.]X{2,}\b"            # XX/XX, XX:XX
    r"|\bX{2,}(?:th|st|nd|rd)\b"       # the XXth
)
# A value the template engine failed to fill.
VALUE_LEAK_RE = re.compile(
    r"\[object Object\]|(?<![\w`])NaN(?![\w`'])"
    r"|(?i:\b(?:your|my|the)\s+)(?:undefined|null)\b"
    r"|^\s*(?:undefined|null)\s*$"
)

# ---------------------------------------------------------------- model chatter
CHATTER_RE = re.compile(
    r"^\s*(?:certainly|sure|absolutely|of course|great question)\s*[!,.]"
    r"|\bas an ai\b|\bas a language model\b|\bas of my (?:last|knowledge) (?:update|cutoff)\b"
    r"|\blet me know if\b|\bi hope this helps\b|\bfeel free to (?:ask|reach out|let me know)\b"
    r"|\bi(?:'d| would) be (?:happy|glad) to\b"
    r"|^\s*here(?:'s| is) (?:a|an|the|another|your|my)\b[^\n]{0,60}:\s*$"
    r"|\bhere(?:'s| is) (?:a|the|your) (?:revised|rewritten|updated|shorter|longer|final) "
    r"(?:version|draft|post|caption)\b"
    r"|\bi (?:cannot|can't|am unable to) (?:write|create|complete|help with)\b"
    r"|\byou(?:'re| are) (?:absolutely )?right\b",
    re.IGNORECASE,
)

# ---------------------------------------------------------------- scaffolding labels
SECTION_LABEL_RE = re.compile(
    r"^\s*[*_>#\-]*\s*(?:the\s+)?(?:hook|caption|cta|call to action|post|body|script|voiceover|"
    r"opener|opening line|on[- ]?screen(?: text)?|hashtags|output|response|assistant|"
    r"final(?: post| caption| version)?|alt text|subject line)\s*\**\s*:(?:\s|$)",
    re.IGNORECASE,
)
CAPS_LABEL_RE = re.compile(r"^\s*[*_>#\-]*\s*([A-Z]{3,})\s*\**:")
HUMAN_LABELS = {"PSA", "FYI", "TIL", "ICYMI", "UPDATE", "NEW", "NOTE", "EDIT"}
WORD_COUNT_RE = re.compile(
    r"\(\s*(?:word|character|char)\s+count"
    r"|^\s*(?:word|character|char) count\s*:"
    r"|\(\s*\d{1,4}\s+(?:words|characters|chars)\s*\)",
    re.IGNORECASE,
)

# ---------------------------------------------------------------- truncation
_TERMINAL = set(".!?:;\"')]*\u2026\u201d\u2019")
_DANGLING_WORDS = {
    "a", "an", "the", "my", "your", "our", "their", "his", "her", "its",
    "and", "or", "but", "nor", "because", "if", "while", "although", "though",
    "unless", "until", "whether", "than", "with", "of", "to",
}
_DANGLING_CLAUSE_RE = re.compile(
    r"\b(?:what|that|which|who|where|when|how|why|whether|because|if|than)\s+"
    r"(?:i|you|we|they|he|she|it|someone|people)\s*$",
    re.IGNORECASE,
)
_HASHTAG_LINE_RE = re.compile(r"^(?:\s*#\w[\w-]*\s*)+$")
_NON_PROSE_RE = re.compile(r"^\s*(?:[-*]\s|\d+[.)]\s|https?://|@\w|www\.|#{1,6}\s)")
_URL_RE = re.compile(r"\b(?:https?://|www\.)\S+", re.IGNORECASE)

# ---------------------------------------------------------------- overused words
OVERUSED = [
    "delve", "delves", "delving", "tapestry", "testament to", "realm", "embark",
    "unleash", "unlock the", "elevate your", "game-changer", "game changer",
    "seamless", "seamlessly", "in today's fast-paced", "ever-evolving",
    "navigate the complexities", "it's worth noting", "a myriad of", "bustling",
    "vibrant tapestry", "pivotal", "harness the power", "look no further",
]
OVERUSED_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(w) for w in sorted(OVERUSED, key=len, reverse=True)) + r")\b",
    re.IGNORECASE,
)

# ---------------------------------------------------------------- spelling
_PAIRS = [
    ("color", "colour"), ("colors", "colours"), ("colored", "coloured"), ("colorful", "colourful"),
    ("favorite", "favourite"), ("favorites", "favourites"), ("favor", "favour"),
    ("behavior", "behaviour"), ("behaviors", "behaviours"), ("honor", "honour"),
    ("labor", "labour"), ("neighbor", "neighbour"), ("flavor", "flavour"), ("humor", "humour"),
    ("center", "centre"), ("centers", "centres"), ("theater", "theatre"),
    ("defense", "defence"), ("offense", "offence"), ("catalog", "catalogue"),
    ("gray", "grey"), ("traveled", "travelled"), ("traveling", "travelling"),
    ("canceled", "cancelled"), ("canceling", "cancelling"), ("modeling", "modelling"),
    ("jewelry", "jewellery"), ("mom", "mum"), ("aluminum", "aluminium"),
    ("analyze", "analyse"), ("analyzed", "analysed"), ("analyzing", "analysing"),
]
_IZE_STEMS = ["organ", "real", "recogn", "apolog", "optim", "custom", "priorit",
              "summar", "minim", "maxim", "emphas", "visual", "standard", "normal"]
for _stem in _IZE_STEMS:
    for _us, _uk in (("ize", "ise"), ("izes", "ises"), ("ized", "ised"), ("izing", "ising"),
                     ("ization", "isation"), ("izations", "isations")):
        _PAIRS.append((_stem + _us, _stem + _uk))
US_TO_UK = dict(_PAIRS)
UK_TO_US = {uk: us for us, uk in _PAIRS}
_WORD_RE = re.compile(r"[A-Za-z]+")


@dataclass
class Finding:
    line: int
    rule: str
    text: str
    hint: str

    def __str__(self) -> str:
        return f"{self.line}: [{self.rule}] {self.text!r}  {self.hint}"


def blank_code(text: str) -> str:
    """Blank out fenced and inline code, keeping line numbers, so a {route} in code is not a placeholder."""
    def fence(m: re.Match) -> str:
        return "\n" * m.group(0).count("\n")
    text = re.sub(r"```.*?(?:```|\Z)", fence, text, flags=re.DOTALL)
    return re.sub(r"`[^`\n]+`", lambda m: " " * len(m.group(0)), text)


def _truncated(line: str) -> bool:
    s = line.strip()
    if not s or _HASHTAG_LINE_RE.match(s) or _NON_PROSE_RE.match(s):
        return False
    prose = _URL_RE.sub("", s).strip()
    words = re.findall(r"[A-Za-z']+", prose)
    if len(words) < 3 or not prose or prose[-1] in _TERMINAL:
        return False
    urls = _URL_RE.findall(s)
    if urls and s.endswith(urls[-1]):
        return False  # a line that ends on a link is finished
    last = words[-1].lower().strip("'")
    return bool(_DANGLING_CLAUSE_RE.search(prose) or prose[-1] in ",(-/&" or last in _DANGLING_WORDS)


def lint(text: str, spelling: str | None = None) -> List[Finding]:
    """Every finding in `text`, in line order. `spelling` is "uk" (flag US forms), "us" (flag UK forms) or None."""
    out: List[Finding] = []
    lines = blank_code(text).splitlines()
    for i, line in enumerate(lines, 1):
        for rx, rule, hint in (
            (PLACEHOLDER_RE, "placeholder", "unfilled template slot"),
            (SLOT_WORD_RE, "placeholder", "editor marker or XX blank left in"),
            (VALUE_LEAK_RE, "placeholder", "a value the template failed to fill"),
            (CHATTER_RE, "chatter", "the model talking to the prompt, not the reader"),
            (WORD_COUNT_RE, "scaffolding", "word or character count left in"),
            (OVERUSED_RE, "overused", "stock phrase that reads as generated"),
        ):
            for m in rx.finditer(line):
                out.append(Finding(i, rule, m.group(0).strip(), hint))
        m = SECTION_LABEL_RE.match(line)
        if m:
            out.append(Finding(i, "scaffolding", m.group(0).strip(), "prompt section label leaked into copy"))
        else:
            m = CAPS_LABEL_RE.match(line)
            if m and m.group(1) not in HUMAN_LABELS:
                out.append(Finding(i, "scaffolding", m.group(0).strip(), "all-caps label leaked into copy"))
        for ch, name in ((EM_DASH, "em dash"), (EN_DASH, "en dash")):
            if ch in line:
                out.append(Finding(i, "dash", name, "use a comma, colon or full stop (--fix does this)"))
        if _truncated(line):
            out.append(Finding(i, "truncated", line.strip()[-40:], "line stops mid-clause"))
        if spelling in ("uk", "us"):
            table = US_TO_UK if spelling == "uk" else UK_TO_US
            for w in _WORD_RE.findall(line):
                swap = table.get(w.lower())
                if swap:
                    out.append(Finding(i, "spelling", w, f"{spelling.upper()} spelling: {swap}"))
    return out


_NUM_RANGE_RE = re.compile(rf"(\d)\s*{EN_DASH}\s*(\d)")


def fix(text: str) -> str:
    """Safe mechanical fixes only: dashes and curly quotes. Wording is never changed."""
    text = _NUM_RANGE_RE.sub(r"\1-\2", text)                      # 3\u20135 -> 3-5
    text = re.sub(rf"\s*[{EM_DASH}{EN_DASH}]\s*$", ".", text, flags=re.MULTILINE)  # dash at line end
    text = re.sub(rf"^\s*[{EM_DASH}{EN_DASH}]\s*", "", text, flags=re.MULTILINE)   # dash as a bullet
    text = re.sub(rf"\s*[{EM_DASH}{EN_DASH}]\s*", ", ", text)     # dash as a pause
    text = re.sub(r",\s*,", ",", text)
    for curly, straight in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'), ("\u201d", '"')):
        text = text.replace(curly, straight)
    return text


def main(argv: Iterable[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", help="file to check (default: stdin)")
    ap.add_argument("--fix", action="store_true", help="apply dash and quote fixes")
    ap.add_argument("--spelling", choices=("uk", "us"), help="flag spellings from the other variety")
    args = ap.parse_args(list(argv) if argv is not None else None)

    if args.path and args.path != "-":
        with open(args.path, encoding="utf-8") as fh:
            text = fh.read()
    else:
        text = sys.stdin.read()

    if args.fix:
        text = fix(text)
        if args.path and args.path != "-":
            with open(args.path, "w", encoding="utf-8") as fh:
                fh.write(text)
        else:
            sys.stdout.write(text)

    findings = lint(text, args.spelling)
    report = sys.stderr if args.fix and not args.path else sys.stdout
    for f in findings:
        print(f, file=report)
    if findings:
        print(f"{len(findings)} finding(s)", file=report)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
