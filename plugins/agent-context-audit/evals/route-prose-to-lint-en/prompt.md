---
description: 'Convert CLAUDE.md and GEMINI.md rules into CI checks and delete prose, English.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is invoked.'
---

Check our CLAUDE.md and GEMINI.md rules, move anything mechanically enforceable into CI checks, and delete the redundant prose.
