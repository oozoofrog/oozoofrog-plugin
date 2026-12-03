# Diagnostic Checks and Prescriptions

Rank work by recurring token impact per real user workflow: **(schema rent + per-task doc bundle + repeated call outputs + vision tokens)**.

## 1. Skill and Reference Load Budget

- **Warn thresholds:** `SKILL.md > 4,500` chars (`high > 8,000`), single `references/*.md > 12,000` chars (`high > 20,000`), single-task bundle (`SKILL.md` + largest ref) `> 16,000` chars.
- **Prescription:**
  - Keep `SKILL.md` as a short entry router: overview, task→reference table ("Read ONLY the one reference for your task"), and non-negotiable safety rules.
  - Split monolithic manuals (e.g., 30–40 KB `operations.md`) into one file per tool or workflow surface; keep the old filename as a short routing index if external links target it.
  - Move one-time setup, troubleshooting, and rare recipes out of `SKILL.md` into `references/setup.md`.
  - Keep trigger `description:` in frontmatter byte-identical to manifests and README.

## 2. MCP `tools/list` Schema Rent

- **Warn thresholds:** total `tools/list > 12,000` chars, single tool schema `> 1,800` chars, repeated parameter boilerplate across tools.
- **Prescription:**
  - Compress prose descriptions into telegraphic imperative rules while keeping **every** tool name, parameter name, `required` list, `enum`, numeric bound, and safety/refusal statement.
  - Share common schema fragments (`tree`, `guides`, engine enums) in source helpers.
  - Remove multi-sentence worked examples from JSON Schema when `references/` already documents them.

## 3. Repeated State Dumps and Extra Round Trips

- **Smells:** Returning a full UI/DOM/AX tree on every action; forcing a separate `read`/`describe`/`page` call after every input action; repeating default action tags (e.g. `[Press]` on every button).
- **Prescription:**
  - **Stable IDs + per-client delta:** Keep monotonic, non-reused element IDs within the active scope (e.g., front window or document). Return `+` / `~` / `-` lines on repeat reads, falling back automatically to the full snapshot when scope changes, order changes, >40% lines change, or the delta is not shorter.
  - **Lossless default pruning:** Omit redundant default capability markers on roles that imply them, and explicitly mark exceptions (e.g. `[]` for no actions) so no semantic bit is lost.
  - **Action folding:** Add opt-in boolean flags (`read: true`, `describe: true`) on mutating actions to append the post-action delta in one round trip. Document any fixed settle delay honestly.
  - **Compaction recovery:** Include an explicit recovery hint (`tree: "full"`) in every delta header.

## 4. Duplicate Payloads and Pretty-Printed CLI Output

- **Smells:** `structuredContent` plus identical raw JSON in `content[0].text`; `JSONSerialization` `.prettyPrinted` / `json.dumps(..., indent=2)` / `JSON.stringify(..., null, 2)` in agent-consumed CLI output.
- **Prescription:**
  - Keep full `structuredContent` for structured MCP clients; replace duplicate raw JSON in `content[0].text` with a concise human/LLM-readable summary (verify no downstream parser requires JSON in `text` first).
  - Switch agent-consumed CLI JSON to compact single-line output (`withoutEscapingSlashes` / `separators=(",",":")`), preserving every key and schema contract.

## 5. Vision / Screenshot Token Cost

- **Formula:** `ceil((width * height) / 750)` vision tokens (rough order-of-magnitude budget).
- **Smells:** 2× Retina screenshots sent to an agent whose input actions use 1× CSS or logical point coordinates (4× pixel waste); PNG base64 where JPEG suffices.
- **Prescription:**
  - Downscale Retina captures to 1× logical/CSS pixels when coordinates map 1:1 to CSS/points (saves 75% vision tokens).
  - Prefer JPEG over PNG for natural UI screenshots unless lossless alpha/exact pixel comparison is required.
  - Instruct agents to read text trees/DOM first and request screenshots only for visual layout, color, or non-accessible views.
