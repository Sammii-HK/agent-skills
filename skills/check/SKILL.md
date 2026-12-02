---
name: check
description: >
  Run quick quality checks: lint and unit tests.
  Triggers on "/check", "quick check", "run checks", "lint and test",
  or any request to validate code quality before committing.
user_invocable: true
allowed-tools:
  - Bash
---

# Quick Check

Run a quick quality check covering linting and unit tests.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then PM="pnpm"
elif [ -f "yarn.lock" ]; then PM="yarn"
else PM="npm run"
fi
```

## Steps

Run each check in order:

1. **Lint**: `$PM lint`
2. **Unit tests**: `$PM test`

If the project defines a combined `check` or `check:quick` script, use that instead:

```bash
$PM check
# or
$PM check:quick
```

## Output

Report any failures with details so the user can address them. If all checks pass, confirm clearly.

## Notes

- Stop and report on the first failure rather than continuing past broken lint.
- This is the lightweight pre-commit check. For a full check including build and e2e, use `/check-all`.
