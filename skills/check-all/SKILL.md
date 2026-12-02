---
name: check-all
description: >
  Run full quality checks: lint, unit tests, e2e smoke tests, and production build.
  Triggers on "/check-all", "full check", "run all checks", "pre-PR check",
  "build and test", or any request for comprehensive pre-merge validation.
user_invocable: true
allowed-tools:
  - Bash
---

# Full Check

Run the comprehensive quality check suite: linting, unit tests, e2e smoke tests, and a production build.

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
3. **E2e smoke tests**: `$PM test:e2e:smoke` (if defined, skip gracefully if not)
4. **Production build**: `$PM build`

If the project defines a combined `check:all` script, use that instead:

```bash
$PM check:all
```

## Output

Report each step's result clearly. If all pass, confirm ready for PR/deploy.
If any step fails, stop and report the failure with file paths and error details.

## Notes

- This is the thorough pre-PR or pre-deploy check.
- For a faster day-to-day check, use `/check` (lint + tests only).
- The build step can take a while, inform the user that this is expected.
