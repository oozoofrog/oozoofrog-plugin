# Universal & Hillclimb Orchestrator — Prompt & Command Templates

## 1. Backend Launch Recipes (Orca)

Always check live quotas first (run from the installed skill directory):
```bash
python3 ./scripts/check-hillclimb-quota.py
```

### Codex (GPT 6.2 Astra) Worker
```bash
"${ORCA_CLI_COMMAND:-orca}" orchestration worker-start \
  --worktree new-child --repo <project> \
  --agent codex --model gpt-6.2-astra --effort high \
  --keep-open \
  --task-title "<Mode> (Astra): <short goal>" \
  --spec-file "${TMPDIR:-/tmp}/worker-spec.md"
```

### Claude Fable (`claude-fable-5-2`) Worker
```bash
"${ORCA_CLI_COMMAND:-orca}" orchestration worker-start \
  --worktree new-child --repo <project> \
  --agent claude --model claude-fable-5-2 --effort high \
  --keep-open \
  --task-title "<Mode> (Fable): <short goal>" \
  --spec-file "${TMPDIR:-/tmp}/worker-spec.md"
```
*(If `claude-fable-5-2` is unavailable for an account/org, fall back to `--model fable` or `--model claude-fable-5-1`.)*

### Antigravity Worker
```bash
"${ORCA_CLI_COMMAND:-orca}" orchestration worker-start \
  --worktree new-child --repo <project> \
  --agent antigravity \
  --keep-open \
  --task-title "<Mode> (Antigravity): <short goal>" \
  --spec-file "${TMPDIR:-/tmp}/worker-spec.md"
```

### Cross-Model Pairs (Examples)
- **Hillclimb (Mode A)**: Main on `codex` (`gpt-6.2-astra`) + Moonshot on `claude` (`claude-fable-5-2`) *(or swapped)*.
- **General (Mode B)**: Implementer on `codex` (`gpt-6.2-astra`) + Independent Reviewer on `claude` (`claude-fable-5-2`) *(or swapped)*.

### Standalone Fallback (Outside Orca)
- Codex Astra: `codex exec -m gpt-6.2-astra -c model_reasoning_effort=high - < spec.md`
- Claude Fable: `claude -p --model claude-fable-5-2 < spec.md`

---

## 2. Mode A — Main Hillclimb Worker Spec Template

```markdown
# Task: Hillclimb <Metric Name>

## Objective
Optimize `<PRIMARY_METRIC>` from baseline `<BASELINE>` toward `<TARGET>` (direction: <higher|lower> is better).

## Locked Eval Command (DO NOT MODIFY)
Run this exact command to score every candidate:
```bash
<EXACT_EVAL_COMMAND>
```
Baseline verified on `<BASE_COMMIT>`: `<BASELINE_VALUE>`.

## Hard Invariants (Must Never Break)
- Do NOT edit the eval harness, benchmark fixtures, or weaken test assertions.
- All required tests must pass: `<TEST_COMMAND>`.
- Keep all work local (edits, builds, tests, local commits only; no push/PR/deploy).
- Additional constraints: <memory/time/API/compatibility limits>.

## Working Protocol
1. Run the eval once to reproduce baseline before editing.
2. Iterate in clean hypothesis → edit → measure → keep/revert cycles.
3. Commit each verified improvement locally with the measured score in the commit message; immediately revert regressions.
4. Stop and report when you hit `<TARGET>`, exhaust a meaningful batch of hypotheses, or plateau after <N> consecutive non-improving attempts.

## Report Format (Concise & Structured)
- **Best commit**: `<sha>`
- **Score**: `<baseline>` → `<best>` (`Δ <delta>`)
- **Experiments log**: table of `(attempt, hypothesis, score, kept/reverted, why)`
- **Top bottlenecks remaining**: 2-3 bullets for the next steering round
- **Verification**: exact eval & test commands run + results
```

---

## 3. Mode A — Moonshot Worker Spec Template

```markdown
# Task: Moonshot Exploration for <Metric Name>

## Mission
Be unreasonably ambitious and test unorthodox hypotheses to achieve a step-function jump on `<PRIMARY_METRIC>` (baseline `<BASELINE>`, target `<TARGET>`, direction: <higher|lower>). Do NOT spend time on incremental 1–3% micro-tweaks—the main worker is already handling those.

## Locked Eval Command (DO NOT MODIFY)
```bash
<EXACT_EVAL_COMMAND>
```
Hard invariants that must still hold:
- `<TEST_COMMAND>` passes (no eval tampering or assertion weakening).
- Local work only (no push/PR/deploy).

## Moonshot Directions to Explore
- Challenge core architectural assumptions (data structures, algorithm class, caching/indexing, concurrency, static precomputation, approximation bounds, etc.).
- Try at least 2–3 genuinely distinct, high-upside approaches—even ones that initially look bold or risky.
- Prototype fast, measure honestly against the locked eval, and document what worked AND what failed (and why).

## Report Format (Transferable Learnings)
- **Best prototype commit/branch**: `<sha>` (score: `<score>` vs baseline `<baseline>`)
- **Validated breakthroughs**: concrete mechanisms the Main worker can adopt cleanly
- **Disproved bold hypotheses**: what failed and why (so Main does not waste cycles)
- **Recommended next synthesis step**: how to combine the winning insight into the main implementation
```

---

## 4. Steering & Synthesis Message Template (Modes A & B)

Send via:
```bash
"${ORCA_CLI_COMMAND:-orca}" orchestration send \
  --to dispatch:<dispatch_id> \
  --subject "Steer round <k>: <focus>" \
  --body-file "${TMPDIR:-/tmp}/steer.md"
```

Template body:
```markdown
## Supervisor Steering — Round <k>
- **Current state**: <current score/gap (Mode A) or completed vs remaining acceptance criteria (Mode B)>.
- **Course correction**: <what to stop doing / constraint violated / exact focus for this round>.
- **External insight to integrate** *(Moonshot learning or Reviewer finding, if any)*: <exact mechanism/issue, file/commit reference>.
- **Next milestone**: Run `<VERIFICATION_COMMAND>` and report updated commit SHA + concise summary.
```

---

## 5. Mode A — Supervisor Check-In Scoreboard (User-Facing)

```markdown
### Supervisor Check-In — <HH:MM> (Δ vs <prev check-in>)

| Track / Metric | Target / #1 | Baseline | Current Best | Δ vs Prev | Gap to Target | Worker & Status |
|---|---|---|---|---|---|---|
| `<metric>` | `<target>` | `<base>` | **`<best>`** (`<sha>`) | `<+x / -x>` | `<gap>` | Main (`codex/astra` or `claude/fable`): running · Moonshot: <status> |

- **Key change since last check-in**: <1-2 plain sentences>
- **Steering applied**: <what was redirected or folded in from Moonshot>
- **Next step**: <what happens next>
```

---

## 6. Mode B — General Orchestration Worker Spec Template

Use for feature implementation, root-cause debugging, refactoring, or one slice of a parallel fan-out:

```markdown
# Task: <Concise Deliverable Title>

## Goal
<1-3 sentences describing the exact behavior/outcome to deliver.>

## Scope & Ownership Boundaries
- **In scope (you own)**: `<paths/modules/symbols>`
- **Out of scope (do NOT modify)**: `<shared files owned by other workers or untouched subsystems>`
- **Local work only**: edits, builds, tests, and local commits only; no push, PR creation, or deploy unless explicitly instructed.

## Acceptance Criteria ("Done Means")
1. <Concrete observable behavior or invariant (normal, error, or boundary case)>
2. <Concrete observable behavior or invariant (normal, error, or boundary case)>
3. Each new or changed observable behavior is backed by a non-tautological executable test (or an explicitly justified live check when a local test is impractical).
4. All required checks pass:
```bash
<BUILD_TEST_LINT_COMMANDS>
```

## Report Format (Concise & Structured)
- **Summary**: what changed and why (3-5 bullets max)
- **Commit / Diff**: `<sha>`, modified files list
- **Verification**: `Behavior -> Test/Check -> Pass/Fail` mapping + exact commands run
- **Risks / Not Verified**: any edge cases, blockers, or checks skipped
```

---

## 7. Mode B — Parallel Fan-Out Rules

Before spawning 2+ parallel workers in Mode B:
1. **Partition file ownership cleanly**: no two parallel workers should edit the same file. If a shared interface/type file must change, land it in Stage 1 first, then fan out Stage 2 from that commit (`--base-branch <stage1-branch>`).
2. **Isolate workspaces**: every parallel worker gets its own `--worktree new-child`.
3. **Match backend to slice**:
   - Complex architecture / tricky concurrency / cross-cutting refactor → `claude` (`claude-fable-5-2`)
   - Heavy systems / implementation / test-writing throughput → `codex` (`gpt-6.2-astra`)
   - Broad codebase research / independent audit / high-headroom slice → `antigravity`
4. **Integrate in deterministic order**: cherry-pick or merge one slice at a time into the integration branch, running tests after integration.

---

## 8. Mode B — Independent Challenger / Cross-Model Reviewer Spec Template

```markdown
# Task: Independent Code & Risk Review of <Branch / Commit / PR>

## Context
Review commit range `<BASE>..<HEAD>` (or worktree `<PATH>`) against the acceptance contract:
- <Acceptance criterion 1>
- <Acceptance criterion 2>

## Review Focus (Read-Only)
Do NOT edit files or commit changes. Inspect both the diff and surrounding callers/contracts for:
1. **Correctness & Edge Cases**: broken invariants, nil/boundary bugs, silent fallbacks, race conditions.
2. **Security & Data Safety**: auth/permission bypasses, leaked secrets, destructive state transitions.
3. **Test & Verification Gaps**: acceptance behaviors lacking 1-to-1 executable test/check coverage, tautological assertions that mirror implementation, mocked-away boundaries, or flaky assumptions.
4. **Scope & Simplicity**: out-of-scope edits, dead code, unnecessary abstractions.

## Report Format
- **Verdict**: `APPROVE` | `REQUEST_CHANGES`
- **Blocking Findings** (ordered by severity): `path:line` — what breaks, why it matters, minimal concrete fix.
- **Non-blocking Notes**: brief optional improvements (max 3).
- **Verified Checks**: what you actually inspected or ran (and what you did not).
```

---

## 9. Mode B — General Orchestration Progress Board (User-Facing)

```markdown
### Orchestration Status — <HH:MM>

| Workstream / Slice | Worker (Backend) | Ownership / Worktree | Status | Verified Checks | Blocker / Next |
|---|---|---|---|---|---|
| `<slice 1>` | `dispatch:<id>` (`codex/astra`) | `src/core/*` (`child-1`) | Done (`<sha>`) | build ✓ · unit ✓ | Ready for review |
| `<slice 2>` | `dispatch:<id>` (`claude/fable`) | `src/ui/*` (`child-2`) | Working | — | Awaiting report |
| `Cross-Model Review` | `dispatch:<id>` (`claude/fable`) | Read-only diff | Pending | — | Starts after Slice 1 |

- **Completed since last update**: <1-2 plain sentences>
- **Steering / Decisions needed**: <none or concrete choice for user>
```
