---
name: check-ingore-comments
description: Find all noqa/type:ignore comments in the codebase, investigate why they exist, and provide recommendations for resolution or justification. Use this skill whenever the user asks to audit type suppressions, review ignore comments, check for noqa/type:ignore annotations, investigate suppressed errors, or wants a report on type-checking bypasses in the code.
---

# Check Ignore Comments

Find all `# noqa` and `# type: ignore` comments in the codebase, investigate each one, and produce a structured report with resolution recommendations.

## Steps

1. **Find all ignore comments** — search the codebase for `# noqa` and `# type: ignore` annotations:
   ```bash
   grep -rn "# noqa\|# type: ignore" app/ --include="*.py"
   ```

2. **Investigate each comment** — for each occurrence:
   - Read the surrounding code (at least 10 lines of context)
   - Understand what error or warning is being suppressed
   - Determine why the suppression was added (workaround, third-party library issue, intentional pattern, etc.)
   - Assess whether it can be removed with a proper fix

3. **Create the report** — write a markdown file to `.agents/reports/ignore-comments-report-{YYYY-MM-DD}.md` (create the `.agents/reports/` directory if it doesn't exist). Use today's date in the filename.

## Report Format

Use this exact structure for each comment found:

```markdown
# Ignore Comments Report — {YYYY-MM-DD}

## Summary

- Total ignore comments found: {N}
- Recommended to remove: {N}
- Recommended to keep: {N}
- Recommended to refactor: {N}

---

## {file_path}:{line_number} — `{the comment}`

**Code:**
```python
{relevant code snippet}
```

**Why it exists:**
{explanation of why the suppression was added — be specific}

**Options to resolve:**

1. {Option 1: description}
   - Effort: {Low/Medium/High}
   - Breaking: {Yes/No}
   - Impact: {description}

2. {Option 2: description}
   - Effort: {Low/Medium/High}
   - Breaking: {Yes/No}
   - Impact: {description}

**Tradeoffs:**

- {Tradeoff 1}
- {Tradeoff 2}

**Recommendation:** {Remove | Keep | Refactor}
{One or two sentences justifying the recommendation}

---
```

Repeat the section above for each comment found.

## Notes

- If no ignore comments are found, say so clearly in the report and still write the file.
- Be specific about *why* each suppression exists — "unclear" is not acceptable; read the code and reason through it.
- Prioritize actionable recommendations: if a fix is low-effort and non-breaking, recommend removal.
