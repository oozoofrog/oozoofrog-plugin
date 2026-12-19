---
description: 'Negative case: behavior-preserving SRP refactoring belongs to refactor.'
tags: [routing, negative]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'ux-flow-audit does not fire.'
---

이 ViewModel의 동작은 그대로 유지하면서 책임이 섞인 메서드를 SRP 기준으로 분리하고 SwiftLint 경고를 정리해줘.
