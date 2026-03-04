---
name: prime
description: Load comprehensive project context at the start of a session to understand the codebase structure, tech stack, architecture, and current state. Use this skill whenever the user says "prime", "prime yourself", "load context", "get up to speed", "understand the codebase", or is starting a new session and wants Claude to be familiar with the project before working on it.
---

# Prime: Load Project Context

Build comprehensive understanding of the codebase so you can work effectively without constant back-and-forth.

## Steps

### 1. Analyze Project Structure

List all tracked files:
```bash
git ls-files
```

Show directory tree:
```bash
tree -L 3 -I 'node_modules|__pycache__|.git|dist|build'
```

### 2. Read Core Documentation

Read in this order:
- `CLAUDE.md` — project rules, conventions, and architecture overview
- `README.md` (root and any major subdirectories)
- Any architecture docs in `docs/`

### 3. Read Key Files

Based on the structure, identify and read:
- Main entry point (`app/main.py` or equivalent)
- Core configuration (`pyproject.toml`, `.env.example`)
- Key model/schema definitions
- Important service or feature files

### 4. Check Current State

```bash
git log -10 --oneline
git status
```

## Output Report

Provide a concise, scannable summary:

### Project Overview
- Purpose and type of application
- Primary technologies and frameworks
- Current version or development stage

### Architecture
- Overall structure and organization
- Key architectural patterns (e.g., vertical slice, layered, microservices)
- Important directories and their roles

### Tech Stack
- Languages and versions
- Frameworks and major libraries
- Build tools and package manager
- Testing framework

### Conventions
- Code style and naming conventions
- Logging patterns
- Error handling approach
- Testing approach

### Current State
- Active branch
- Recent changes or development focus
- Any uncommitted work
- Immediate observations or concerns worth noting

Use bullet points and short phrases — this is a reference summary, not a narrative. The goal is to be able to start working immediately after reading it.
