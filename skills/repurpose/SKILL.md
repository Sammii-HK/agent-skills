---
name: repurpose
description: >
  Repurpose any content (URL, article, tweet, brain dump) into platform-specific versions
  and schedule them across your social accounts.
  Triggers on "/repurpose", "repurpose this", "turn this into posts", "repurpose content",
  "make posts from this", or any request to adapt existing content for multiple platforms.
user_invocable: true
---

# Repurpose Content

Take any content and generate platform-native versions for all your channels.

**Input:** A URL, pasted text, file path, post ID, or reference to a recent post.

---

## Step 1: Get the source content

The user may provide:
- A **URL**: use WebFetch to extract the content
- **Pasted text**: use directly
- A **file path**: read the file
- A **post ID**: look it up via your scheduler/CMS
- A **reference to a recent post**, find it in your scheduler

Extract the core content, key points, and any data or numbers mentioned.

## Step 2: Determine target formats

If the user specified targets, use those. Otherwise, suggest based on source type:

**From an article:**
- X thread (key insights)
- LinkedIn post (founder/professional framing)
- Instagram carousel slides
- TikTok/Reel script (if visual or educational)

**From a tweet or thread:**
- LinkedIn post (expanded, first-person narrative)
- Instagram caption (if a visual angle exists)
- Blog post outline (if there is enough substance)

**From a video script:**
- X thread (key takeaways)
- Blog post
- Carousel slides

**From a brain dump:**
- Tweet (quick take)
- Thread (if there are multiple distinct points)
- Article outline (if deep enough)

Present the suggested formats and ask which ones to create. Or the user can say "all".

## Step 3: Generate platform versions

For each selected format, write a platform-native version:

**X thread:** Key insights as a multi-slide thread. Each slide max 280 chars. Hook in slide 1.

**LinkedIn post:** Founder or engineer framing. First person, personal narrative angle. Lead with the lesson, not just the facts. End with a question to drive comments.

**Instagram carousel:** 6-10 slides. Each slide has one point. Punchy, visual-friendly text.

**Instagram caption:** Hook in first line. No links in the body. Hashtags in the first comment.

**TikTok or Reel script:** 30-90 seconds. Hook in the first 3 seconds. Conversational, direct-to-camera energy.

## Step 4: Score each version

Evaluate each piece against platform best practices. Note any that feel weak and rewrite them before presenting.

## Step 5: Present for approval

Show each version with its platform and content:

```
--- X Thread ---
1/ [slide 1]
2/ [slide 2]
...

--- LinkedIn ---
[post text]

--- Instagram Carousel ---
Slide 1: [text]
Slide 2: [text]
...
```

Ask: "Which ones to schedule? (all / pick by number / edit first)"

## Step 6: Schedule

For each approved version, schedule it using your social scheduling tool.

Stagger posting times: do not post the same content to all platforms at the same time. Space them 2-4 hours apart or across different days.

For X content: always add a first comment with extra context or the link.
For Instagram: put hashtags in the first comment, not the main caption.
For LinkedIn: links are fine in the body.

## Step 7: Report

Show:
- Each platform version created
- Scheduled times
- Total pieces of content generated from one source

---

## Rules

- Each platform version must feel native to that platform, not copy-pasted
- UK English always
- Never use em dashes or sparkle emoji
- No links in Instagram or Threads body
- X: no links in tweet body, put in first comment
- LinkedIn: links are fine in the body
- Never post the exact same text to multiple platforms
- Never schedule or publish without user approval
