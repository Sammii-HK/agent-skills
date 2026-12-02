---
name: x-analytics
description: >
  Scrape X/Twitter analytics directly from the browser using Chrome MCP. Extracts real
  engagement data from an X profile, analyses what content types are performing, and
  updates your content performance feedback loop. Requires the Chrome MCP browser extension.
  Triggers on "/x-analytics", "X analytics", "twitter analytics", "how are my tweets doing",
  "tweet performance", "scrape twitter data", or any request to analyse X post performance.
user_invocable: true
---

# X/Twitter Analytics

Scrape live engagement data from an X profile via Chrome MCP and produce an actionable performance digest.

**Requires:** Chrome MCP browser extension installed and Chrome open.

**Optional input:** A date range or comparison request (e.g. "last 7 days", "compare to last week").

---

## Step 0: Load browser tools

Use ToolSearch to load the Chrome MCP tools before anything else:

```
select:mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__javascript_tool,mcp__claude-in-chrome__get_page_text,mcp__claude-in-chrome__read_page
```

Also read your content performance file (if one exists) to enable comparison with previous data.

## Step 1: Open the X profile

1. Call `tabs_create_mcp` to open a new tab
2. Navigate to your X profile URL (e.g. `https://x.com/yourusername`)
3. Call `read_page` to confirm the profile loaded

If X shows a login wall, stop and tell the user to log in manually in Chrome, then re-run.

## Step 2: Extract tweet data

Use `javascript_tool` to scroll through the profile and extract tweet data:

```javascript
async function scrollAndExtract() {
  const tweets = [];
  const seen = new Set();

  for (let i = 0; i < 5; i++) {
    const tweetElements = document.querySelectorAll('article[data-testid="tweet"]');

    for (const tweet of tweetElements) {
      const textEl = tweet.querySelector('[data-testid="tweetText"]');
      if (!textEl) continue;

      const text = textEl.innerText.substring(0, 80);
      if (seen.has(text)) continue;
      seen.add(text);

      const timeEl = tweet.querySelector('time');
      const date = timeEl ? timeEl.getAttribute('datetime') : 'unknown';

      const groups = tweet.querySelectorAll('[role="group"]');
      const engagementGroup = groups[groups.length - 1];

      let replies = '0', reposts = '0', likes = '0', bookmarks = '0', views = '0';

      if (engagementGroup) {
        const buttons = engagementGroup.querySelectorAll('button');
        buttons.forEach(btn => {
          const label = btn.getAttribute('aria-label') || '';
          const match = label.match(/(\d[\d,]*)/);
          const val = match ? match[1] : '0';

          if (label.toLowerCase().includes('repl')) replies = val;
          else if (label.toLowerCase().includes('repost')) reposts = val;
          else if (label.toLowerCase().includes('like')) likes = val;
          else if (label.toLowerCase().includes('bookmark')) bookmarks = val;
          else if (label.toLowerCase().includes('view')) views = val;
        });
      }

      const analyticsLink = tweet.querySelector('a[href*="/analytics"]');
      if (analyticsLink && views === '0') {
        const viewText = analyticsLink.innerText || '';
        const viewMatch = viewText.match(/(\d[\d,]*)/);
        if (viewMatch) views = viewMatch[1];
      }

      tweets.push({ text, date, views, likes, reposts, replies, bookmarks });
    }

    window.scrollBy(0, window.innerHeight * 2);
    await new Promise(r => setTimeout(r, 2000));
  }

  return JSON.stringify(tweets);
}

return scrollAndExtract();
```

If view counts are missing, run the fallback extraction:

```javascript
const articles = document.querySelectorAll('article[data-testid="tweet"]');
const viewData = [];
articles.forEach(a => {
  const textEl = a.querySelector('[data-testid="tweetText"]');
  const text = textEl ? textEl.innerText.substring(0, 40) : '';
  const allSpans = a.querySelectorAll('span');
  let viewCount = '0';
  allSpans.forEach(s => {
    if (s.innerText && s.innerText.match(/^\d[\d,.]*[KkMm]?$/) && s.closest('a[href*="analytics"]')) {
      viewCount = s.innerText;
    }
  });
  if (text) viewData.push({ text, viewCount });
});
return JSON.stringify(viewData);
```

Aim for at least 15-20 recent tweets for meaningful data.

## Step 3: Analyse performance

### Parse numbers
Convert string values like "1.2K" to numbers. Remove commas.

### Calculate engagement rate
For each tweet: `engagement_rate = (likes + reposts + replies + bookmarks) / views * 100`

### Categorise each tweet
Assign each tweet to one category:
- **Hot take / shitpost**: Opinions, memes, personality-driven
- **Build in Public (BIP)**: Metrics, signups, revenue, milestones
- **Technical**: Code, architecture, engineering decisions
- **Community**: Replies, questions, engagement
- **Product**: Feature announcements, launches
- **Opinion / industry**: Industry observations, takes

### Category averages
For each category with 2+ tweets, calculate average views and average engagement rate.

## Step 4: Update performance log

If you have a `content-performance.md` file, update it with:
- The updated category performance table for X
- New "What Works" patterns if any emerged
- Any new "Patterns that flop" based on the data
- A new entry in the recent performance log (most recent first):

```
### YYYY-MM-DD (X Analytics Scrape)
- Tweets analysed: N
- Top tweet: "[first 60 chars]" -- [views] views, [engagement_rate]% ER
- Avg views: [number] | Avg ER: [number]%
- Best category: [category] ([avg views] avg views)
- Worst category: [category] ([avg views] avg views)
```

## Step 5: Present the digest

### Top 5 by views
| # | Tweet | Views | Likes | Reposts | ER% | Category |
|---|-------|-------|-------|---------|-----|----------|

### Top 5 by engagement rate
| # | Tweet | Views | Likes | Reposts | ER% | Category |
|---|-------|-------|-------|---------|-----|----------|

### Category breakdown
| Category | Tweets | Avg views | Avg ER% | Best tweet |
|----------|--------|-----------|---------|------------|

### Recommendations
- What content types to post more of (backed by numbers)
- What to avoid or improve (backed by numbers)
- Any timing patterns if dates suggest them
- Comparison to the previous scrape if one exists

---

## Rules

- Every number must come from the actual scrape. Never fabricate engagement data.
- UK English throughout (analyse, categorise, colour).
- Never use em dashes.
- If X's DOM structure has changed and the script fails, tell the user what broke and suggest a manual check.
- If the profile shows a login wall or CAPTCHA, stop and ask the user to resolve it first.
