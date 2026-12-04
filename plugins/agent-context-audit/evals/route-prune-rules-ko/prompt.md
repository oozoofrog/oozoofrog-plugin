---
description: 'Prune oversized AGENTS.md with context ablation, Korean.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is invoked.'
---

AGENTS.md가 너무 길어졌는데 어떤 규칙이 실제로 효과 있는지 컨텍스트 애블레이션으로 확인하고 불필요한 문장은 지우고 싶어.
