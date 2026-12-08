---
description: 'Lint Japanese PR body with leaked English headings and chatbot residue.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

この日本語PR本文に英語見出し（Summary / Test plan）や「承知いたしました」、半角感嘆符、然しなどのAI臭が残っていないか検査して修正して。
