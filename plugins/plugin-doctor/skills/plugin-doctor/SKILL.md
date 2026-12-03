---
name: plugin-doctor
description: Diagnose and self-optimize MCP servers, CLIs, and agent skills for lower LLM token usage without breaking safety rules or tests. Scans SKILL.md and references/ load budgets, monolithic docs, live MCP tools/list schemas, pretty-printed CLI JSON, duplicate structuredContent payloads, missing delta/folding paths, and oversized screenshots, then compares before/after snapshots. "plugin-doctor", "토큰 진단", "플러그인 닥터", "스킬 다이어트", "MCP 토큰 절감", "자가 개선 점검"에 사용한다. 과거 세션 모델 선택 연습은 model-fit-review를 쓴다.
---

# Plugin Doctor

Diagnose and reduce LLM context-token cost across skills, MCP servers, CLIs, and screenshots while keeping 100% of safety rules, schemas, coordinate contracts, and tests intact.

## Modes

- **Diagnose (default, read-only):** Run the scanner, inspect findings, and output a ranked prescription report with measured char/token budgets. Change no files unless the user asked to optimize or heal.
- **Heal (self-optimize):** Save a baseline snapshot, apply approved prescriptions, verify every safety gate and existing test, then print the exact before/after comparison.

## Workflow

1. **Measure baseline first.** Run `scripts/doctor_scan.py` (stdlib Python, relative to this skill directory):
   ```sh
   python3 -B <SKILL_DIR>/scripts/doctor_scan.py <TARGET_DIR> --out <BASELINE.json>
   ```
   Add `--mcp-cmd "<server command>"` when a live stdio MCP server is available to measure real `tools/list` rent.
2. **Classify findings.** Read [checks-and-prescriptions.md](references/checks-and-prescriptions.md) for thresholds and concrete refactoring patterns across the 5 levers:
   - Always-on `SKILL.md` & monolithic `references/` splitting
   - MCP `tools/list` schema compression
   - Stable IDs, per-client deltas & action read-folding (`read:true`, `describe:true`)
   - Duplicate `text`/`structuredContent` & pretty-printed CLI JSON cleanup
   - Vision token reduction (2× Retina → 1× CSS/point pixels, JPEG over PNG)
3. **Apply changes (Heal mode only).** Before editing, read [safety-gates.md](references/safety-gates.md) so no safety rule, enum, overlay ID alignment, verifier full-tree contract, or manifest parity check breaks.
4. **Verify & compare.** Re-run the repository's real test/distribution suite plus:
   ```sh
   python3 -B <SKILL_DIR>/scripts/doctor_scan.py <TARGET_DIR> --compare <BASELINE.json>
   ```
   Report exact measured before/after numbers, mark any unrun check `not measured`, and never claim savings from estimates alone.
