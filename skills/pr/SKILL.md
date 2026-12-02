---
name: pr
description: >
  Create a GitHub Pull Request with proper formatting and a full summary of all commits.
  Triggers on "/pr", "create a PR", "open a pull request", "make a PR", "submit PR",
  or any request to open a GitHub pull request for the current branch.
user_invocable: true
allowed-tools:
  - Bash
---

# Create Pull Request

Create a well-formatted GitHub Pull Request for the current branch.

## Steps

### 1. Check branch state

Run in parallel:
- `git status`: see any uncommitted changes
- `git log main..HEAD`: see commits to include in the PR
- `git diff main...HEAD`: understand all changes
- `git branch -vv`: check if branch is already pushed

### 2. Push if needed

If the branch has not been pushed:

```bash
git push -u origin HEAD
```

### 3. Analyse all commits

Read ALL commits in the branch (not just the latest). Write a summary that covers all the changes, not just the most recent commit.

### 4. Create the PR

Use `gh pr create` with this format:

```bash
gh pr create --title "Short descriptive title" --body "$(cat <<'EOF'
## Summary
<1-3 bullet points covering all changes in the branch>

## Test plan
- [ ] Manual testing steps or automated test coverage

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

## Rules

- Keep PR title under 70 characters.
- The summary must cover ALL commits, not just the most recent.
- Return the PR URL when done.
- Never merge the PR: only create it.
