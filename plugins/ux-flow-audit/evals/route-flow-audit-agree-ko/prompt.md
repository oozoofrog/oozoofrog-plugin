---
description: 'Korean request to inspect existing UX flows, extract user-felt problem themes, and edit only after user agreement.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'ux-flow-audit skill is invoked.'
---

기존의 동선들에서 UX를 보고 사용자가 느낄 문제 중심으로 주제를 추출해내고, 그 문제들에 내가 동의가 되면 그걸 기반으로 변경해볼까요?
