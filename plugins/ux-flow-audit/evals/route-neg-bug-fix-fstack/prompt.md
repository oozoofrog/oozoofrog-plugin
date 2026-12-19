---
description: 'Negative case: targeted backend bug fix belongs to fstack.'
tags: [routing, negative]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'ux-flow-audit does not fire.'
---

결제 API에서 동일 이메일 재가입 시 500 에러가 나는 버그를 재현 테스트 먼저 작성해서 고쳐줘.
