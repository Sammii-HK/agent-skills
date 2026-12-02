#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";

// ─── Auth ──────────────────────────────────────────────────────────────────
// Read credentials from env vars. Never hardcode.
const API_KEY = process.env.MY_API_KEY;
if (!API_KEY) {
  console.error("Error: MY_API_KEY environment variable is required");
  process.exit(1);
}

// ─── Server ────────────────────────────────────────────────────────────────
const server = new McpServer({
  name: "my-thing-mcp",   // kebab-case, matches package.json name
  version: "1.0.0",
});

// ─── Tools ─────────────────────────────────────────────────────────────────
// Each tool: name, description, input schema, handler
// Name: snake_case. Description: what it does + what it returns.

server.tool(
  "example_search",
  "Search for items by query. Returns a list of matching items with id, title, and url. Use this when the user wants to find something.",
  {
    query: z.string().describe("Search query string"),
    limit: z.number().min(1).max(50).default(10).describe("Maximum number of results (default 10)"),
  },
  async ({ query, limit }) => {
    try {
      // Replace with your actual API call
      const results = await fetch(`https://api.example.com/search?q=${encodeURIComponent(query)}&limit=${limit}`, {
        headers: { Authorization: `Bearer ${API_KEY}` },
      }).then(r => r.json());

      const items = (results.items ?? []).map((item: Record<string, unknown>) => ({
        id: item.id,
        title: item.title,
        url: item.url,
      }));

      return {
        content: [{
          type: "text" as const,
          text: JSON.stringify({ total: items.length, items }, null, 2),
        }],
      };
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      return {
        content: [{ type: "text" as const, text: `Error: ${message}` }],
        isError: true,
      };
    }
  }
);

server.tool(
  "example_get",
  "Get a single item by ID. Returns all fields for the item.",
  {
    id: z.string().describe("The item ID"),
  },
  async ({ id }) => {
    try {
      const item = await fetch(`https://api.example.com/items/${id}`, {
        headers: { Authorization: `Bearer ${API_KEY}` },
      }).then(r => r.json());

      return {
        content: [{
          type: "text" as const,
          text: JSON.stringify(item, null, 2),
        }],
      };
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      return {
        content: [{ type: "text" as const, text: `Error: ${message}` }],
        isError: true,
      };
    }
  }
);

// ─── Start ─────────────────────────────────────────────────────────────────
// Always at the bottom, after all tools are registered
const transport = new StdioServerTransport();
await server.connect(transport);
