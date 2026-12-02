# Publishing an MCP Server to npm

## Before you publish

Checklist:
- [ ] `package.json` has `"name"` (scoped or unscoped, e.g. `github-mcp` or `@yourname/github-mcp`)
- [ ] `package.json` has `"version": "1.0.0"`
- [ ] `package.json` has `"bin": { "package-name": "dist/index.js" }`
- [ ] `package.json` has `"files": ["dist"]`, only ship the compiled output
- [ ] `src/index.ts` starts with `#!/usr/bin/env node`
- [ ] `.gitignore` and `.npmignore` exclude `node_modules`, `.env`, any secrets
- [ ] `npm run build` succeeds cleanly
- [ ] Local test works (see testing section below)

## Add the shebang

The entry file must start with the shebang line so it runs as a CLI:

```ts
// src/index.ts: first line
#!/usr/bin/env node
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
// ...
```

After `npm run build`, verify `dist/index.js` starts with `#!/usr/bin/env node`. If not, TypeScript stripped it, add it back in a `postbuild` script:

```json
"scripts": {
  "build": "tsc",
  "postbuild": "node -e \"const fs=require('fs'); const f='dist/index.js'; const c=fs.readFileSync(f,'utf8'); if(!c.startsWith('#!/')) fs.writeFileSync(f,'#!/usr/bin/env node\\n'+c)\""
}
```

## Test locally before publishing

```bash
# Build
npm run build

# Run directly: should hang (waiting for MCP input), not crash
MY_API_KEY=test node dist/index.js

# Test via npx from local path
npx . --help 2>&1  # or just verify it starts
```

Add to Claude Desktop config and test manually, trigger one of your tools from within Claude before publishing.

## Publish

```bash
# First time: login
npm login

# Publish (unscoped, public by default)
npm publish

# Scoped package: must pass --access public for free accounts
npm publish --access public
```

## Version bumps

```bash
npm version patch   # 1.0.0 → 1.0.1 (bug fix)
npm version minor   # 1.0.0 → 1.1.0 (new tool added)
npm version major   # 1.0.0 → 2.0.0 (breaking change)
npm publish
```

## After publishing: Claude Desktop config

Users configure their Claude Desktop or Claude Code to use the published package:

```json
{
  "mcpServers": {
    "github": {
      "command": "npx",
      "args": ["-y", "github-mcp"],
      "env": {
        "GITHUB_TOKEN": "<their-token>"
      }
    }
  }
}
```

The `-y` flag auto-confirms the npx install prompt. On first run, npx downloads and caches the package.

## Keeping credentials out of the package

Never include `.env` files, hardcoded API keys, or credential files in the published package.

`.npmignore` (create if it doesn't exist):
```
.env
.env.*
*.local
node_modules/
src/
tsconfig.json
```

All credentials are passed via `env` in the Claude config, users supply their own keys.

## README for npm

A good npm README for an MCP server should have:
1. One-line description
2. Tools list (name + what it does)
3. Setup: how to add to Claude Desktop / Claude Code config
4. Required env vars with descriptions
5. Optional: how to get the API key

This is what users see on npmjs.com when they find your package.
