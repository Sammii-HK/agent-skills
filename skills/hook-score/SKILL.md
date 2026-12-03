---
name: hook-score
description: Score a social, video or email hook from 0 to 100 against a six-part rubric (first three words, positive vs negative framing, personal address, specificity, a curiosity gap the content truly pays off, and truthfulness to what follows) and rewrite weak hooks from the post's own strongest real element. Use when asked to "score this hook", "is this opening good", "why is this getting ignored", "improve the first line", "check my video's first three seconds", "rate this subject line", or before publishing any caption, thread opener, carousel cover, video opening line or email subject. Catches clickbait that the content cannot back up.
---

# Hook score

The hook is the only part most people see. This skill scores it with a fixed rubric, says exactly what is costing points, and rewrites from material that already exists in the post, so a better hook is never a bigger promise.

## When to use

- Reviewing a hook before it ships: caption first line, video opening text, carousel cover, thread opener, subject line.
- A post performed below the account's usual level and the opening is the suspect.
- Choosing between several hook variants for the same post.
- Generating hooks: run the script on your own drafts before showing them.

## Steps

1. Get the hook (the first line a reader sees) and the content it introduces.
2. Run the script with both. Without the content it can only half-check truth and the gap.
3. Read the per-criterion notes. Fix the lowest-scoring criteria first, not the easiest.
4. Run with `--rewrite` to get candidates lifted from the post's own sentences.
5. Re-score the candidate you choose. Ship at 70 or above, rewrite between 40 and 69, start again below 40.
6. If the verdict is `untrue`, do not publish that hook whatever else it scores. Change the hook or change the post.

## The rubric

| Criterion | Points | What earns them |
|---|---|---|
| First three words | 15 | Starts on the point. Warm-ups ("So today", "Hey guys", "In this video") cost points; so does a hook too short to hold anything or too long to fit on screen. |
| Framing | 10 | A clear stance. Positive (something gained) and negative (a loss or warning) both score; neutral and mixed score less. |
| Personal address | 15 | "You" scores most. First person alone scores partway: it is about the writer, not yet the reader. |
| Specificity | 20 | A number, a named thing, an everyday detail. Vague words ("things", "journey", "amazing") cost points. |
| Curiosity gap | 15 | An open loop (a question, "why", a colon) that the content returns to and closes. A gap with no payoff is bait. |
| Truth | 25 | Every number and name in the hook appears in the content, and no bait phrases. |

A failed truth check caps the whole score at 25. A hook that over-promises is worse than a dull one, because the reader leaves and learns not to trust the next one.

## Rewriting

`--rewrite` ranks the post's own sentences by strength (numbers, named things, contrast, direct address, a length that fits on screen) and trims the best to a hook. Because every candidate is lifted from the content, it is true by construction. Pick the strongest real element; do not invent a bigger claim.

Candidates are raw material. Often the best move is to take the candidate and add "you" or a stake by hand, then re-score.

## Rules for the agent

- Never raise a score by adding a claim the post does not make. Raise it by moving the post's best fact to the front.
- Negative framing is fine when it is true. Do not soften an honest warning into a shrug to gain framing points.
- A question hook only counts if the post answers that question.
- The score is a lint, not a verdict on the writing. A low score on a deliberately quiet, personal hook is a prompt to look again, not an order.
- Do not copy another account's hook. Score and rewrite your own.
- Keep UK or US spelling consistent with the rest of the post, and use no em or en dashes in the result.

## Run it

```bash
python3 skills/hook-score/scripts/hook_score.py "Your invoices are late because of one subject line" --content post.txt
python3 skills/hook-score/scripts/hook_score.py "Welcome back guys" --content post.txt --rewrite
echo "Your hook" | python3 skills/hook-score/scripts/hook_score.py --body "The full post text" --json
python3 skills/hook-score/scripts/hook_score.py "Your hook" --content post.txt --min-score 70   # exit 1 below 70
```

Example output:

```
score 69/100  (rewrite)  'Your invoices are late because of one subject line'
  first_three  15/15  'your invoices are' gets to the point
  framing       4/10  neutral framing: no stance, nothing at stake
  address      15/15  speaks to one person directly
  specificity   6/20  uses an everyday detail
  gap           4/15  no open loop: the hook says everything, so there is no reason to read on
  truth        25/25  every number and name in the hook appears in the content
rewrites from the post's own strongest lines:
   65  I sent 40 invoices last quarter and 12 were paid late
```

Standard library only, Python 3.9 or newer. Tests: `python3 -m pytest skills/hook-score/tests`.
