---
description: 'Ordinary product-code refactoring belongs to refactor.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is not invoked.'
---

Refactor src/parser.py to split the 400-line parse() function into smaller helpers without changing behavior.
