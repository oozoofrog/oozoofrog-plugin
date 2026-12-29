---
description: 'Token compression of schemas and skills that keeps every rule, Korean.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is invoked.'
---

우리 MCP 서버 tools/list 스키마랑 SKILL.md 토큰 사용량을 규칙은 그대로 유지하면서 포맷만 압축해줘.
