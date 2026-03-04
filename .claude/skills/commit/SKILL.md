---
name: commit
description: Create a git commit with a conventional commit message. Use this skill whenever the user asks to commit changes, save work to git, create a commit, stage and commit files, or says things like "commit this", "save my changes", "let's commit", or "create a commit". Also use when the user provides specific files to commit.
---

# Commit

Create an atomic, well-described git commit using conventional commit format.

## Arguments

The user may optionally specify files to commit: `$ARGUMENTS`

- If files are provided, stage only those files
- If no files are specified, stage all current changes

## Steps

### 1. Review Current State

```bash
git status
git diff HEAD
```

If specific files were given, also review:
```bash
git diff HEAD -- $ARGUMENTS
```

### 2. Analyze the Changes

From the diff, determine:

**Commit type:**
- `feat` — new feature or capability
- `fix` — bug fix
- `refactor` — code restructure without behavior change
- `docs` — documentation only
- `test` — adding or updating tests
- `chore` — maintenance, dependency updates, config
- `perf` — performance improvement
- `style` — code style/formatting only

**Scope** (optional): the component or area affected (e.g., `auth`, `products`, `db`)

**Description**: imperative mood, 50 chars or less ("add feature" not "added feature")

**Body** (if needed): explain *why* the change was made and provide important context

**Breaking changes**: note any if present

### 3. Stage Files

If specific files provided:
```bash
git add $ARGUMENTS
```

If no files specified:
```bash
git add .
```

Avoid staging `.env` files, secrets, build artifacts (`__pycache__`, `.pyc`, `dist/`), or unintended binaries.

### 4. Create the Commit

Format:
```
type(scope): description

[optional body]

[optional footer]
```

Example:
```
feat(auth): add JWT-based authentication

Implements login endpoint with credentials validation,
token generation/verification, and protected route middleware.

Tests added for all auth flows.
```

Execute:
```bash
git commit -m "[commit message]"
```

Optionally include co-author:
```
Co-authored-by: Claude <noreply@anthropic.com>
```

### 5. Confirm Success

```bash
git log -1 --oneline
git show --stat
```

## Output

Report back:

- **Commit hash**
- **Full commit message**
- **Files committed** with change stats (X files, Y insertions, Z deletions)
- Next steps (e.g., `git push`)

If there are no changes to commit, say so clearly. If a pre-commit hook fails, report the error verbatim.
