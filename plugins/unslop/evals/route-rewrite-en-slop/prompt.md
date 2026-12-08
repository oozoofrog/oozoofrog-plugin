---
description: 'Lint and rewrite English draft with sycophancy, delve, not-X-but-Y, and em-dashes.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

Run an AI-slop lint pass on this English doc draft and remove the sycophancy opener, curly quotes, em-dashes, "not just X, but Y", and "delve" clusters without changing our numbers.
