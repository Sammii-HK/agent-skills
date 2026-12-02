---
name: lint
description: >
  Run ESLint with auto-fix on the codebase.
  Triggers on "/lint", "run lint", "fix lint", "eslint", "lint the code",
  or any request to check or fix linting issues.
user_invocable: true
allowed-tools:
  - Bash
---

# Lint

Run ESLint to check and auto-fix linting issues across the codebase.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then PM="pnpm"
elif [ -f "yarn.lock" ]; then PM="yarn"
else PM="npm run"
fi
```

## Usage

Run:

```bash
$PM lint
```

This will run ESLint with the `--fix` flag to automatically fix fixable issues.

If there are unfixable issues, report them to the user with file paths and line numbers.

## Notes

- If `lint` is not a script in package.json, try `npx eslint --fix .` directly.
- Report any errors that could not be auto-fixed so the user can address them manually.
