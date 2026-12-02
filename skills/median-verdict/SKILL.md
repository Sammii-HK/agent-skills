---
name: median-verdict
description: Judge whether a social post did well by comparing its views only against the same account and platform's own median, and only after views have settled (per-platform settle windows, for example 18 hours on Threads, 3 days on TikTok, 9 days on Pinterest). Labels each post breakout (3x), strong (2x), normal, weak (under 0.5x), too_early, no_read or no_baseline, and never calls a 0 a flop. Use when reading social analytics, deciding what content "worked", reporting weekly performance, choosing what to remake or repeat, comparing formats, or when asked "did this post do well", "which posts broke out", "why is this one at 0".
---

# Median verdict

Raw view counts lie. 2,000 views is a flop for one account and a record for another, and a post read two hours after publishing has not finished counting. This skill judges each post the only fair way: against its own lane, once the numbers have stopped moving.

A lane is one account on one platform. Your Instagram and your TikTok are separate lanes; so are two accounts on the same platform.

## When to use

- Any time someone asks whether a post did well, or which posts "worked".
- Before a weekly or monthly performance summary.
- Before deciding to repeat, remake or drop a format.
- When an analytics export shows zeros and someone is about to panic.

## Steps

1. Export posts as CSV or JSON with `account`, `platform`, `posted_at` (ISO 8601) and `views`. Optional: `id`, `text`.
2. Run the script. Pass `--now` when replaying an old export so ages are computed as of that time.
3. Read the verdict column. Only `breakout`, `strong`, `normal` and `weak` are judgements. The other three mean "no judgement yet", and should be reported as such.
4. When summarising, lead with breakouts and their multiple ("3.4x this lane's median"), not raw views.

## The rules, and why

- **Same account, same platform.** Audiences, algorithms and view definitions differ per platform, and follower counts differ per account. A cross-lane comparison measures the lane, not the post.
- **Median, not mean.** One viral post drags the mean up for months and makes every normal post look weak. The median ignores outliers in both directions.
- **The post is judged against the other posts.** Its own number is left out of its baseline, so a breakout does not raise its own bar.
- **Wait for the settle window.** Early reads undercount. Each platform settles at its own pace:

  | Platform | Settle | Why |
  |---|---|---|
  | Threads | 18 h | most reach arrives in the first day |
  | X, Bluesky | 24 h | fast feeds |
  | Instagram, Facebook | 48 h | |
  | TikTok, YouTube | 72 h | recommendation can pick a post up on day two or three |
  | LinkedIn | 72 h | slow feed, analytics often read weekly |
  | Pinterest | 9 days | pins commonly show near zero for a week, then ramp |
  | anything else | 48 h | |

- **A 0 is a missing read, not a flop.** Before settling it is `too_early`. After settling, 0 or blank views is `no_read`: usually the analytics import failed or the platform has not returned the field. Zeros are excluded from the median too, otherwise one broken import halves every lane's baseline.
- **Bands:** 3x or more is a breakout, 2x strong, under 0.5x weak, the rest normal. These are wide on purpose: a 1.3x post is noise, not a lesson.
- **Breakout floor of 50 views.** 3x a median of 4 views is 12 views. That is chance. Below the floor the best a post can be is `strong`.
- **Minimum lane size of 8 settled posts.** A median of three posts is not a baseline. Below it the verdict is `no_baseline`.

All of these are constants at the top of the script, with `--min-posts` and `--breakout-floor` flags for one-off runs.

## Run it

```bash
python3 skills/median-verdict/scripts/median_verdict.py posts.csv
python3 skills/median-verdict/scripts/median_verdict.py posts.json --now 2026-03-01T12:00:00Z --json
```

```
id         account        platform     age_h     views   median      x  verdict
p41        studio         tiktok        96.0      3400     1000   3.40  breakout
p42        studio         tiktok        30.0         0                   too_early
p43        studio         instagram    120.0         0                   no_read
```

Platform names are normalised (`Twitter` becomes `x`). Standard library only. Tests: `python3 -m pytest skills/median-verdict/tests`.

## Rules for the agent

- Never describe an unsettled or unread post as underperforming. Say "too early to judge" or "no view data yet".
- Never compare lanes by raw views in a summary. Compare multiples.
- Do not draw a lesson from one breakout. Look for a feature shared by several posts above 2x in the same lane before calling it a pattern.
- If most of a lane is `no_read`, the problem is the data pipeline, not the content. Say that first.
