---
description: 'Negative case: native Apple HIG and Liquid Glass conformance audit belongs to apple-app-design-audit.'
tags: [routing, negative]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'ux-flow-audit does not fire.'
---

이 macOS SwiftUI 앱의 툴바, 사이드바, Dark Mode 대비율, Liquid Glass 적용 상태를 Apple HIG 문서 기준으로 점검하고 수정해줘.
