---
description: 'English request to inspect onboarding and invite flows and pause for per-theme approve/reject.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'ux-flow-audit skill is invoked.'
---

Inspect our existing onboarding and team-invite user journeys, extract 3 to 5 user-felt UX problem themes with evidence, and pause so I can approve, re-scope, or reject each theme before we make changes.
