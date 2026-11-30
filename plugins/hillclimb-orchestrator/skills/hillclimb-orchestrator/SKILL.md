---
name: hillclimb-orchestrator
description: "General-purpose and metric-hillclimbing multi-agent orchestration using a readable orchestrator (such as Antigravity Gemini 4 Neon or Claude Opus) to supervise specialized high-capability workers on Codex (GPT 6.2 Astra), Claude Fable (claude-fable-5-2), or Antigravity (Gemini 4 Carbon). Supports two modes: (A) Hillclimb Mode for measurable metric/benchmark/latency/test optimization with eval verification, scoreboard check-ins, and Moonshot workers; and (B) General Orchestration Mode for feature implementation, deep debugging, large refactors, parallel fan-out, and cross-model implement+review pipelines with acceptance criteria and readable progress boards. Use whenever the user wants to orchestrate Codex/Astra, Claude Fable (페이블), or mixed workers without talking to raw worker threads directly. Skip for trivial one-step lookups or tiny edits that do not need workers."
---

# Universal & Hillclimb Orchestrator (Astra · Fable · Antigravity)

Keep a coherent, high-readability **Orchestrator** as the sole human interface, while dispatching specialized high-capability **Workers** (`codex` / `claude-fable` / `antigravity`) in isolated workspaces. The user talks only to the Orchestrator; the Orchestrator translates goals into tight specs, steers workers when they drift, and reports clean tables instead of opaque worker logs.

## Choose Mode First

| Signal | Mode | Core Contract | Optional Parallel Booster |
|---|---|---|---|
| Clear scalar metric / benchmark / latency / build speed / score | **Mode A: Hillclimb** | Locked, sound eval command + baseline + target | **Moonshot Worker** (unorthodox paradigm-shift hypotheses) |
| Feature delivery, deep bug hunt, multi-file refactor, audit, parallel slices | **Mode B: General Orchestration** | Acceptance criteria ("Done means") + disjoint ownership + build/test checks | **Challenger / Reviewer Worker** (independent cross-model code & risk review) |

*(A task can combine both—e.g. Mode B to build a feature + Mode A to optimize its hot path.)*

## Core Roles & Backends

Run [scripts/check-hillclimb-quota.py](./scripts/check-hillclimb-quota.py) before choosing or fanning out workers.

| Backend Label | Orca `worker-start` Flags | Quota Signal | Best Fit |
|---|---|---|---|
| **Codex (Astra)** | `--agent codex --model gpt-6.2-astra --effort high` | `codex.weekly` | Relentless metric hillclimbing, systems/algorithm work, focused implementation slices |
| **Claude Fable** | `--agent claude --model claude-fable-5-2 --effort high` *(fallback: `claude-fable-5-1` or `fable`)* | `claude.fableWeekly` & `claude.weekly` | Deep architectural refactors, hard root-cause debugging, high-leverage Moonshots & adversarial code reviews |
| **Antigravity** | `--agent antigravity` *(e.g. Gemini 4 Carbon / Neon)* | `gemini-5h` & `gemini-weekly` | High-headroom parallel fan-outs, research/audit slices, or when Codex/Fable weekly limits are tight |
| **Cross-Model Pair** | e.g. `gpt-6.2-astra` + `claude-fable-5-2` | Both checked | Main + Moonshot (Mode A) or Implementer + Independent Reviewer (Mode B) |

### Quota & Selection Rules
1. **Respect explicit user choice** (e.g. "페이블로 돌려줘" → Claude Fable; "코덱스로 돌려줘" → Codex Astra).
2. **Never silently fan out into an exhausted bucket**: if a backend's remaining weekly quota (`fableWeekly` for Fable, `codex.weekly` for Codex, `gemini-weekly` for Antigravity) is `<= 10%`, report the observed remaining percentage and propose the highest-headroom alternative.
3. **Avoid parallel fan-outs on `<= 20%` remaining**; route multi-worker slices to the capable backend with the highest headroom.

---

## Mode A — Hillclimb Optimization (Metric-Driven)

### A1. Define Objective & Audit the Eval (Mandatory Gate)
**Never start a hillclimb worker before verifying the eval is sound.**
1. Lock down: primary metric & direction (`↑`/`↓`), hard invariants (tests, accuracy floor, memory/time caps, forbidden edits), and reproducible baseline.
2. Audit the eval harness for determinism and reward-hacking holes; mark the eval **read-only** in the worker contract.

### A2. Launch Main Hillclimb Worker
Use [references/prompt-templates.md](./references/prompt-templates.md) (Sections 1–2):
- Dispatch via `orca orchestration worker-start --worktree new-child --repo <project> --keep-open` (add `--item <n>` from a bot chat).
- End your turn after dispatch—never poll in a loop; Orca wakes you on worker reports.

### A3. Periodic Scoreboard Check-Ins & Steering
- Translate worker progress into the **Supervisor Scoreboard** (`Target | Baseline | Current Best | Δ vs Prev | Gap | Status`; Section 5).
- Audit for drift, eval tampering, or overfitting; steer via `orca orchestration send --to dispatch:<id>` (Section 4).

### A4. Moonshot Worker (Break Plateaus or Explore Leaps)
- Launch a separate `--worktree new-child` worker explicitly told to be **unreasonably ambitious and test unorthodox hypotheses** (Section 3), ideally on a complementary backend (e.g. Astra + Fable).
- Fold validated mechanisms into the Main worker via steering.

### A5. Independent Verification & Delivery
- Verify `git diff --stat` (no eval weakening), re-run the locked eval & test suite independently on the winning commit, and report Baseline → Best → Δ + remaining caveats (keep changes local unless push/PR was approved).

---

## Mode B — General Orchestration (Feature · Debug · Refactor · Fan-Out)

### B1. Define Scope & Acceptance Contract
Before dispatching workers, align on:
1. **Goal & Non-Goals**: exact user-visible outcome and what stays untouched.
2. **Acceptance Criteria ("Done means")**: concrete verification commands (build, unit/integration tests, typecheck, lint, runtime check).
3. **Topology** (pick the simplest one that fits):
   - **Single Deep Worker**: one cohesive complex bug, feature, or refactor (Astra or Fable).
   - **Parallel Fan-Out**: 2+ **disjoint** workstreams (separate modules/files/platforms/investigation angles) with explicit non-overlapping file ownership.
   - **Staged Pipeline**: Research/Design → Implement → Independent Review/Verify → Fix.

### B2. Dispatch Worker(s) with Tight Briefs
Use [references/prompt-templates.md](./references/prompt-templates.md) (Sections 1, 6, 7):
- Give each worker its own `--worktree new-child --repo <project>` (use existing checkout only when preserving uncommitted work for a single worker).
- Specify exact **file ownership boundaries**, **acceptance checks**, **local-only rule** (no push/PR/deploy unless explicitly approved), and **concise report format**.
- End your turn after launching workers; let Orca wake you as each finishes or hits a blocker.

### B3. Readable Progress Board & Active Steering
- Report status to the user with the **General Orchestration Progress Board** (`Workstream | Backend | Scope / Worktree | Status | Verified Checks | Next`; Section 9)—never dump raw worker chatter.
- When a worker drifts out of scope, gets stuck, or misses a constraint, steer it cleanly via `orca orchestration send --to dispatch:<id>` (Section 4).
- When the user changes direction, translate it for only the affected worker(s).

### B4. Independent Challenger / Cross-Model Review (Recommended for Risky Work)
- For non-trivial changes, spin up an independent **Reviewer / Challenger worker** (Section 8)—ideally on a **different backend** than the implementer (e.g. Claude Fable reviewing Codex Astra's diff, or Codex Astra auditing Claude Fable's diff).
- Focus the reviewer strictly on correctness, regressions, edge cases, concurrency/security bugs, and unnecessary bloat; route real findings back to the implementer via `send`.

### B5. Integration, Verification & Delivery
- Reconcile/merge worker branches cleanly in order when fanning out (never drop work silently).
- Confirm all acceptance checks ran and passed on the final integrated state; explicitly state anything not verified.
- Report a crisp summary of what changed, verification results, and ready next actions (keeping work local unless push/PR was authorized).

---

## Non-Orca Fallback & Guardrails
- Outside Orca, use native subagents (`invoke_subagent`) or standalone CLIs (`codex exec -m gpt-6.2-astra ...`, `claude -p --model claude-fable-5-2 ...`) with the same contracts from [references/prompt-templates.md](./references/prompt-templates.md).
- **Skip this skill** for trivial single-turn Q&A, quick file lookups, or tiny edits that do not need delegated workers.
