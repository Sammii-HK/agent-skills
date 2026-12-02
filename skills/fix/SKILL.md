---
name: fix
description: >
  Run Prettier and ESLint to format and fix code style issues.
  Triggers on "/fix", "format the code", "run prettier", "fix formatting",
  "clean up code style", or any request to auto-format files.
user_invocable: true
allowed-tools:
  - Bash
---

# Fix Code Style

Run Prettier and ESLint to automatically format and fix code issues.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then PM="pnpm"; EXEC="pnpm exec"
elif [ -f "yarn.lock" ]; then PM="yarn"; EXEC="yarn"
else PM="npm run"; EXEC="npx"
fi
```

## Steps

1. **Run ESLint with auto-fix**:

   ```bash
   $PM lint
   ```

2. **Run Prettier** (for non-JS/TS files):
   ```bash
   $EXEC prettier --write "**/*.{json,css,md,yml,yaml}"
   ```

## For specific files

If the user specifies a file or pattern:

```bash
$EXEC prettier --write <path>
$EXEC eslint --fix <path>
```

## Notes

- ESLint handles `.ts`, `.tsx`, `.js`, `.jsx` files.
- Prettier handles JSON, CSS, Markdown, YAML.
- Both are typically run by lint-staged on commit automatically.
- If `lint` is not a package.json script, fall back to `npx eslint --fix .`.
