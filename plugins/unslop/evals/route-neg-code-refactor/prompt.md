---
description: 'Behavior-preserving Python/Swift refactoring belongs to refactor.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'unslop skill is not invoked.'
---

동작은 그대로 유지하면서 이 Swift 네트워킹 레이어의 책임을 분리하고 SwiftLint 경고를 정리해줘.
