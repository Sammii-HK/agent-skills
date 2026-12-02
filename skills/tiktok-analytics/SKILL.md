---
name: tiktok-analytics
description: >
  Scrape TikTok analytics directly from the browser using Chrome MCP. Extracts video
  performance data from TikTok profiles and updates your content performance feedback loop.
  Requires the Chrome MCP browser extension.
  Triggers on "/tiktok-analytics", "TikTok analytics", "how are my TikToks doing",
  "TikTok performance", "scrape tiktok data", or any request to analyse TikTok video performance.
user_invocable: true
---

# TikTok Analytics

Scrape live video performance data from TikTok profiles via Chrome MCP and produce an actionable digest.

**Requires:** Chrome MCP browser extension installed and Chrome open.

**Optional input:** Which accounts to analyse, or a specific focus (e.g. "last 30 videos").

---

## Step 0: Load browser tools

Use ToolSearch to load the Chrome MCP tools:

```
select:mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__tabs_context_mcp
```

## Step 1: Get tab context

Call `tabs_context_mcp` with `createIfEmpty: true` to get available tabs.

## Step 2: Scrape each TikTok profile

For each profile to analyse:

1. Create a new tab with `tabs_create_mcp`
2. Navigate to `https://www.tiktok.com/@yourusername`
3. Wait for the page to load
4. Use `javascript_tool` to scroll through recent videos and extract:
   - Video description (first 80 chars)
   - View count
   - Like count
   - Comment count
   - Share count
   - Posted date if available

JavaScript extraction approach:

```js
const videos = document.querySelectorAll('[data-e2e="user-post-item"]');
// Alternative selectors if needed:
// document.querySelectorAll('[class*="DivItemContainer"]')
const results = [];
videos.forEach((v, i) => {
  const desc = v.querySelector('[data-e2e="user-post-item-desc"]')?.innerText || '';
  const views = v.querySelector('strong')?.innerText || '';
  results.push({ index: i, description: desc.substring(0, 80), views });
});
JSON.stringify(results);
```

If the DOM selectors do not work (TikTok changes these frequently), fall back to `get_page_text` and parse the text output.

Scroll multiple times to capture more videos, TikTok lazy loads its feed.

## Step 3: Try Creator Analytics (if available)

Navigate to `https://www.tiktok.com/creator#/analytics/content` to get deeper metrics:
- Average watch time
- Traffic source breakdown
- Audience retention

If not logged in or access denied, note this and work with profile-level data only.

## Step 4: Categorise content

For each video, classify it into content categories based on the description. Common categories:
- **Educational**: How-tos, explainers, tutorials
- **Trending**: Trend-riding, sound-led, viral format
- **Personal**: Lifestyle, behind-the-scenes, story time
- **Product/promo**: App features, announcements, demos
- **Niche topic**: Your specific subject matter (cooking, tech, etc.)

## Step 5: Update performance log

If you have a `content-performance.md` file, update the TikTok section with:
- Top 5 videos by views
- Category breakdown (average views per category)
- Engagement rate trends
- What is working vs what is not

Add recommendations:
- Which content types to produce more of
- Which to reduce or cut
- Any format or length patterns that stand out

Append to the recent performance log with today's date.

## Step 6: Present digest

Show:
1. Top 5 videos by views across all analysed profiles
2. Category performance table for each profile
3. Cross-account comparison if multiple profiles were scraped
4. Recommendations: what to make more of, what to stop
5. Viral moments: any video over your threshold (e.g. 5,000 views)

---

## Notes

- TikTok's DOM changes frequently. If selectors break, fall back to `get_page_text`.
- The creator analytics dashboard requires being logged in to that account.
- Profile pages show view counts publicly, so those always work.
- UK English in all output (analyse, categorise, colour).
- If a profile fails to load, report what worked and what did not.
