---
name: plan-template
description: Create a comprehensive, implementation-ready plan document for a new feature. Use this skill whenever the user asks to plan a feature, create a plan, draft a plan file, write up a plan for X, or wants a structured implementation plan before coding starts. Also use when the user describes a feature and says "make a plan" or "plan this out".
---

# Plan Template

Create a thorough, implementation-ready plan document for the feature described in `$ARGUMENTS`.

The plan is written *for the implementation agent* — it must be complete enough that another agent can implement without asking questions.

## Steps

### 1. Explore the Codebase First

Before writing anything, understand the existing patterns:
- Read `CLAUDE.md` and any architecture docs
- Identify the files most relevant to this feature
- Note naming conventions, error handling patterns, logging style, and test structure
- Find 1-2 analogous features to use as implementation references

This research phase is what separates a good plan from a generic template.

### 2. Write the Plan

Save to: `.agents/plans/{kebab-case-feature-name}.md`

Create the `.agents/plans/` directory if it doesn't exist.

Use this structure:

```markdown
# Feature: {feature-name}

> The following plan should be complete, but validate documentation and codebase patterns
> before implementing. Pay special attention to naming of existing utils, types, and models.

## Feature Description

{Detailed description — purpose, value to users, scope}

## User Story

As a {type of user}
I want to {action/goal}
So that {benefit/value}

## Problem Statement

{Specific problem or opportunity this feature addresses}

## Solution Statement

{Proposed approach and how it solves the problem}

## Feature Metadata

**Feature Type**: [New Capability | Enhancement | Refactor | Bug Fix]
**Estimated Complexity**: [Low | Medium | High]
**Primary Systems Affected**: {list of main components}
**Dependencies**: {external libraries or services required, if any}

---

## CONTEXT REFERENCES

### Relevant Codebase Files — READ THESE BEFORE IMPLEMENTING

- `path/to/file.py` (lines 15–45) — Why: contains pattern for X that we'll mirror
- `path/to/model.py` (lines 100–120) — Why: database model structure to follow
- `path/to/test.py` — Why: test pattern example

### New Files to Create

- `path/to/new_service.py` — service implementation for X
- `path/to/new_model.py` — data model for Y
- `tests/path/to/test_new_service.py` — unit tests

### Relevant Documentation — READ BEFORE IMPLEMENTING

- [Doc title](https://example.com/doc#section)
  - Section: {specific section}
  - Why: {what it explains}

### Patterns to Follow

{Extract actual code snippets or patterns from the codebase}

**Naming Conventions:**
**Error Handling:**
**Logging Pattern:**
**Other:**

---

## IMPLEMENTATION PLAN

### Phase 1: Foundation

{Foundational work — schemas, types, base structures}

**Tasks:**
- ...

### Phase 2: Core Implementation

{Main business logic, services, models}

**Tasks:**
- ...

### Phase 3: Integration

{Wire into existing routers, register components, update config}

**Tasks:**
- ...

### Phase 4: Testing & Validation

{Unit tests, integration tests, edge cases}

**Tasks:**
- ...

---

## STEP-BY-STEP TASKS

Execute every task in order. Each is atomic and independently testable.

Use these keywords:
- **CREATE** — new file
- **UPDATE** — modify existing file
- **ADD** — insert into existing code
- **REMOVE** — delete deprecated code
- **MIRROR** — copy pattern from elsewhere in codebase

### {ACTION} `{target_file}`

- **IMPLEMENT**: {specific detail}
- **PATTERN**: `{reference file}:{line}`
- **IMPORTS**: {required imports}
- **GOTCHA**: {known constraints}
- **VALIDATE**: `{executable command}`

{Repeat for all tasks in dependency order}

---

## TESTING STRATEGY

### Unit Tests
{Scope, fixtures, and assertions}

### Integration Tests
{Scope and requirements}

### Edge Cases
{Specific cases that must be tested}

---

## VALIDATION COMMANDS

### Level 1: Syntax & Style
```bash
uv run ruff check .
```

### Level 2: Type Checking
```bash
uv run mypy app/
uv run pyright app/
```

### Level 3: Unit Tests
```bash
uv run pytest -v -k "{feature_name}"
```

### Level 4: Integration Tests
```bash
uv run pytest -v -m integration
```

### Level 5: Manual / E2E Validation
```bash
# Feature-specific curl commands
curl -s http://localhost:8123/{endpoint} | python3 -m json.tool
```

---

## ACCEPTANCE CRITERIA

- [ ] Feature implements all specified functionality
- [ ] All validation commands pass with zero errors
- [ ] Unit tests cover core logic
- [ ] Integration tests verify end-to-end workflow
- [ ] Code follows project conventions and patterns
- [ ] No regressions in existing functionality

---

## COMPLETION CHECKLIST

- [ ] All tasks completed in order
- [ ] Each task validation passed immediately
- [ ] All validation commands executed successfully
- [ ] Full test suite passes (unit + integration)
- [ ] No linting or type checking errors
- [ ] Acceptance criteria all met

---

## NOTES

{Design decisions, trade-offs, open questions}
```

## Output

After creating the file, summarize:

- Feature description and approach
- Full path to the plan file
- Complexity assessment
- Key implementation risks or considerations
