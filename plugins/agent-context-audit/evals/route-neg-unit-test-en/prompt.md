---
description: 'Ordinary unit test addition is out of scope.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is not invoked.'
---

Add unit tests for the retry backoff helper in src/http_client.py.
