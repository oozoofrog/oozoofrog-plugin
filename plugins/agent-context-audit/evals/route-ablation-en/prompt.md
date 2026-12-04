---
description: 'Full agent-facing text audit and blinded A/B/C ablation, English.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is invoked.'
---

Audit all unstructured agent-facing text in this repo (AGENTS.md, skills, cursor rules, spec docs), replace enforceable prose with tests/lints, and run a blinded A/B/C ablation.
