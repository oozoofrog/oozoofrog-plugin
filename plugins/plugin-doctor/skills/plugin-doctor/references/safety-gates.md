# Safety Gates for Token Optimization

Never trade correctness, user safety, or test parity for fewer tokens. Check every gate below before finishing a Heal run.

## 1. Hard Contracts (Must Never Regress)

- **Safety & refusal rules:** Preserve every approval dialog rule, confirmation list (delete, pay, send, settings, passwords/PII), passcode/lock refusal, device-ID requirement, and session-ownership rule (e.g., never shut down a simulator the current session did not boot).
- **Schema fidelity:** Keep every tool name, argument name, `enum` value, numeric bound, and `required` field intact.
- **Header & redaction contracts:** Preserve exact header formats parsed by hooks/scripts (e.g., window title/app headers, dual-display markers) and URL/header token redaction (including `Location`/`Referer` headers).
- **Manifest & link parity:** Keep `SKILL.md` frontmatter `description:` aligned with plugin manifests, marketplace catalogs, and `README.md`. Verify every local markdown link resolves.

## 2. Delta & Stable-ID Pitfalls

Check every one of these real failure modes whenever adding deltas or stable IDs:

1. **Overlay / guide box number mismatch:** If visual guide boxes or overlays number elements by traversal index while actions use stable IDs, inserting or removing one element causes agents to click the wrong control. Pass stable IDs to the overlay/guide renderer.
2. **Cross-client baseline contamination:** Never store a single global delta baseline across concurrent MCP clients. Key baselines by client/connection ID and clean them up on disconnect.
3. **Verifier / judge desync:** Always pass the full canonical tree (never a delta) to verification/decision models. Save and restore full numbering + snapshot revision state on read-only inspection calls, and clear that client's delta baseline after `verify` so the next call never emits a false `"No change."`.
4. **Quoted token misparsing:** When parsing pruned action tags (such as `[]` or `disabled`), strip quoted labels first so a button literally titled `"Insert []"` is not dropped.
5. **Misleading settle claims:** If post-action folding uses a fixed delay (e.g., 250 ms), label it honestly and tell the agent to wait/re-read before repeating input on empty deltas.
6. **Compaction recovery:** Every delta header must tell the agent how to request the full snapshot (`tree: "full"`).

## 3. Measurement Integrity

- Measure BEFORE and AFTER with the exact same scanner/tokenizer on the real output surface (live `tools/list` daemon, real compiled CLI binary, real formatter code).
- Do not extrapolate savings from a different encoding (e.g., assuming pretty JSON when production emitted compact JSON).
- After reinstalling any local daemon or CLI binary, restart it cleanly and verify the running process actually serves the updated schema/version before measuring.
- Report every skipped or unrun check as `not measured`.
