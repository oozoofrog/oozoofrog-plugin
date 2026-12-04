---
description: 'Audit repo instructions and replace enforceable prose with lints/tests, Korean.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'agent-context-audit skill is invoked.'
---

이 저장소의 AGENTS.md랑 규칙 문서들 감사해서 린트·테스트로 바꿀 수 있는 건 코드로 옮기고 나머지는 애블레이션으로 검증해줘.
