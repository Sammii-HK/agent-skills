---
name: engage
description: >
  Review unread social media engagement across all platforms, generate reply suggestions,
  identify posts that are performing well, and suggest follow-up content.
  Triggers on "/engage", "check engagement", "review comments", "reply to mentions",
  "social engagement", "check replies", or any request to manage social media interactions.
user_invocable: true
---

# Engage

Review unread social engagement, generate reply suggestions, and surface follow-up content opportunities.

**Optional input:** A specific platform or time range to focus on.

---

## Step 1: Pull engagement data

Call these tools in parallel using your social scheduler's MCP (names vary by tool; these are the typical four):

- `list_engagement` with `status: "unread"`, all unread comments, mentions, replies
- `get_engagement_stats`: response rates, volume, breakdown by platform
- `get_post_velocity` (hours: 48), posts outperforming baseline right now
- `get_performance_insights`: learned patterns (best hooks, lengths, topics)

## Step 2: Triage unread engagement

Group unread items by priority:

**High priority** (respond first):
- Direct questions about your work or products
- Comments from accounts with large followings
- Mentions in threads with high engagement
- Negative sentiment that needs addressing

**Medium priority:**
- Supportive comments that deserve acknowledgment
- Relevant replies on Build in Public content
- Mentions in community threads

**Low priority:**
- Generic "great post" comments
- Bot-like engagement
- Spam

Present high and medium priority items to the user.

## Step 3: Generate reply suggestions

For each high and medium priority item, generate a reply suggestion:
- Match the tone of the platform (X is casual, LinkedIn is professional)
- Match the context of the original post
- Keep replies brief and genuine

Present each item as:

```
[platform] @handle replied to your post "[post preview]":
"[their comment]"

Suggested reply: "[suggestion]"

[approve / edit / skip]
```

## Step 4: Send approved replies

For each approved reply, send it via your scheduler's reply tool.

Track how many replies were sent.

## Step 5: Analyse what is hot

From `get_post_velocity` results, identify posts outperforming baseline.

For each hot post, suggest a follow-up:
- What made it perform well (topic, format, timing, hook)
- A follow-up angle that builds on the momentum
- Whether to reply to your own post or create a new related post

Present as:

```
Hot post: "[content preview]", [X]x above baseline

Why it is working: [analysis]
Follow-up idea: [suggestion]

[create follow-up / reply to original / skip]
```

## Step 6: Summary

Report:
- Total unread items: X
- Replies sent: Y
- Hot posts identified: Z
- Follow-up content created: N
- Response rate this week: X%
- Engagement trend: up/down/flat vs last week

---

## Rules

- Never auto-send replies without user approval
- UK English in all generated replies
- Never use em dashes or sparkle emoji
- Match the tone of the platform
- If someone is being negative, suggest a measured, professional response, never defensive or dismissive
- Do not reply to obvious bots or spam, just skip them
- Prioritise quality interactions over replying to everything
