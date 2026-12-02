---
name: repeat-check
description: Catch near-duplicate social posts, hooks and topics before publishing, and pick the most distinct of several drafted variants. Normalises text (case, accents, links, hashtags, zero-width marks), compares the first line and the full body with word shingles and Jaccard similarity, and applies named thresholds per purpose (post, hook, topic). Use when scheduling or generating posts, captions, threads or newsletter intros against a history of recent ones, when a platform rejects a post as a duplicate, when asked "have I posted this before", "is this too similar", "pick the best variant", or when an automated content pipeline needs a repeat gate.
---

# Repeat check

Audiences and platforms both punish repeats. Followers scroll past a hook they have seen, and several platforms reject or quietly bury a post that matches a recent one. This skill gives an agent one consistent way to measure "too similar" and to choose between variants.

## When to use

- Before booking any post, against the last 30 to 60 days from the same account.
- When a model writes several variants of one post: pick the one furthest from history.
- When a scheduler or API returns a duplicate-content error.
- When planning a calendar, to stop the same topic landing twice in a week.

## How it measures

1. **Normalise.** Lower case, fold accents, strip zero-width characters (sometimes inserted to dodge duplicate filters), links, `@mentions` and `#tags`, then keep only word characters. Two posts that differ only in a link or a tag are the same post.
2. **Pick a view** for the purpose:
   - `post`: the whole text. Score is the higher of word 3-shingle Jaccard and word-set Jaccard. Shingles catch a copy with edits; the word set catches a light reword that breaks the shingles.
   - `hook`: the first non-blank line, content words only. An identical opening signature (first 45 alphanumeric characters) is always a repeat, because the opening is what the feed shows.
   - `topic`: content words of the whole text, scored as overlap of the smaller set, so a short post fully inside a longer one counts.
3. **Compare** to every history item and keep the worst (highest) score.

## Thresholds and why

| Purpose | Threshold | Reason |
|---|---|---|
| `post` | 0.80 | High enough that a new post on a familiar subject passes; low enough that a reworded copy is caught. |
| `hook` | 0.60 | Stricter, because a repeated opening is what readers notice first. Hooks under 3 content words or 12 signature characters are never judged ("Hi!" is not a repeat). |
| `topic` | 0.50 | Advisory. Use it to space subjects across a calendar, not to block a post. |

Pass `--threshold` to override for one run. Change the table in the script, not ad hoc in callers, so every tool in a pipeline agrees on what a repeat is.

## Steps

1. Export recent posts for the same account as a JSON array of strings, or as text blocks separated by a line containing only `---`.
2. Run `check` on the draft. Exit 1 means a repeat: the output names the closest history item and its score.
3. If it is a repeat, rewrite the angle, not the words. Swapping synonyms gets past the number and still bores the reader.
4. With several variants, run `pick`. List your favourite first: ties go to the earlier variant.
5. If `pick` finds nothing under the threshold, write a new variant. Do not raise the threshold to make one pass.

## Run it

```bash
python3 skills/repeat-check/scripts/repeat_check.py check draft.txt --history recent.json
python3 skills/repeat-check/scripts/repeat_check.py check - --history recent.txt --purpose hook < draft.txt
python3 skills/repeat-check/scripts/repeat_check.py pick variants.txt --history recent.json
```

Example:

```
REPEAT: post score 0.93 (threshold 0.80) vs history #0: I deleted half our CSS last week and the page got faster...
```

```
#0  worst 0.91  I deleted half our CSS last week and the page got...  REPEAT
#1  worst 0.04  A fresh take on colour contrast in dark mode.  <- pick
```

In Python: `from repeat_check import is_repeat, pick_distinct, similarity`.

Standard library only. Tests: `python3 -m pytest skills/repeat-check/tests`.

## Rules for the agent

- Compare within one account. Two accounts sharing a post is a cross-post decision, not a repeat.
- Include posts already scheduled ahead, not only published ones. A clash next Tuesday is still a clash.
- Never strip or add invisible characters to get past a check. The normaliser removes them anyway, and it is dishonest.
- Recurring formats (a weekly "what I shipped" opener) will trip the hook check. Exclude that fixed opener before comparing, rather than lowering the threshold for everything.
- Report the score and the matched item when you block something, so a person can judge it.
