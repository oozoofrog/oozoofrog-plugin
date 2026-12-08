---
description: 'Audit German and French orthotypography and AI-slop clusters.'
tags: [routing]
runs: 1
max_turns: 4
timeout_seconds: 180
allowed_tools: [Read, Glob, Grep, Bash, Skill]
expected_outcome: 'unslop skill is invoked.'
---

Prüfe diesen deutschen und französischen Text auf Geviertstriche ohne Leerzeichen (—), fehlende Leerzeichen vor ?/!/:/; im Französischen und typische KI-Floskeln.
