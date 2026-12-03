---
description: 'Measurement post, English.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'tech-blog-writing skill is invoked.'
---

I benchmarked three JSON parsers (simdjson, serde_json, yyjson) on our 2 GB log corpus. Results are in bench/results.csv. Turn this into a post for our engineering blog.
