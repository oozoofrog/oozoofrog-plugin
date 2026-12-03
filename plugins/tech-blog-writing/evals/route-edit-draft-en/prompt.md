---
description: 'Editing a pasted blog draft, English.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'tech-blog-writing skill is invoked.'
---

Can you edit my engineering blog draft? Keep the facts, fix the structure and the opening.

```text
Title: Our Journey With Connection Pools

In this post we will explore how we fixed a very tricky bug. Our API was timing out under load. After a lot of investigation we found the pool size was 10 while we had 40 workers. We changed it to 50 and p99 latency went from 2.1 s to 180 ms. It was a game-changing fix!
```
