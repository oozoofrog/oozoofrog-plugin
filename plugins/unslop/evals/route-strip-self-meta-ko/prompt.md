---
description: 'Strip agent-inserted self-explanatory meta banners, edit wrappers, and pacing labels.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

에이전트가 글 앞뒤에 붙인 "요청하신 톤에 맞춰 작성했습니다", 읽는 시간·대상 독자 배너, "핵심 요약", "지금부터 차근차근 살펴보겠습니다", "[여기에 이미지 삽입]" 같은 자기 설명적 메타 정보들을 린터로 찾아 정리해줘.
