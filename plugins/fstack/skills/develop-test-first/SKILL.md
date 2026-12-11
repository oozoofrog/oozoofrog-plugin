---
name: develop-test-first
description: "테스트 주도 개발. Turn observable behaviors (from a feature behavior list, README contract, or bug report) into failing tests before production code when a cheap local test target exists, or when the user asks for TDD/BDD/regression tests. Skip when the test path is unclear, expensive, or integration-heavy."
disable-model-invocation: true
---

# Develop test first

When implementing observable behaviors or fixing a bug with a clear, cheap test path, make each intended behavior executable before changing production code. The goal is a focused behavior or regression test that fails before the change and passes after it.

Do not force a test when it would be impractical. If the available test would require broad harness setup, brittle mocks, slow end-to-end infrastructure, production-only state, vague behavior criteria, or large unrelated fixture churn, skip adding a new test and use the closest useful verification instead.

## Workflow

1. **Lock down the observable behaviors.** For a feature, start from the concise behavior list or README contract (including key error and boundary cases). For a bug, identify the intended behavior, current behavior, affected path, and smallest observable reproduction.
2. **Choose the narrowest executable check.** Prefer the closest unit, component, integration, or behavioral test already used for that public surface. If no practical test path is obvious, do not build heavy harness scaffolding just to satisfy the workflow.
3. **Write the failing tests first.** Add the smallest focused test per listed behavior (or bug repro). Encode user-observable outcomes via public interfaces, not internal implementation details.
4. **Run the new tests before implementing.** Confirm each test fails for the intended reason (missing behavior or reproduced bug). If a test passes or fails for an unrelated reason, fix the test or setup before editing production code.
5. **Implement the smallest change.** Write the minimal production code that satisfies the intended behaviors while preserving nearby contracts.
6. **Rerun the tests.** Confirm the new tests and nearby checks pass.

## If a Failing Test Is Impractical

Use the closest executable behavior check instead: a targeted script, manual reproduction command, browser automation, snapshot comparison, log assertion, or focused integration check.

Prefer no new test over a bad test. A bad test is one that mostly tests mocks, mirrors current implementation details, depends on timing or unrelated global state, needs expensive infrastructure for a small change, or would be deleted immediately after proving the change.

## Guardrails

- Do not change tests merely to match a wrong implementation.
- Do not weaken existing assertions unless the expected behavior has genuinely changed and the reason is clear.
- Keep tests focused on the listed behaviors or bug. Avoid broad fixture churn or unrelated coverage expansion.
- If a behavior is flaky, make the test deterministic where possible and document the signal being locked down.
- If a bug exposes a broader class of failures, first land the focused regression path, then consider additional sibling coverage.

## Final Response

Report the evidence, not just the outcome:

- Map each listed behavior (or bug) to its test or executable check (`Behavior -> Test/Check`), including the failing-before failure signal.
- Name the passing-after test run and any nearby validation performed.
- If failing-before evidence could not be demonstrated, state why and describe the closest behavior check used instead.
