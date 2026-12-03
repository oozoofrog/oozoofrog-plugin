---
description: 'Debugging story, Korean.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'tech-blog-writing skill is invoked.'
---

지난주에 잡은 iOS 앱 메모리 누수 디버깅 과정을 회사 기술 블로그 글로 정리해줘. 처음엔 이미지 캐시를 의심했는데 실제 원인은 클로저의 순환 참조였어.
