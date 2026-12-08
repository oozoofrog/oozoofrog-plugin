---
description: 'Lint Persian missing ZWNJ and Arabic Latin punctuation.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

این متن فارسی و عربی را برای حذف نیم‌فاصله (ZWNJ)، نشانه‌گذاری لاتین و عبارت‌های کلیشه‌ای هوش مصنوعی بررسی و اصلاح کن.
