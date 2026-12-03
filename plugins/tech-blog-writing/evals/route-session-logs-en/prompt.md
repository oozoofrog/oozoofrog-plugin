---
description: 'Blog post mined from agent session logs, English.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'tech-blog-writing skill is invoked.'
---

Write a blog post about how we cut our CI time last week. The source is my Claude Code session logs for this project plus the commits; I want the numbers to be traceable.
