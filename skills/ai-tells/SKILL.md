---
name: ai-tells
description: Lint and fix copy for the tells that make text read as machine-written or broken before it ships, including unfilled template placeholders ([NAME], {first_name}, {{ x }}, TODO, £XX), model chatter ("Certainly!", "As an AI", "Let me know if", "Here's a revised version"), leaked scaffolding labels ("Hook:", "Caption:", "(42 words)"), lines cut off mid-clause, em and en dashes, stock AI phrases ("delve", "tapestry"), and optional UK or US spelling checks. Use when reviewing or generating social posts, captions, emails, landing copy, release notes or any LLM output that a person will read, when asked to "check this copy", "does this sound like AI", "de-AI this", "proofread the post", or as a gate before publishing generated text.
---

# AI tells

A fast, deterministic check for the mistakes that make generated copy look generated, or plainly broken. It never rewrites wording. It finds problems with line numbers and fixes only the mechanical ones.

## When to use

- Before publishing or scheduling any text that came out of a model or a template.
- When someone asks whether copy "sounds like AI" or wants it cleaned up.
- As a pre-commit or CI step over a folder of drafts.
- After filling a template, to prove every slot was filled.

## Steps

1. Run the script on the draft (file or stdin).
2. Exit 0 means clean. Exit 1 prints each finding as `line: [rule] 'match'  hint`.
3. Run with `--fix` to replace dashes and curly quotes automatically.
4. Fix everything else by rewriting the sentence yourself. Do not delete a placeholder and leave the sentence hollow: fill it with the real value or cut the sentence.
5. Run again until it exits 0.

## What it catches, and why

| Rule | Examples | Why it matters |
|---|---|---|
| `placeholder` | `[NAME]`, `{city}`, `{{ link }}`, `<your goal>`, `TODO`, `£XX`, `XX%`, `[object Object]`, `NaN`, "your undefined plan" | One unfilled slot tells the reader nobody looked. It is the most damaging tell because it is unambiguous. |
| `chatter` | "Certainly!", "As an AI", "I hope this helps", "Let me know if", "Here's a revised version" | The model was talking to the person who prompted it, not to the reader. It only appears when output was pasted without reading. |
| `scaffolding` | "Hook:", "Caption:", "CTA:", "ALL CAPS LABEL:", "(42 words)", "Word count:" | Prompt structure leaked into the output. Readers see the template behind the post. Normal prefixes such as PSA, FYI, TIL, NOTE are allowed. |
| `truncated` | a line ending on "the", "and", "my", a comma, or "what you" | Output length limits stop text mid-clause. A half sentence reads as broken, not as style. Lines ending on a link, hashtags and list items are skipped. |
| `dash` | em dash, en dash | The em dash is the most recognised marker of generated prose. Commas, colons and full stops read as human and are clearer. |
| `overused` | "delve", "tapestry", "testament to", "seamless", "game-changer", "in today's fast-paced" | Stock phrases models reach for. One is a smell, three is a giveaway. Swap for the plain word. |
| `spelling` | with `--spelling uk`: color, favorite, organize. With `--spelling us`: colour, favourite, organise | Mixed spelling reads careless. Pick the variety the audience expects and hold it. Off by default. |

Code is ignored: fenced blocks and inline code are blanked first, so `{id}` in a route or `// TODO` in a snippet never counts.

## What `--fix` does

Only changes with one correct answer:

- A number range written with an en dash becomes a hyphen: `3-5`.
- A dash used as a pause becomes `, `. A dash at the end of a line becomes a full stop. A dash used as a bullet is removed.
- Curly quotes become straight quotes.

It never touches wording, spelling or placeholders, because those need judgement. After fixing it re-lints and exits 1 if anything is left.

Read the result after `--fix`: a comma is right most of the time, but sometimes the sentence wants a colon or a full stop. Adjust by hand when it does.

## Run it

```bash
python3 skills/ai-tells/scripts/ai_tells.py draft.txt
cat draft.txt | python3 skills/ai-tells/scripts/ai_tells.py --spelling uk
python3 skills/ai-tells/scripts/ai_tells.py --fix draft.txt      # rewrites the file
cat draft.txt | python3 skills/ai-tells/scripts/ai_tells.py --fix > clean.txt
```

Example output:

```
1: [chatter] 'Certainly!'  the model talking to the prompt, not the reader
3: [placeholder] '[PRODUCT]'  unfilled template slot
4: [dash] 'em dash'  use a comma, colon or full stop (--fix does this)
3 finding(s)
```

Standard library only, Python 3.9 or newer. Tests: `python3 -m pytest skills/ai-tells/tests`.

## Rules for the agent

- Treat any `placeholder` or `chatter` finding as a blocker. Do not publish until it is gone.
- Do not "fix" a finding by rephrasing it into a different tell (for example swapping an em dash for " - " with spaces, which reads the same).
- When generating copy, run this on your own output before showing it. It is cheaper than a reader noticing.
- The overused list is short on purpose. Do not pad it: a long banned list makes writing stilted, and these few carry most of the signal.
- If a finding is a false positive in context (a real product called "Realm"), say so and leave it. The script is a lint, not a judge.
