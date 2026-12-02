---
name: write-article
description: >
  Write and publish a blog article from a content calendar in Notion. Handles everything:
  fetches the calendar, writes the article, creates it on the blog, commits to git, schedules
  on Dev.to and Hashnode via a social scheduler, and generates companion X and LinkedIn posts.
  Triggers on "/write-article", "write an article", "write a blog post", "write the next article",
  "publish an article", or any request to create and publish a blog post.
user_invocable: true
---

# Write Article

Write and publish a blog article end-to-end: content calendar, writing, blog creation, cross-posting, companion social posts.

**Optional input:** A specific article topic, title, or date. If none provided, picks the next "To write" entry from the content calendar.

---

## Step 1: Fetch the content calendar from Notion

Fetch your Blog Article Pipeline page from Notion. This should contain a content calendar with article titles, series, dates, and statuses.

Parse the calendar table and identify:
- **"To write"** entries: these need articles written
- **"Draft"** entries: these exist but may need finishing
- **Today's date**: to identify what is overdue or upcoming

If the user specified a topic or date, find the matching entry. If not, pick the next "To write" entry by date.

## Step 2: Gather research and context

Based on the article topic and series, gather relevant context:

- Read related project files or notes for the topic
- Fetch 2-3 existing published blog posts (via your blog's MCP or CMS, or the repo's content folder) to match your writing voice
- For technical articles: check the relevant codebase for real code snippets
- For personal/essay articles: look for related notes, research, or previous posts for continuity

## Step 3: Write the article

Write the full article in markdown. Follow these rules:

### Writing rules (non-negotiable)
- **Never use em dashes** (the long dash). Use commas, colons, or semicolons instead.
- **UK English** throughout (colour, realise, honour, licence)
- **Sentence case** for all headings
- **No sparkle emoji**
- **No hollow conclusions**: end with something specific, not a platitude
- **No generic bio/footer**: articles end with their content

### Voice
- Casual but technically confident
- Direct, not performative
- Lead with specifics, not questions
- Show the work: code snippets, numbers, real examples where relevant
- Write like you are explaining to a smart friend, not presenting to an audience

### Length
- Aim for 1,000-2,500 words depending on topic depth
- Technical articles should include real code where possible
- Personal or essay articles can be shorter and more conversational

## Step 4: Create the blog post

Create the post through your blog's MCP or CMS (or write the markdown file into the repo) with:
- `title`: article title (from calendar)
- `content`: full markdown article
- `description`: 1-2 sentence summary for meta description
- `tags`: relevant tags (check existing posts for conventions)
- `date`: the calendar date (YYYY-MM-DD)
- `draft`: false

## Step 5: Commit to the blog repo

Stage and commit the new article file:

```bash
git add content/blog/<slug>.md
git commit -m "Add article: <title>"
```

Do NOT push unless the user asks. They push in batches.

## Step 6: Schedule on Dev.to and Hashnode

Call your article scheduler with:
- `title`: article title
- `content`: full markdown
- `target_accounts`: Dev.to and Hashnode
- `tags`: up to 4 tags
- `canonical_url`: your blog post URL
- `scheduled_for`: calendar date at 09:00 UTC (or publish immediately if the date is today or past)

## Step 7: Update Notion calendar status

Update the calendar entry from "To write" or "Draft" to "Published" or "Draft exists".

## Step 8: Generate X companion post

Every article gets a shitpost-style X companion post. This is NOT a summary or promo, it is a hot take inspired by the article's topic.

**Rules:**
- 1-3 sentences MAX. Text-to-a-friend energy.
- Take a side. No hedging.
- ZERO self-promotion. No product mentions, no CTAs, no hashtags, no links in the body.
- UK English, sentence case, no em dashes, no sparkle emoji.

Check it against the rules above and rewrite it if it reads as a summary or a promo. Schedule for early evening on the same day as the article.

## Step 9: Generate LinkedIn companion post

Every article gets a LinkedIn companion post. This is NOT the auto-generated one.

**Rules:**
- 100-200 words, under 800 characters
- Bold, specific opening line. NOT "As a founder..." or "I recently built..."
- 3-4 short paragraphs with line breaks between them
- One concrete comparison, number, or contrast for credibility
- Forward-looking or challenging close
- UK English, sentence case, no em dashes, no emoji, no hashtags, no markdown
- Blog link at the very end after a blank line

Write this one manually: AI-generated LinkedIn posts tend to be too long and tutorial-toned.

## Step 10: Report back

Show:
- Article title and word count
- Blog slug and calendar date
- Whether it was committed
- Scheduling status
- Any remaining "To write" entries in the calendar

If there are more "To write" entries, ask: "Want me to write the next one?"

---

## Batch mode

If the user says "write all" or "catch up", loop through all "To write" entries in calendar order. Batch all git commits into one at the end. Report a summary table showing all articles written and their scheduled dates.
