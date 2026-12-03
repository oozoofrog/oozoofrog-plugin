---
name: principle-budget-context-tokens
description: "도구·스킬 토큰 예산 설계. Apply when designing, authoring, or auditing MCP tool schemas, CLI outputs, agent skills, or screenshot responses. Cut always-on schema/doc rent, repeated full snapshots, duplicate JSON, and oversized images while preserving every safety rule, enum, and coordinate contract."
disable-model-invocation: true
---

# Principle budget context tokens

**Why:** Every byte in a tool schema, top-level skill, repeated state dump, or oversized screenshot is paid on every turn across every session.

- **Treat schemas and `SKILL.md` as always-on rent.** Keep `SKILL.md` short with a task-routing table pointing to focused `references/` files; never load a monolithic manual for a single-surface task. Keep every parameter, enum, bound, and safety rule intact.
- **Return per-client deltas on repeat reads.** Keep stable element IDs within the active scope (and match overlay/guide numbers to those IDs), omit redundant default annotations, and always include a full-state recovery hint (`tree:"full"`). Send full canonical state to verifiers/judges and clear that client's delta baseline when verify runs.
- **Eliminate extra round trips and duplicate payloads.** Fold optional post-action reads into input calls (`read:true`, `describe:true`), emit compact JSON from CLIs, and avoid duplicating full JSON in both `content[].text` and `structuredContent`.
- **Match screenshot pixels to the coordinate system.** Downscale 2× Retina captures to 1× CSS/point pixels whenever the tool operates in logical coordinates (4× fewer pixels).
- **Measure before and after on the real surface.** Verify real token counts and contract tests before claiming savings.
