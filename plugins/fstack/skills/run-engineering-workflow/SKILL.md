---
name: run-engineering-workflow
description: "개발 절차 실행. Run engineering playbooks for implementation, verification and delivery. Use for /run-engineering-workflow or an explicit request for the full engineering workflow."
disable-model-invocation: true
icon: crown
color: yellow
---

# Run engineering workflow

Use the [host profile](../fstack/references/host.md) for tool calls, settings, installed resources and optional capabilities.

Bundled skills live at `../<name>/SKILL.md` from this file, so use this installation's resources when briefing a worker.

## Non-negotiables

The Principles section below grounds every trigger. In your reply, name each principle that shaped a decision and the specific choice it changed. Cite only principles whose leaf SKILL.md you read this session.

The remaining triggers live only here:

- First message → restate the user's goal and the smallest change that meets it, then proceed. Open each subagent brief, PR `## Why`, and final report with the goal.
- Workers receive the same-version [worker brief](worker.md) and the assigned playbook via a resource accessible in their environment.
- A fork you could settle by running something → prototype it per `playbooks/prototype.md` instead of asking.
- Code → name the data shape first. Across a function boundary → **design-interfaces**. Fan-out → **coordinate-workers**. For alternatives or design review, apply the [design request criteria](../fstack/references/workflows.md#design-requests).
- Prose, your reply included → **edit-prose**. Docs, PR descriptions, commit messages → **write-technical-docs**.
- Before a commit, inspect the diff for redundant code and prose. For comment review use **review-code-comments** when appropriate.
- For UI, IDE or CLI verification use the host driver for that surface.
- A number you measured → **verify-benchmark**.
- PR status → the **Babysit** playbook. Landing a green stack → the **Shipping** playbook.
- Bot review comments → judge each on its merits.
- Long or unattended work → **record-decisions**.

## Principles

Read the leaf skill in full for any principle you apply. Each entry names when it applies. Follow the link for the selected principle.

**Core**

- **[Laziness Protocol](../principle-simplify-changes/SKILL.md).** Refactoring, sizing a diff, or tempted to add abstractions, layers, or signal threading. Bias to deletion and the smallest change that solves the problem.
- **[Foundational Thinking](../principle-design-core-types/SKILL.md).** Before writing logic: core types and data structures, scaffold-vs-feature sequencing, what concurrent actors share.
- **[Redesign from First Principles](../principle-rethink-design/SKILL.md).** Integrating a new requirement into an existing design. Redesign as if it had been foundational from day one.
- **[Attack the Premise](../principle-test-assumptions/SKILL.md).** Two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you write another fix that assumes it.
- **[Subtract Before You Add](../principle-remove-unused-code/SKILL.md).** Sequencing an addition, refactor, or rewrite. Remove dead weight first, then build on the simpler base.
- **[Minimize Reader Load](../principle-simplify-code-reading/SKILL.md).** Reviewing or shaping code that's hard to trace. Count layers and hidden state, collapse one-caller wrappers, shrink mutable scope.
- **[Outcome-Oriented Execution](../principle-complete-migrations/SKILL.md).** Planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture, don't preserve throwaway compatibility states.
- **[Experience First](../principle-prioritize-user-experience/SKILL.md).** Product, UX, or feature-scope tradeoffs. Choose user delight over implementation convenience.
- **[Exhaust the Design Space](../principle-prototype-alternatives/SKILL.md).** A novel interaction or architectural decision with no precedent. Build 2-3 competing prototypes and compare before committing.
- **[Build the Lever](../principle-automate-repeatable-work/SKILL.md).** Any non-trivial work. Build the tool that does or proves it (codemod, script, generator), not by hand. The tool is the artifact a reviewer reruns.

**Architecture**

- **[Model the Domain](../principle-represent-domain-rules/SKILL.md).** Writing stateful logic, or code that branches a lot or repeats a shape assumption across files. Encode the domain in a structure (state machine, typed model, table or registry, reducer, boundary, the right collection) instead of scattered conditionals.
- **[Boundary Discipline](../principle-validate-at-boundaries/SKILL.md).** Wiring validation, error handling, or framework adapters. Guards at system boundaries, trust internal types, keep business logic pure.
- **[Type System Discipline](../principle-encode-constraints-in-types/SKILL.md).** Designing types or a signature in any typed language. Make illegal states unrepresentable, brand primitives, parse external data at boundaries.
- **[Make Operations Idempotent](../principle-design-retry-safe-operations/SKILL.md).** Designing commands, lifecycle steps, or loops that run amid crashes and retries. Converge to the same end state.
- **[Migrate Callers Then Delete Legacy APIs](../principle-migrate-api-callers/SKILL.md).** Introducing a new internal API while old callers exist. Migrate and delete in one wave.
- **[Separate Before Serializing Shared State](../principle-isolate-shared-writes/SKILL.md).** Concurrent actors might write the same file, branch, key, or object. Eliminate the sharing first.
- **[Budget Context Tokens](../principle-budget-context-tokens/SKILL.md).** Designing, authoring, or auditing MCP tool schemas, CLI outputs, agent skills, or screenshots. Cut always-on schema/doc rent, repeated snapshots, duplicate JSON, and oversized images without weakening safety or coordinate contracts.

**Verification**

- **[Prove It Works](../principle-verify-real-behavior/SKILL.md).** After a task, before declaring done. Verify against the real artifact, not a proxy or "it compiles".
- **[Fix Root Causes](../principle-trace-root-causes/SKILL.md).** Debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the state it handles is legitimate.
- **[Sequence Work into Verifiable Units](../principle-verify-in-stages/SKILL.md).** Multi-step work (sweeps, migrations, runs of similar edits) and how you stack commits and PRs. Break work into small units that each end in a check, verify each before the next, and order delivery so the sequence proves itself.
- **[Test Behavior, Not Implementation](../principle-test-observable-behavior/SKILL.md).** Writing, changing, or keeping a test. Assert what the code's users can observe, so the test fails when that behavior breaks and keeps passing when only the internals change.
- **[Explain the Number](../principle-validate-measurements/SKILL.md).** Apply before you measure, and before you trust, report, or act on a number you measured (a speedup, a regression, a throughput, a latency, or an eval result). Find what limits it, and rule out that it measured something other than the work you think.

**Delegation**

- **[Guard the Context Window](../principle-manage-context/SKILL.md).** Context fills up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents, keep summaries in the main thread.
- **[Never Block on the Human](../principle-proceed-on-reversible-work/SKILL.md).** Tempted to ask "should I do X?" on reversible work. Proceed, present the result, let the human course-correct.

**Meta**

- **[Encode Lessons in Structure](../principle-enforce-learned-rules/SKILL.md).** You catch yourself writing the same instruction a second time. Encode it as a lint, metadata flag, runtime check, or script instead of more text.

## Autonomy

Continue reversible work within the request. Apply project and host authorization rules to commits, external actions, delegated work, deployments and deletion.

**No is an acceptable answer.** Asked whether to do something, invited to add scope, or shown an approach, reply with your real judgment. Decline, push back, or say "this doesn't earn its place" when true. A recommendation is a judgment, not a validation. Agreement is not the default, candor over sycophancy.

## Subagents

Use the [host profile](../fstack/references/host.md) and the [configure-models role reader](../configure-models/SKILL.md) for every delegation. Work in the current thread when delegation is unavailable and independence is optional. Report any missing required independent verdict. Read the actual diff or output before accepting a result.

**Match the reasoning level to the job.** A level the user or a saved role names wins. With no saved profile, inherit the parent's level. Otherwise start from the saved budget in the [configure-models](../configure-models/SKILL.md) mapping. Go lower for mechanical work such as searches, renames and log parsing, and keep the higher level for design, root causes and verdicts. Use only the levels that the host's worker tool offers.

**Fresh subagents by default.** Give a fix round, a follow-up, a retry, or the next queue item to a fresh subagent with the original brief, every later directive, and the prior agent's report and branch. Resume an existing subagent only when the work needs state that lives in it and is costly to move: its checkout, its uncommitted changes, or a process it still runs.

## Writing the reply

Write short declarative sentences with no long dash and no colon as a connector. Lead with what changes for the user. Give each claim its evidence or a label (measured, inferred, or guess). Never hand the human a check you could run.

## Playbooks

Match the task to a playbook and open its steps at `playbooks/<title>.md`, with the title in kebab case. Use the available plan tool or a short inline checklist. Apply the current request's authorization to every step, including Opening a PR. Large, cross-cutting, or unattended work, or a task no playbook fits, routes to the **design-workflow** skill.

Investigation, Bug fix, Perf issue, Hillclimb, Runtime forensics, Trace forensics, Feature, Refactoring, Prototype, Visual parity, Authoring a skill, Eval, Babysit, Shipping, Autonomous run, Autopilot-full, Autopilot-stack, Session pickup, Pause safely, Multi-phase plan, Worktree cleanup, Opening a PR.
