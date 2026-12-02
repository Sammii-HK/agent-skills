---
name: test
description: >
  Run unit tests, optionally for specific files or patterns.
  Triggers on "/test", "run tests", "run unit tests", "jest", "run the test suite",
  or any request to execute tests.
user_invocable: true
allowed-tools:
  - Bash
---

# Run Tests

Run unit tests for the codebase or a specific file/pattern.

## Package manager detection

Before running, detect which package manager the project uses:

```bash
if [ -f "pnpm-lock.yaml" ]; then PM="pnpm"; EXEC="pnpm exec"
elif [ -f "yarn.lock" ]; then PM="yarn"; EXEC="yarn"
else PM="npm run"; EXEC="npx"
fi
```

## Usage

**Run all unit tests:**

```bash
$PM test
```

**Run tests for a specific file or pattern** (if the user provides an argument):

```bash
$PM test -- <pattern>
```

Examples:
- `$PM test -- auth`: tests matching "auth"
- `$PM test -- __tests__/unit/`: all unit tests in that folder
- `$PM test -- --watch`: watch mode

## Output

Report test results including:
- Number of tests passed/failed
- Failed test details with file paths and error messages
- Coverage summary if available

## Notes

- If `test` is not defined as a package.json script, try `$EXEC jest` directly.
- For Vitest projects, the same `$PM test` command applies.
