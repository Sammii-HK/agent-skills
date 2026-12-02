# MCP Patterns

## Pagination

### Cursor-based (APIs like Notion, Slack)

```ts
server.tool(
  "list_items",
  "List all items. Handles pagination automatically.",
  {
    limit: z.number().default(100).describe("Total items to return"),
  },
  async ({ limit }) => {
    const allItems: unknown[] = [];
    let cursor: string | undefined;

    while (allItems.length < limit) {
      const batch = await api.list({ cursor, page_size: Math.min(50, limit - allItems.length) });
      allItems.push(...batch.items);
      if (!batch.has_more || !batch.next_cursor) break;
      cursor = batch.next_cursor;
    }

    return { content: [{ type: "text" as const, text: JSON.stringify({ total: allItems.length, items: allItems }) }] };
  }
);
```

### Offset-based

```ts
const results: unknown[] = [];
let offset = 0;
const pageSize = 50;

while (true) {
  const page = await api.list({ offset, limit: pageSize });
  results.push(...page.items);
  if (page.items.length < pageSize) break;
  offset += pageSize;
}
```

## Caching to avoid rate limits

```ts
const cache = new Map<string, { data: unknown; expires: number }>();

async function cachedFetch(key: string, fetcher: () => Promise<unknown>, ttlMs = 60_000) {
  const hit = cache.get(key);
  if (hit && Date.now() < hit.expires) return hit.data;
  const data = await fetcher();
  cache.set(key, { data, expires: Date.now() + ttlMs });
  return data;
}

// Usage
const result = await cachedFetch(`user:${id}`, () => api.getUser(id));
```

## Multiple related tools sharing a client

```ts
// Initialise client once at module level
const client = new SomeApiClient({ apiKey: process.env.API_KEY });

// All tools share the same instance
server.tool("tool_a", "...", { ... }, async (...) => { await client.doA() });
server.tool("tool_b", "...", { ... }, async (...) => { await client.doB() });
```

## Resources (read-only, browseable)

Resources are data sources Claude can browse, like files or database tables. Different from tools (which do things):

```ts
import { ResourceTemplate } from "@modelcontextprotocol/sdk/server/mcp.js";

// Static resource
server.resource(
  "config",
  "app://config",
  async (uri) => ({
    contents: [{ uri: uri.href, text: JSON.stringify({ version: "1.0" }), mimeType: "application/json" }],
  })
);

// Dynamic resource with template
server.resource(
  "user",
  new ResourceTemplate("users://{id}", { list: undefined }),
  async (uri, { id }) => {
    const user = await api.getUser(id);
    return {
      contents: [{ uri: uri.href, text: JSON.stringify(user), mimeType: "application/json" }],
    };
  }
);
```

## Prompts (reusable prompt templates)

Expose pre-written prompts Claude can use:

```ts
server.prompt(
  "summarise_emails",
  "Summarise unread emails from the last 24 hours",
  [],
  async () => ({
    messages: [{
      role: "user",
      content: { type: "text", text: "Please search my emails from the last 24 hours and give me a concise summary of what I need to action." },
    }],
  })
);
```

## Returning structured data

Always clean API responses before returning:

```ts
// Before returning, extract only what Claude needs
const clean = rawResults.map(item => ({
  id: item.id,
  // Only include fields Claude will actually use
  title: extractText(item.properties.Name),
  status: item.properties.Status?.status?.name ?? null,
  due: item.properties.Due?.date?.start ?? null,
  url: item.url,
}));

return {
  content: [{
    type: "text" as const,
    text: JSON.stringify({
      total: clean.length,
      items: clean,
    }, null, 2),
  }],
};
```

## Claude Desktop config reference

```json
{
  "mcpServers": {
    "server-name": {
      "command": "node",
      "args": ["/absolute/path/to/dist/index.js"],
      "env": {
        "API_KEY": "...",
        "API_SECRET": "..."
      }
    }
  }
}
```

After npm publish:
```json
{
  "mcpServers": {
    "server-name": {
      "command": "npx",
      "args": ["-y", "package-name"],
      "env": { "API_KEY": "..." }
    }
  }
}
```

Config file location:
- macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
- Claude Code: `~/.claude/settings.json` (same `mcpServers` key)

## Debugging

```bash
# Check server starts without crashing
API_KEY=test node dist/index.js
# Should hang waiting for input: no crash = good

# Check Claude Desktop loaded it
# Open Claude Desktop → Help → Check for issues
# Or: tail -f ~/Library/Logs/Claude/mcp*.log

# Verbose logging in your server
process.stderr.write(`[mcp] Tool called: ${toolName}\n`);
# Use stderr not stdout: stdout is the MCP protocol channel
```
