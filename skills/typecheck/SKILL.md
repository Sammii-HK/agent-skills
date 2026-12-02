---
name: typecheck
description: >
  Run TypeScript type checking on the codebase without emitting files.
  Triggers on "/typecheck", "run tsc", "check types", "type errors", "typescript check",
  or any request to validate TypeScript types.
user_invocable: true
allowed-tools:
  - Bash
---

# TypeScript Check

Run the TypeScript compiler to check for type errors without emitting output files.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then EXEC="pnpm exec"
elif [ -f "yarn.lock" ]; then EXEC="yarn"
else EXEC="npx"
fi
```

## Usage

Run:

```bash
$EXEC tsc --noEmit
```

This checks all TypeScript files for type errors without producing any output files.

## Notes

- Report any type errors found with their file paths and line numbers.
- If the project has a custom `tsconfig` path, check `package.json` for a `typecheck` or `type-check` script and use that instead.
- If `tsconfig.json` is not in the root, pass the config path explicitly: `$EXEC tsc --noEmit -p tsconfig.json`.
