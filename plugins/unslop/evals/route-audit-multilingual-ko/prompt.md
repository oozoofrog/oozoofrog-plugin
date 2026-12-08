---
description: 'Audit and unslop bilingual Korean and English documentation.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

이 한국어·영어 문서를 AI 슬롭 린터로 검사하고 번역투, 챗봇 종결, 어미 혼용만 사실을 유지한 채 다듬어줘.
