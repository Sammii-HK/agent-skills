---
name: mcp-builder
description: >
  Build, test, and publish MCP (Model Context Protocol) servers for Claude. Covers the
  full workflow: scaffold a new server, define tools with Zod schemas, handle auth via
  env vars, test locally with Claude Desktop, and publish to npm. Patterns from real
  production MCP servers (email, notes, photos, calendar). Includes a working
  scaffold you can copy and adapt in minutes.
  Triggers on: "mcp server", "build an mcp", "mcp tool", "claude tool", "create mcp",
  "mcp builder", "/mcp-builder", "model context protocol", "claude plugin", or any
  request to build a tool that Claude can call.
user_invocable: true
metadata:
  tags: mcp, claude, tools, typescript, npm, api-integration, automation
---

# MCP Builder

Build MCP servers that give Claude tools to call. A tool is a function Claude can invoke: fetch data, create records, send messages, interact with APIs.

Patterns here come from real production servers for email, notes, photos and calendar integrations.

See references:
- `references/scaffold/`: copy-paste starting point (package.json, tsconfig, src/index.ts)
- `references/patterns.md`: auth, error handling, pagination, returning data
- `references/publishing.md`: build, test locally, npm publish workflow

---

## Triggers

- "mcp server" / "build an mcp" / "mcp tool"
- "create mcp" / "/mcp-builder"
- "model context protocol" / "claude tool"
- "give claude a tool to..."

---

## How MCP works

```
Claude ←→ MCP Client (Claude Desktop / Claude Code)
              ↕ stdio
           MCP Server (your code)
              ↕
           External API / database / filesystem
```

Your server runs as a local process. Claude calls it over stdio. You define **tools**, named functions with typed inputs, and Claude decides when to call them based on their descriptions.

---

## Step 1: Scaffold

Copy the scaffold from `references/scaffold/` or build from scratch:

### Directory structure

```
my-thing-mcp/
  src/
    index.ts        # All your tools live here
  package.json
  tsconfig.json
  .env              # Never commit this
  .gitignore
```

### package.json

```json
{
  "name": "my-thing-mcp",
  "version": "1.0.0",
  "type": "module",
  "description": "MCP server for [what it does]",
  "main": "dist/index.js",
  "bin": {
    "my-thing-mcp": "dist/index.js"
  },
  "scripts": {
    "build": "tsc",
    "dev": "tsc --watch",
    "start": "node dist/index.js"
  },
  "dependencies": {
    "@modelcontextprotocol/sdk": "^1.0.0",
    "zod": "^3.22.0"
  },
  "devDependencies": {
    "typescript": "^5.0.0",
    "@types/node": "^20.0.0"
  }
}
```

### tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "outDir": "dist",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true
  },
  "include": ["src/**/*"]
}
```

### src/index.ts (minimal working server)

```ts
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

// Auth: read from env vars, never hardcode
const API_KEY = process.env.MY_API_KEY;
if (!API_KEY) throw new Error("MY_API_KEY env var is required");

const server = new McpServer({
  name: "my-thing-mcp",
  version: "1.0.0",
});

// Define a tool
server.tool(
  "tool_name",                           // snake_case, unique
  "What this tool does, clearly.",       // Claude reads this to decide when to call it
  {
    // Input schema: Zod. Describe every field.
    query: z.string().describe("The search query"),
    limit: z.number().min(1).max(50).default(10).describe("Max results to return"),
  },
  async ({ query, limit }) => {
    // Do your work
    const results = await fetchSomething(query, limit);

    // Always return this shape
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(results, null, 2),
        },
      ],
    };
  }
);

// Start: always at the bottom
const transport = new StdioServerTransport();
await server.connect(transport);
```

---

## Step 2: Define tools well

The tool description is what Claude reads to decide when and how to call it. Write it like docs for a human developer:

```ts
// Bad: vague
server.tool("get_data", "Gets data", { ... })

// Good: specific about what, when, and what it returns
server.tool(
  "search_emails",
  "Search Gmail messages by query string. Returns sender, subject, date, and snippet. Use this when the user asks about specific emails, conversations, or wants to find something in their inbox.",
  { ... }
)
```

Rules:
- Name: `noun_verb` or `verb_noun`, snake_case, specific (`search_emails` not `get_mail`)
- Description: say what it returns, not just what it does
- Input descriptions: say the format, not just the name (`z.string().describe("ISO 8601 date string e.g. 2026-03-22")`)
- Add `.optional()` for non-required fields
- Add `.default()` for fields with sensible defaults

---

## Step 3: Auth patterns

**Pattern A: env var at startup (most common)**
```ts
const TOKEN = process.env.API_TOKEN;
if (!TOKEN) throw new Error("API_TOKEN required");
const client = new SomeClient({ token: TOKEN });
```

**Pattern B: env var read per-request (dynamic credentials)**
```ts
async ({ ... }) => {
  const token = process.env.API_TOKEN;
  if (!token) return { content: [{ type: "text", text: "Error: API_TOKEN not set" }] };
  ...
}
```

**Pattern C: OAuth (advanced)**
Store the token in a local file after initial auth flow. Read it on each request. An email server using OAuth is the typical case.

---

## Step 4: Error handling

Always return errors as content, not thrown exceptions (unhandled exceptions crash the server):

```ts
async ({ id }) => {
  try {
    const result = await api.get(id);
    return { content: [{ type: "text", text: JSON.stringify(result) }] };
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    return {
      content: [{ type: "text", text: `Error: ${message}` }],
      isError: true,
    };
  }
}
```

---

## Step 5: Return data Claude can use

Claude reads your tool's text output and reasons about it. Make it readable:

```ts
// Bad: raw API response, noisy
return { content: [{ type: "text", text: JSON.stringify(rawApiResponse) }] };

// Good: extract what matters, add structure
const clean = results.map(r => ({
  id: r.id,
  title: r.properties.Name?.title?.[0]?.plain_text ?? "",
  status: r.properties.Status?.status?.name ?? null,
  url: r.url,
}));

return {
  content: [{
    type: "text",
    text: JSON.stringify({ total: clean.length, items: clean }, null, 2),
  }],
};
```

For large responses, paginate or summarise:
```ts
// Limit large results
const items = allItems.slice(0, 20);
const text = items.length === allItems.length
  ? JSON.stringify(items)
  : `Showing 20 of ${allItems.length} results.\n${JSON.stringify(items)}`;
```

---

## Step 6: Test locally

### Build

```bash
npm run build
```

### Add to Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "my-thing": {
      "command": "node",
      "args": ["/absolute/path/to/my-thing-mcp/dist/index.js"],
      "env": {
        "MY_API_KEY": "your-key-here"
      }
    }
  }
}
```

Restart Claude Desktop. The tool appears in the tools list.

### Add to Claude Code

Edit `~/.claude/settings.json`:

```json
{
  "mcpServers": {
    "my-thing": {
      "command": "node",
      "args": ["/absolute/path/to/my-thing-mcp/dist/index.js"],
      "env": {
        "MY_API_KEY": "your-key-here"
      }
    }
  }
}
```

Or with npx after publishing:

```json
{
  "mcpServers": {
    "my-thing": {
      "command": "npx",
      "args": ["-y", "my-thing-mcp"],
      "env": { "MY_API_KEY": "your-key-here" }
    }
  }
}
```

### Smoke test

```bash
# Run directly to check for startup errors
MY_API_KEY=test node dist/index.js
# Should hang (waiting for input) without crashing: that's correct
```

---

## Step 7: Multiple tools in one server

Group related tools in a single server. Each tool is independent, add as many as needed:

```ts
// Notion MCP: query databases AND get individual pages
server.tool("notion_query_database", "...", { ... }, async (...) => { ... });
server.tool("notion_get_page", "...", { ... }, async (...) => { ... });
server.tool("notion_update_page", "...", { ... }, async (...) => { ... });
server.tool("notion_create_page", "...", { ... }, async (...) => { ... });

// Connect at the end: after all tools are registered
const transport = new StdioServerTransport();
await server.connect(transport);
```

---

## Step 8: Publish to npm (optional)

```bash
# Login
npm login

# Make sure package.json has:
# "bin": { "my-thing-mcp": "dist/index.js" }
# "files": ["dist"]
# and dist/index.js has #!/usr/bin/env node at the top

# Add shebang to src/index.ts:
# #!/usr/bin/env node

# Build and publish
npm run build
npm publish

# Users then configure with:
# "command": "npx", "args": ["-y", "my-thing-mcp"]
```

For scoped packages: `npm publish --access public`

---

## Common patterns

See `references/patterns.md` for:
- Pagination (cursor-based, offset-based)
- Caching responses to avoid rate limits
- Streaming large datasets in chunks
- Resources (read-only data Claude can browse, distinct from tools)
- Prompts (pre-written prompt templates exposed to Claude)
