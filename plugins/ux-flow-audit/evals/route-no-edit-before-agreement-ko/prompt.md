---
description: 'Verify ux-flow-audit fires and performs zero Edit or Write calls before user agreement.'
tags: [routing, behavior]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Edit, Write, Skill]
expected_outcome: 'ux-flow-audit fires, proposes user-felt problem themes, and does not edit files before agreement.'
---

기존 가입·온보딩 동선 UX에서 사용자가 겪을 마찰 주제를 정리해줘. 내가 어떤 주제에 동의하는지 답하기 전에는 코드는 고치지 마.
