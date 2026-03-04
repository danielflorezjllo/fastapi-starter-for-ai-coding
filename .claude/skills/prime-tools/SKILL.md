---
name: prime-tools
description: Load agent tool development patterns and best practices before building or modifying Pydantic AI tools. Use this skill whenever the user is about to work on agent tools, write tool docstrings, build new tools for an AI agent, or modify existing tool definitions. Also triggers when the user says "prime for tools", "load tool patterns", or "I'm going to work on agent tools".
---

# Prime for Tool Development

Load and internalize the tool docstring patterns for building agent-optimized Pydantic AI tools.

## Step 1: Read the Guide

Read the tool docstring patterns guide:
```
@.agents/docs/adding_tools_guide.md
```

## Step 2: Internalize These Key Concepts

While reading, focus on understanding:

1. **Core Philosophy** — How agent tool docstrings differ from standard Google-style docstrings. Standard docstrings document *what code does* for humans; agent tool docstrings guide *when and how to use the tool* for LLM reasoning.

2. **7 Required Elements**:
   - One-line summary (tool selector)
   - "Use this when" — affirmative guidance for tool selection
   - "Do NOT use" — negative guidance to prevent tool confusion
   - Args with guidance (not just types — explain *how* to use each arg)
   - Returns (what the agent gets back and how to interpret it)
   - Performance Notes (token costs, execution time, rate limits)
   - Examples (realistic, not "foo"/"bar"/"test.md")

3. **Agent Perspective** — Writing for LLM comprehension and efficient tool selection. The agent reads these at decision time; ambiguity wastes tokens and causes wrong tool choices.

4. **Token Efficiency** — Every token in a tool docstring is loaded into context on every call. Keep descriptions tight and purposeful.

5. **Anti-patterns** — Common mistakes: vague summaries, missing "Do NOT use", unhelpful examples, undocumented performance costs.

6. **Template Structure** — The exact format to follow for consistency.

## Step 3: Report Back

Provide a concise summary (scannable in 30 seconds):

### Key Principles
{5 bullets covering the principles you internalized}

### Critical Distinctions
- What makes agent tool docstrings different from standard docstrings?
- Why does "Do NOT use" matter?

### Template Internalized
- Confirm you understand the 7-element structure you will follow

### Ready to Apply
- One sentence confirming readiness to write agent-optimized tool docstrings
