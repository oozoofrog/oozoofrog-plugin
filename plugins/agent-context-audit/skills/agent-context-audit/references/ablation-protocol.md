# Blinded Ablation Protocol (Claude & Gemini)

Read this reference before entering Phase 3. Do not start replicate runs until Gate 2 is approved.

## 1. Task Selection & Objective Rubric

Pick **1 to 2 representative real tasks** from the repository's history or active backlog (not toy formatting tasks):
- Each task must have a deterministic automated verification layer (unit tests, distribution/schema probes, build/type checks, or stress fixtures).
- Define a point-based rubric (for example, 0–10 or 0–20 points) split into:
  - **Automated probe score** (pass/fail checks weighted explicitly), and
  - **Blinded judge rubric** (correctness of edge cases, adherence to repo invariants, absence of regressions or dead code).
- Run Condition A once first. If it already scores at the top or the bottom of the rubric, pick another task, because this one cannot show a difference.
- Add a negative-control task when the text could trigger on, or bloat, unrelated work.

## 2. Pre-Registered Prune Rule

Write down and freeze the decision rule **before** running the first replicate. Examples:
- **Standard rule:** Drop the larger text set unless its median total score beats the smaller text set by **at least 2 points** AND its automated probe pass rate is not worse.
- **Tie-breaker:** On equal medians or smaller gains (< 2 points), always keep the smaller text set.
- **Spread:** Report a gap that falls inside the replicate spread as inconclusive, not as a gain.
- Record the exact rule, the exclusion rule for contaminated runs, rubric weights, task prompts, and base commit SHA in the eval plan before execution.

## 3. Clean Condition Commits & Worktree Isolation

Create three clean commits from the **same base SHA** that differ **only** in the agent-facing text under test (no code or test differences):

| Condition | What is present in the worktree |
| --- | --- |
| **A (Full)** | Current full root instructions (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), rules, skills, and architecture/spec docs |
| **B (Domain-only)** | Pruned domain-specific judgment calls only (generic engineering advice and code-restating prose removed; skills trimmed or excluded as defined in the plan) |
| **C (Minimal)** | Minimal root instructions only (0 skills, 0 extra rule/spec docs) |

Run **3 fresh isolated replicates per condition** (9 runs per task, 18 for 2 tasks) in separate temporary `git worktree` directories outside the main working tree:
- **Claude Code runners:** Use fresh non-interactive runs with session persistence disabled and project-only settings where supported so global user rules or auto-memory do not leak across conditions. Record the exact CLI flags used.
- **Gemini CLI / Antigravity runners:** Use fresh isolated sessions/workspaces per replicate. Because host system prompts or global user rules may still inject user-level guidance, log what was injected at startup and verify identical global context across A, B, and C.
- **No cross-run contamination:** Never reuse a session, branch, or build cache that leaks prior notes or diffs between replicates.

## 4. Transcript Leak Audit

After all replicates finish, inspect every run's tool-call transcript before grading:
1. List every repo doc/rule/skill file the agent **explicitly opened** (`Read` / `read_file` / shell read).
2. Separate **actively opened** files from files **passively injected** into the system prompt (such as root `AGENTS.md`/`CLAUDE.md`/`GEMINI.md` via host built-ins like `cc-plugin-agents-md@builtin`, or global user rules). Distinguish host built-in plugins identical across A/B/C from user-installed plugins or skills.
3. Flag any **leak**:
   - A Condition C run reading an untracked or external copy of a pruned skill/doc.
   - Global user instructions explicitly giving away a repo-specific rule under test.
   - An agent reading git history (`git log`/`git show`) to recover deleted docs from Condition A.
4. Disqualify contaminated runs and either re-run cleanly (with history truncated to a single squashed base commit per condition) or mark the comparison inconclusive.

## 5. Blinded Grading & Hardening

Use `scripts/ablation_kit.py` (`prepare-squashed`, `audit-transcript`, `pack-blind`, `scorecard`) so diff anonymization, code-first truncation priority, leak detection, and prune-rule math stay deterministic.

Prepare an anonymized grading packet for each replicate:
1. Assign a random opaque ID (`run-01`, `run-02`, …) and store the `run-id -> (condition, replicate)` mapping separately until grading finishes.
2. Generate `git diff <condition-base>..HEAD` **excluding** any edits to the agent-facing text under test (if any occurred, log them separately as a protocol violation). Prioritize code, test, script, and manifest diffs ahead of bulky docs when applying a character budget, and list any truncated files explicitly in the packet header so implementation files are never silently dropped.
3. Strip branch names, commit SHAs, timestamps, author/model names, worktree paths, and agent self-narratives.
4. Provide to a **separate judge model** (prefer cross-provider: Gemini judging Claude runs or Claude judging Gemini runs):
   - the task prompt,
   - the anonymized implementation diff + built artifacts,
   - the automated probe/test command outputs, and
   - the frozen rubric.

   For pairwise comparisons, judge twice with the order swapped, count a flipped verdict as a tie, and check whether the winners are simply longer.
5. **Hard rule:** Never self-grade in the same conversation that produced the edits or knows the condition mapping. If no separate judge or isolated runner is available, stop before scoring, report the exact environment blocker, and emit the harness/rubric for offline execution.
6. After unblinding:
   - Compute per-condition median, min/max, and automated probe pass rate. Report all assigned runs first, then the slice without disqualified runs.
   - List every doc/rule/skill opened in 0 replicates.
   - Apply the pre-registered prune rule mechanically.
   - Convert every recurring failure mode observed across replicates into a deterministic test, type constraint, or linter rule—never into new prose.
