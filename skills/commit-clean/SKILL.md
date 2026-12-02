---
name: commit-clean
description: >
  Lint, type-check, and then commit staged changes with a descriptive message.
  Triggers on "/commit-clean", "lint and commit", "clean commit", "commit with checks",
  or any request to run quality checks before committing.
user_invocable: true
allowed-tools:
  - Bash
---

# Commit Clean

Run linting and TypeScript checks before committing. Only commit if both pass.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then PM="pnpm"; EXEC="pnpm exec"
elif [ -f "yarn.lock" ]; then PM="yarn"; EXEC="yarn"
else PM="npm run"; EXEC="npx"
fi
```

## Steps

### 1. Lint

```bash
$PM lint
```

If lint fails with unfixable errors, stop and report them. Do not continue.

### 2. TypeScript check

```bash
$EXEC tsc --noEmit
```

If type errors are found, stop and report them. Do not continue.

### 3. Commit

If both checks pass, follow the standard git commit workflow:

1. `git status`: review what has changed
2. `git diff`: review the actual diff
3. `git log`: check commit message style for the repo
4. `git add <relevant files>`: stage specific files (never `git add -A` blindly)
5. `git commit -m "<descriptive message>"`: commit with a clear message

## Rules

- Only proceed to commit if lint AND typecheck both pass.
- Follow the repository's existing commit message conventions.
- Do not use `--no-verify` to skip hooks.
- Never commit files with secrets or credentials.
