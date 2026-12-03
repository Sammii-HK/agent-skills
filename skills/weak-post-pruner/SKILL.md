---
name: weak-post-pruner
description: Find settled posts far below an account's own median that drag a profile down, and list conservative candidates to hide or archive, never to delete. Skips anything with comments or saves, pinned posts, posts that are too young, and posts with no real view read. Use when asked to "clean up my profile", "which old posts should I hide", "find my worst posts", "tidy the grid", "archive the flops", "audit low performing posts", or when a profile looks weaker than its best work. Advice only: it never acts on an account.
---

# Weak post pruner

A profile is judged by what a visitor sees first. A handful of posts that nobody watched can make a good account look quiet. This skill lists them, carefully, and leaves the decision to a person.

## When to use

- A periodic tidy of an account, a few posts at a time.
- Before a launch, press mention or collaboration, when the profile will get extra eyes.
- You have a table of posts with views and want the few worth hiding.

## Steps

1. Export posts with account, platform, posted_at, views, comments and saves (CSV or JSON). Add `pinned` and `url` if you have them.
2. Run the script. Start with the defaults.
3. Open each candidate. Check it is still weak and still unloved, then hide or archive it yourself in the platform. Both are reversible.
4. Re-run in a few weeks. Do not clear a long list in one sitting: a profile that suddenly loses dozens of posts looks odd.

## What counts as a candidate

All of these must hold:

- **Old enough.** Older than the platform's settle window and at least 14 days. A young post's views are still climbing.
- **A real read.** Blank or zero views are a missing figure, not a flop. They are skipped.
- **Far below its own lane.** Under 20 percent of the median for that account and platform, and also under an absolute floor (default 50 views). Both, so a quiet post on a very busy account is not caught by ratio alone.
- **A lane with a baseline.** At least 10 settled, read posts in that account and platform, so the median means something.

## What it never lists

A post with any comment or any save is kept and reported separately, as is a pinned post. Someone engaged with it. Deleting that breaks a conversation or a collection. The script also never recommends deletion: its only action is "hide or archive (reversible)".

## Rules for the agent

- Never call an API to hide, archive or delete. Produce the list and stop.
- Never recommend deleting. If the user asks to delete, point out the hide or archive route first and note deletion cannot be undone.
- Do not loosen the thresholds to make the list longer. A short list of clear cases is the point.
- Judge each platform against its own median: reach differs by an order of magnitude between them.
- Do not hide a post because it is weak if it is the only one on a topic, a launch or a milestone the owner cares about. Ask.
- Report the kept-though-weak posts too, so the owner sees what was deliberately left.

## Run it

```bash
python3 skills/weak-post-pruner/scripts/weak_post_pruner.py posts.csv
python3 skills/weak-post-pruner/scripts/weak_post_pruner.py posts.json --ratio 0.15 --floor 30 --json
python3 skills/weak-post-pruner/scripts/weak_post_pruner.py posts.csv --max-per-account 3
```

Example output:

```
Candidates to hide or archive (worst first). Nothing has been changed.
  studio/instagram  w3  6 views vs median 400 (0.02x)  30d old
Kept, though weak (1):
  studio/instagram  c1  has comments: a conversation started here
Not judged: 2 too early, 1 no view read, 0 lane too small, 12 above the bar
```

Options: `--ratio`, `--floor`, `--min-lane`, `--min-age-days`, `--max-per-account` (default 5, worst first) and `--now` to judge as of a given time. Standard library only, Python 3.9 or newer. Tests: `python3 -m pytest skills/weak-post-pruner/tests`.
