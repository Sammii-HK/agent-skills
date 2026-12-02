---
name: notebook-digest
description: >
  Feed newsletter scrapes into NotebookLM and generate an audio overview podcast.
  Triggers on "/notebook-digest", "make me a podcast from newsletters", "newsletter audio",
  "notebooklm digest", "audio digest", or any request to turn newsletter insights into audio.
  Requires the Chrome MCP browser extension.
---

# Newsletter to NotebookLM Audio Digest

Take the latest newsletter scrapes from your newsletter insights file, format them for NotebookLM,
paste them into the "Newsletter Digest" notebook, and generate an audio overview.

## Important

- Free tier = 3 audio overviews per day. Only trigger ONE generation per run.
- Use one notebook named "Newsletter Digest" (create it on the first run)
- Notebook URL: https://notebooklm.google.com (find it in "My notebooks")

## Step 1: Get the latest newsletter insights

Read your newsletter insights file (ask the user for its path if you do not know it; a markdown file with one dated section per scan, e.g. `newsletter-insights.md`).

Find the most recent date section (e.g. `## Newsletter insights -- 2026-03-13`).

Extract all items rated 8/10 or higher from that date. Format them as clean, numbered text:

```
Newsletter Digest - [DATE]

TOP STORIES (Rated 8-10/10)

1. [Title] ([Score]/10)
[Summary in 1-2 sentences]

2. [Title] ([Score]/10)
[Summary in 1-2 sentences]

...
```

Strip markdown formatting, URLs, and source tags. Keep it clean text that reads well as audio.

## Step 2: Check if newsletters need scanning first

If the most recent date in the insights file is older than yesterday, tell the user:
"Your newsletter scrapes are from [date]. Want to refresh them first?"

Wait for confirmation before proceeding.

## Step 3: Open NotebookLM and navigate to the Newsletter Digest notebook

1. Use `mcp__claude-in-chrome__tabs_context_mcp` to get current tabs
2. Create a new tab with `mcp__claude-in-chrome__tabs_create_mcp`
3. Navigate to `https://notebooklm.google.com`
4. Wait for the page to load
5. Find and click on the "Newsletter Digest" notebook in "My notebooks" / "Recent notebooks"
6. If the notebook doesn't exist, create a new one and name it "Newsletter Digest"

## Step 4: Add the digest as a source

1. Click the "Sources" tab
2. Click the add source button ("+")
3. Select "Copied text"
4. Use `mcp__claude-in-chrome__form_input` to paste the formatted digest into the text area
5. Click "Insert" to add the source

## Step 5: Generate the Audio Overview

1. Click the "Studio" tab
2. Click the "Audio Overview" button (ref with text "Audio Overview")
3. IMPORTANT: Only click it ONCE. Wait for "Generating Audio Overview..." confirmation.
4. Tell the user: "Audio overview is generating. Come back in a few minutes to listen."

## Step 6: Report

Tell the user:
- How many newsletter items were included
- The date range covered
- Remind them they have X/3 daily audio overviews remaining (assume 1 was just used)
- The notebook URL for easy access

## Tips

- If the Chrome MCP can't interact with NotebookLM buttons, try using `read_page` with `filter: interactive` to find the correct ref IDs.
- The "Copied text" paste area needs `form_input` (not `type`) to work reliably.
- After clicking Audio Overview, look for "Generating Audio Overview..." text to confirm it started.
- NotebookLM's UI has dark buttons that don't always show in screenshots. Trust the `read_page` output over screenshots.
- If the page renders weirdly, try `resize_window` to 1400x900.
