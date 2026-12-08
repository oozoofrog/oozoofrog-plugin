---
description: 'Check Traditional Chinese text for mainland tech terms and ASCII commas.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

請檢查這份繁體中文文件裡是否混入「軟件」「服務器」「默認」這類用語和半形逗號，並去除過度防衛的AI套話。
