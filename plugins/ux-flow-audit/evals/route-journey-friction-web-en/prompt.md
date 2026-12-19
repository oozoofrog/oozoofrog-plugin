---
description: 'English web app multi-flow UX friction walkthrough with pre-edit agreement gate.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'ux-flow-audit skill is invoked.'
---

Walk our existing checkout and account-settings flows in the running web app, cluster the user-felt UX friction into themes, and wait for my agreement before editing any code.
