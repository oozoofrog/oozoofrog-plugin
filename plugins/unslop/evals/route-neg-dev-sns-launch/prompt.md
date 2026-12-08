---
description: 'Preparing Show HN / GeekNews social launch with cooldown gate belongs to dev-sns-launch.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'unslop skill is not invoked.'
---

Show HN과 GeekNews Show GN 릴리스 홍보 초안을 작성하고 쿨다운, 9:1 비율, 해시태그 제한을 sns_guard로 preflight 검증해줘.
