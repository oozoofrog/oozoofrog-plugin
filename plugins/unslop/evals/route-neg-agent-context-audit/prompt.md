---
description: 'Auditing AGENTS.md rules for test replacement and A/B/C ablation belongs to agent-context-audit.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'unslop skill is not invoked.'
---

이 저장소의 AGENTS.md와 CLAUDE.md 규칙 중 코드·테스트로 대체할 수 있는 항목을 감사하고 블라인드 A/B/C 애블레이션을 설계해줘.
