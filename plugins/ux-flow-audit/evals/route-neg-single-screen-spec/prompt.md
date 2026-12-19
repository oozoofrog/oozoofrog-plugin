---
description: 'Negative case: single-screen prose-to-control layout spec belongs to interface-first-design.'
tags: [routing, negative]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Skill]
expected_outcome: 'ux-flow-audit does not fire.'
---

Design this single upload dialog screen so visible controls and loading/error states replace the long explanatory banner while preserving every data label.
