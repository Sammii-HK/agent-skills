---
name: hashtag-picker
description: Choose a few post-specific, semi-niche hashtags that rotate between posts, never use the account's own brand or handle as a tag, respect each platform's tag cap, and catch misspelt tags against a vocabulary file. Use when asked to "add hashtags", "pick tags for this post", "which hashtags should I use", "why are my posts limited", "the same tags are on every post", "check the hashtags for typos", or before publishing any caption, reel, video or thread that carries hashtags.
---

# Hashtag picker

A fixed set of tags on every post gets treated as a template, and a tag nobody searches is a wasted slot. Tags should come from what the post is actually about, sit in the middle of the range (not tiny, not crowded) and rotate.

## When to use

- Writing or reviewing the tags for a post.
- A set of recent posts all carry the same tags.
- A caption has a hashtag that might be misspelt or invented.
- Setting up a tag vocabulary for a new account.

## Steps

1. Keep a vocabulary file per account: real tags, each with keywords that make it relevant. One line each: `tag: keyword, keyword`.
2. Run `pick` with the post text, the platform, your own brand names and a history file.
3. Use the tags it returns. The ones that match the post come first; the rest rotate.
4. Add `--record` so the set joins the history and the next post gets different ones.
5. Before publishing a caption written by hand or by a model, run `check` on it and fix anything it flags.

## Rules, and why

- **A few tags, per platform.** Defaults are deliberately low: Instagram 5, TikTok 5, X 2, Threads 1, LinkedIn 3, YouTube 3, Bluesky 3, Facebook 3, Pinterest 5. Platforms allow more, but a short, relevant set reads as deliberate and a long one as spam.
- **Specific before generic.** A tag the post names itself comes first, because that is what a searcher is looking for.
- **Rotate.** The least recently used tags come next. The picker never repeats a recent set, and drops a tag already on more than 60 percent of recent posts.
- **Never your own name.** The account's brand, product or handle as a tag is searched by nobody. It spends a slot on no reach. Pass every name and handle to `--own-brand`.
- **No mega tags.** Words like fyp, viral or love are too crowded to be found in. A built-in list refuses them.
- **Spelling matters.** A tag one letter off ("#sourdogh") links to nothing. `check` compares unknown tags to the vocabulary and suggests the near match when it is clearly a typo.

## Rules for the agent

- Never invent a tag that is not in the vocabulary file. Propose it for the file instead, with a keyword, and let a person approve it.
- Do not put tags in the middle of a sentence unless the platform reads better that way: trailing tags are the default.
- Do not pad to the cap. Fewer good tags beat more weak ones.
- If the vocabulary has no tag relevant to the post, say so. Do not force an irrelevant one for the sake of the slot.
- Recompute from the history file each time: do not remember sets in conversation.

## Run it

```bash
python3 skills/hashtag-picker/scripts/hashtag_picker.py pick --vocab tags.txt --platform instagram \
  --text "Trying a new wash with the brush" --own-brand "My Studio,@mystudio" --history history.json --record
python3 skills/hashtag-picker/scripts/hashtag_picker.py check --vocab tags.txt --own-brand "My Studio,@mystudio" \
  --text "New loaf #sourdogh #fyp #mystudio"
```

Example `check` output (exit code 1 when anything is not ok):

```
#sourdogh: fix  probably a typo of #sourdough
#fyp: broad  swap for a semi-niche tag about this post
#mystudio: own  remove: your own name or handle is not a hashtag
```

`pick` prints the tags, or `--json` for the refused tags and reasons. The history file is a JSON list of earlier tag lists. Standard library only, Python 3.9 or newer. Tests: `python3 -m pytest skills/hashtag-picker/tests`.
