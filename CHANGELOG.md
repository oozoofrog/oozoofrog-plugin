# Changelog

## dev-sns-launch 0.2.0

- **Breaking:** `sns_guard.py check` now rejects an `hn` or `geeknews` draft unless it has `"authored_by": "human"`. A `reply` draft must now name its `site` from a fixed list, and the same rule applies when the site is one of these two. The guard reads the mark; it cannot detect who wrote the text. [Hacker News](https://news.ycombinator.com/newsguidelines.html) forbids generated and AI-edited text, and [GeekNews](https://news.hada.io/guidelines#ai-agent-policy) forbids posts and comments that an AI agent writes or submits automatically. The skill now gives the owner facts and check results for these two sites, and the owner writes and submits the text. Earlier versions wrote Show HN and Show GN drafts.

## fstack 3.0.0 & project-wiki 0.1.2

- **Breaking:** remove `build-webhook-ui` and the Benny automations from `fstack` 3.0.0. Benny runs only in Cursor. The only provider guide of the webhook builder is for Cursor, and it told the reader to bind `0.0.0.0` without the authorization that the skill requires. They remain available in upstream pstack. The other direct commands keep their names.
- Hide the 58 specialist skills of `fstack` from the Codex skill list. Codex ignores `disable-model-invocation` and shortens every description when the list grows too long, so each hidden skill now has an `agents/openai.yaml` with `allow_implicit_invocation: false`. In a Codex 0.180.0 session with 174 listed skills, the policy on the 59 skills of 2.3.0 cut the `fstack` entries from 61 to 2 and lengthened the shortened descriptions of all Plugins from about 35 to about 100 characters. Direct calls by name still work.
- Fix instructions that `fstack` could not follow: macOS profilers and core count in `verify-benchmark`, a language rule in `write-technical-docs` that sends Korean documents to `korean-tech-writing`, the missing reasoning-level rule that 12 steps cite, one decision-log format, the exact role name in the Refactoring playbook, and the main rule in the bodies of four principles. Session pickup and Pause safely use the `handoff` document, and a standalone refactor goes to `refactor` when installed.
- Remove two `find-workflows` references that no instruction opened.
- Add tests for skills hidden in one host only, pre-2.0 command names in instructions, and unlinked reference files.
- Update `project-wiki` to 0.1.2: name the `capture-lessons` command of `fstack` instead of its old name.

## decisions 0.4.0, agent-context-audit 0.2.0, fstack 2.3.0 & retired Plugins

- Update `fstack` to 2.3.0 from pstack 0.15.51. The [Eval playbook](plugins/fstack/skills/run-engineering-workflow/playbooks/eval.md) now scales with the change and adds preregistration, a paired control, a negative-control task, ablation of multi-part edits, a pilot run, repeat trials, deterministic checks before the judge, swapped-order pairwise judging, contamination checks and totals over all assigned runs. The recipes include `/clarify-terminology`. The Lean 4 proof charts of upstream `/statechart` are not included, because they add about 14,000 lines and require Lean 4.34.1. Upstream `/no-prose` is not duplicated: the index points to `agent-context-audit`.
- `agent-context-audit` 0.2.0 also takes the rules of `/no-prose` that it lacked: keep a guardrail until its check passes, stop before the ablation when nothing needs it, and report bytes and spread. The protocol adds a pilot run, a negative-control task and swapped-order judging. A [notice](plugins/agent-context-audit/skills/agent-context-audit/NOTICE.md) credits pstack.
- **Breaking:** merge `openai-decisions` and `jev-client` into `decisions` 0.4.0. One skill describes the shared request, exit-code and `--summary` contract once, with a reference per provider. The `openai-decisions` and `jev-client` commands, Keychain entries and `tools/jev-client` keep their names. Install `decisions@oozoofrog-plugin`, remove the two old Plugins, and rerun `tools/jev-client/Scripts/install.sh`, because a `~/.local/bin/openai-decisions` link into the old directory no longer resolves. The Jev reference now states the actual exit code of an HTTP error (`4`, not `1`).
- **Breaking:** merge `plugin-doctor` into `agent-context-audit` 0.2.0 as its token audit. `doctor_scan.py` is now `scripts/token_scan.py` with the same options and snapshot format. The routing eval that sent token compression elsewhere now expects this skill.
- **Breaking:** retire `winpilot`, `c4fy`, `model-advisor`, `high-council-implementation` and `hillclimb-orchestrator`, with their catalog entries, dedicated tests and documentation. `fstack` covers metric optimization, worker coordination and multi-model review. Published release tags remain. Existing installations stay until you remove them through your host; see [retired Plugins](docs/plugin-installation.md#retired-plugins).
- Shorten the always-loaded descriptions of `project-wiki` 0.1.1, `unslop` 0.2.1, `apple-app-design-audit` 0.1.2, `ux-flow-audit` 0.1.1, `tech-blog-writing` 0.1.2 and `model-fit-review` 0.1.1, and fail the distribution tests when a model-invocable skill description exceeds 500 characters.
- Update `model-fit-review` to 0.1.1: name model families instead of fixed versions, so the review also fits sessions on newer models.
- Update `local-ai-studio` to 0.3.2 and `tools/jev-client`: point the reference paths at `~/AI` and the default build cache at `/Volumes/InternalFast/build`, and stop with a message when that volume is missing and `JEV_CLIENT_BUILD_DIR` is unset.
- Update `dev-sns-launch` to 0.1.1: add `sns_guard.py record` for locked ledger appends and Threads and LinkedIn checks, fail closed on an unreadable profile or ledger, and block the next `help` preflight after a removed post or within 10 minutes of other activity.

## ux-flow-audit 0.1.0, interface-first-design 0.1.1 & apple-app-design-audit 0.1.1

- Add `ux-flow-audit` 0.1.0, a cross-platform skills-only Plugin (Claude Code, Codex, and Cursor marketplaces) implementing a 5-gate journey-first UX audit loop: lock existing flow scope, walk live flows via available surface drivers (`verify-<app>`, browser/simulator/desktop automation, or PTY) before reading source causes, cluster user-felt friction into 3–6 ranked themes with `observed-live` / `code-inferred` / `unreached` evidence tiers, stop at a mandatory user agreement gate (`approve` / `re-scope` / `defer` / `reject`) with zero edits before consent, and implement only approved themes with same-flow `Before -> After` re-verification. Bundles [`SKILL.md`](plugins/ux-flow-audit/skills/ux-flow-audit/SKILL.md), [`references/examples.md`](plugins/ux-flow-audit/skills/ux-flow-audit/references/examples.md), 12 routing/behavior evals (`evals/`), and distribution/token-budget tests in [`test_ux_flow_audit.py`](scripts/tests/test_ux_flow_audit.py).
- Update `interface-first-design` to 0.1.1 and `apple-app-design-audit` to 0.1.1: tighten skill descriptions across manifests, marketplaces, and `README.md` to separate single-screen UI structure and Apple HIG conformance audits from multi-flow UX friction discovery gated on user theme agreement (`ux-flow-audit`).

## fstack 2.2.1, high-council-implementation 0.1.1, hillclimb-orchestrator 0.1.1 & korean-tech-writing 0.1.1

- Update `fstack` to 2.2.1: align feature delivery with concise behavior-first / BDD contracts across [`playbooks/feature.md`](plugins/fstack/skills/run-engineering-workflow/playbooks/feature.md), [`develop-test-first`](plugins/fstack/skills/develop-test-first/SKILL.md), [`workflows.md`](plugins/fstack/skills/fstack/references/workflows.md), and [`confirm-goal`](plugins/fstack/skills/confirm-goal/SKILL.md) (lock down a short observable behavior list or README contract, design interfaces when crossing boundaries, write failing observable tests before minimal code where practical, and report a `Behavior -> Test/Check -> Result` mapping); extend [`trace.py`](plugins/fstack/skills/fstack/scripts/trace.py) with backward-compatible single-file `--spec`/`--domain`/`--plan` input and `--no-plan` (mutually exclusive with `--plan`) so lightweight README behavior tables trace directly to tests/Gherkin scenarios, with regression tests in [`test_fstack_distribution.py`](scripts/tests/test_fstack_distribution.py).
- Update `high-council-implementation` to 0.1.1: lead authored prompts in `references/workflow.md` with a short, human-auditable observable behavior list mapped to executable checks, constrain implementation direction to real architectural/compatibility boundaries, and have council reviewers flag over-specified internals or missing test paths.
- Update `hillclimb-orchestrator` to 0.1.1: require Mode B workers in `references/prompt-templates.md` to back each new or changed observable behavior with a non-tautological executable test (reported as `Behavior -> Test/Check -> Pass/Fail`) and require the independent challenger reviewer to audit 1-to-1 behavior-to-test coverage.
- Update `korean-tech-writing` to 0.1.1: recognize concise README-driven observable behavior lists in [`references/doc-types.md`](plugins/korean-tech-writing/skills/korean-tech-writing/references/doc-types.md) and avoid sprawling internal implementation prose when a short behavior list and tests suffice for a `spec`.

## unslop 0.2.0

- Add 4 multilingual Tier-1 self-explanatory meta-information rules to [`unslop_lint.py`](plugins/unslop/skills/unslop/scripts/unslop_lint.py), [`SKILL.md`](plugins/unslop/skills/unslop/SKILL.md), and [`tiers-and-workflow.md`](plugins/unslop/skills/unslop/references/tiers-and-workflow.md): `T1_META_PREAMBLE_WRAPPER` (process/edit wrappers such as `"Here is the revised version:"` or `"요청하신 톤에 맞춰 작성했습니다"`), `T1_SELF_EXPLANATORY_META_BLOCK` (unsolicited reading-time, target-audience, SEO, and method banners while preserving normal tech-doc keys like `Purpose:`/`Scope:`/`Status:`/`Version:`), `T1_META_FRAMING_LABEL` (`TL;DR`/`핵심 요약`/pacing-theater transitions), and `T1_META_PLACEHOLDER` (`[Insert ... here]`, `[여기에 ... 삽입]`, `[TODO: ...]`, `(약 N분 소요)`). Added regression tests in [`test_unslop_lint.py`](plugins/unslop/skills/unslop/tests/test_unslop_lint.py) and a 13th routing eval (`route-strip-self-meta-ko`).

## unslop 0.1.0 & fstack 2.2.0

- Add `unslop` 0.1.0, a standalone multilingual AI-slop audit, deterministic linter, and prose rewrite plugin covering 23 locales across 24 canonical tags (`en`, `ko`, `ja`, `zh-CN`, `zh-TW`, `de`, `de-CH`, `fr`, `es`, `pt-BR`, `pt-PT`, `it`, `ru`, `pl`, `nl`, `sv`, `ar`, `fa`, `he`, `tr`, `hi`, `id`, `vi`, `th`). Includes a lean `SKILL.md`, 4 progressive `references/` files (`tiers-and-workflow.md`, `locales-cjk-and-se-asia.md`, `locales-europe.md`, `locales-mena-and-south-asia.md`), a stdlib-only Python 3 linter (`scripts/unslop_lint.py`) with Markdown/blockquote masking and 3-tier co-occurrence gating, unit/CLI tests (`tests/test_unslop_lint.py`), 12 routing evals (`evals/`), and `.cursor-plugin/` marketplace support.
- Update `fstack` to 2.2.0: keep all 28 numbered rules (`3..33`) in [`edit-prose`](plugins/fstack/skills/edit-prose/SKILL.md) scoped to English with a degradation-safe text bridge to `unslop` (no cross-plugin links) and an offline language-neutral fallback; allow target-language responses in [`explain-completed-work`](plugins/fstack/skills/explain-completed-work/SKILL.md) and target-language section headings in [`opening-a-pr.md`](plugins/fstack/skills/run-engineering-workflow/playbooks/opening-a-pr.md).
- Update `dev-sns-launch` (`scripts/sns_guard.py`, `SKILL.md`, `tests/test_sns_guard.py`): run the 3 language-neutral structural checks (em-dash density `>= 3`, bolded colon bullets, emoji bullets) across all languages instead of English only, while keeping zero cross-plugin runtime dependencies.
- Tighten [`test_repo_invariants.py`](scripts/tests/test_repo_invariants.py): verify every resolved Markdown link under `plugins/<name>/skills/` stays inside its own plugin root.

## dev-sns-launch 0.1.0

- Add `dev-sns-launch` 0.1.0, a skills-only Plugin for developer SNS launches and community participation across X, Hacker News (Show HN), GeekNews (Show GN), Reddit, Product Hunt, and conversational replies. Synthesizes patterns from 6 open-source marketing skill catalogs (`coreyhaines31/marketingskills`, `aaron-he-zhu/aaron-marketing-skills`, `anthropics/knowledge-work-plugins`, `kostja94/marketing-skills`, `social-media-skills/skills`, `heygen-com/hyperframes`) and real campaign failure modes into a lean `SKILL.md`, on-demand channel/launch references, a sanitized local profile schema (`examples/profile.example.json`), and a stdlib-only Python 3 guardrail linter (`scripts/sns_guard.py`) with 15 unit tests covering preflight cooldowns/9:1 ratio/warmup/account-match gates, platform syntax/AI-slop/fact-binding/approval gates, and post-publish visibility/CAPTCHA/48h telemetry checks.

## agent-context-audit 0.1.0

- Add `agent-context-audit` 0.1.0, a skills-only Plugin for Claude and Gemini repositories that inventories unstructured agent-facing text (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTEXT.md`, Cursor/agent rules, skills, and architecture/spec Markdown docs), replaces mechanically enforceable claims with executable code, types, lints, or tests before deleting prose (Gate 1), and validates any remaining text via a pre-registered blinded A/B/C ablation protocol with transcript leak audits and a separate judge model (Gate 2). Bundles two stdlib-only Python 3 helpers (`scripts/inventory.py`, `scripts/ablation_kit.py`), unit tests, `references/ablation-protocol.md`, and 8 routing evals (`evals/`).
- Repository context audit (`scripts/tests/test_repo_invariants.py`): promoted universal checks for symlinks, personal paths/emails, all-plugin local Markdown links, tracked shebang `100755` modes, UI metadata alignment, and `README.md`/`CHANGELOG.md` coverage; pruned redundant prose from `AGENTS.md`, `.github/copilot-instructions.md`, `scripts/CONTEXT.md`, and deleted unused `docs/CONTEXT.md`; aligned legacy UI metadata and `defaultPrompt` lengths for `c4fy`, `high-council-implementation`, `korean-product-writing`, and `swift-intelligence`.

## plugin-doctor 0.1.2 & tech-blog-writing 0.1.1

Fixes from an independent review of 0.1.1 and 0.1.0.

- `plugin-doctor` 0.1.2: the live MCP probe no longer waits without limit. After it reads `tools/list`, it closes stdin, waits up to 3 s for the server to exit, kills it, waits up to 3 s again, and closes the pipes instead of reading them to EOF. Before, a child process of the server that kept stdout or stderr open could hold the scan until that child exited. The probe now also reads the server's stderr while it waits for the answer, so a server that logs more than the pipe holds (1 MiB in the test) no longer fails with a timeout. The `initialize` request reports the Plugin version from one constant, and a test checks it against both manifests. Three new tests fail on 0.1.1; the 8 plugin-doctor tests pass on Python 3.12.16, 3.13.7, 3.14.10 and 3.15.2.
- `tech-blog-writing` 0.1.1: `check_parity.py` compares table rows cell by cell, including inline code, so a value that moves to another cell is reported; it resolves reference links through the label the text uses, ignoring unused definitions and label names; it reads link addresses with one level of parentheses; it compares fenced code without dropping trailing spaces; and it counts `##` headings with up to 3 spaces of indentation. Six new tests fail on 0.1.0. The worked example no longer says that tasks met a token target it measured in characters, and no longer says the simulator screen was unchanged when the code compared accessibility trees. `SKILL.md` no longer turns a requested measurement, guide or decision post into a release note for lack of a turning point. The distribution test now fails when `check_parity.py` is missing from the Git index.

## plugin-doctor 0.1.1

Fix the live MCP probe (`doctor_scan.py --mcp-cmd`) on Python 3.12 and 3.13. The probe closed the server's stdin and then called `communicate()`, which on those versions flushes stdin first and raised `ValueError: flush of closed file`; the scan stopped with a traceback, and the distribution check failed on the CI runner (Python 3.12). `communicate()` now closes stdin itself. A new test applies the 3.12 rule on every Python version: it fails on the previous code and passes with the fix. The plugin-doctor tests pass on Python 3.12.16, 3.13.7, 3.14.10 and 3.15.2, and the full distribution suite passes on 3.12.16 with the CI flags (`-I -S -B`).

## tech-blog-writing 0.1.0

Add a skills-only Plugin for Claude Code and Codex that writes technical blog posts in Korean, English or both from release notes, commits, measurements and agent session logs. The skill builds an evidence ledger first (each figure gets a source and a level: measured, test, source, document, reported, session, inference, unknown, with the owner of a measurement recorded), states one claim with a turning point and a limits section, treats a target as intent and not a result, and checks who set a target (a brief written by an orchestrating agent is not the author's goal). It sets defaults for register, length and voice, defines the outline, and keeps first-person claims for actions the author did. It has one pass each for Korean and English and a bilingual method that writes the second post from the ledger and outline instead of translating. `scripts/check_parity.py` (Python 3, standard library) compares digit numbers in prose as a set, numbers in each table row in order, fenced code blocks (also inside lists and blockquotes), inline code, link targets and bare URLs, and the `##` heading count, and exits 0, 1 or 2. It cannot see which prose number goes with which claim, number words, units, signs or claim strength; the documentation says so. The package includes a worked example from the public Mac Pilot 1.9.0 release (ledger, Korean post, English post). The docs figures in it were counted from git at the two commits; the schema and screenshot figures are the GitHub release's, and the target and review-count figures come from agent-written session material. The pair passes the parity check. Unit tests cover the script on synthetic posts and on the example pair. Before this version, a trial by an agent that had not seen the skill, on a different release (Mac Pilot 1.7.0), and two independent reviews found the gaps now fixed. The package includes routing evals in `plugins/tech-blog-writing/evals/` for `claude plugin eval`: 6 should-fire cases (a post from a release, from session logs, a Korean and English pair, an edited draft, a debugging story, a measurement) and 6 must-not-fire cases (README polish, UI copy, plain release notes, a commit message, a literary essay, landing copy). One run per case passed 12 of 12 with only this Plugin loaded; variance and competition with other skills were not measured. A line-by-line read of the Korean and English text fixed ambiguous wording in the example posts, a rule that contradicted its own example ("up to N%"), and actor wording that the skill itself forbids. A second trial by an agent that had not seen the skill, on Mac Pilot 1.8.0, led to defaults for the canonical language and the Korean length unit, rules for a second required item, a goal stated only in the request, a published figure that has no recorded method, and when the drafting agent may build or run tests, and a Korean pattern for counts the drafting agent made. That trial confirmed the register default and the outline definition; it found no session log for 1.8.0, so session mining was not exercised on real evidence. The skill has not been run end to end from the installed Plugin, and the example posts are drafts that the Mac Pilot author has not reviewed.

## plugin-doctor 0.1.0 & fstack 2.1.0

- Add `plugin-doctor` 0.1.0, a skills-only Plugin for Claude Code and Codex that diagnoses and self-optimizes MCP servers, CLIs, and agent skills for lower LLM token usage without weakening safety rules or tests. Includes a stdlib-only scanner (`scripts/doctor_scan.py`) covering `SKILL.md`/`references/` load budgets, monolithic docs, broken local links, pretty-printed JSON, duplicate `structuredContent` payloads, PNG/Retina captures, optional live stdio MCP `tools/list` probes, and before/after snapshot diffs, backed by unit tests and safety-gate references.
- Update `fstack` to 2.1.0 by adding [`principle-budget-context-tokens`](plugins/fstack/skills/principle-budget-context-tokens/SKILL.md) (registered in `run-engineering-workflow` and `commands.ko.md`) so context-token budgeting for tools, schemas, and skills is enforced during normal engineering work.

## hillclimb-orchestrator 0.1.0

Add a skills-only Plugin for Claude Code and Codex that orchestrates Codex (`gpt-6.2-astra`), Claude Fable (`claude-fable-5-2`), and Antigravity workers under a single readable orchestrator across two modes: Mode A (metric hillclimbing with locked eval auditing, Supervisor Scoreboard check-ins, and Moonshot workers) and Mode B (general orchestration for feature delivery, root-cause debugging, refactoring, disjoint parallel fan-outs, and cross-model challenger reviews). Bundles portable prompt/command templates (`references/prompt-templates.md`) and a zero-dependency, read-only Python 3 quota readiness script (`scripts/check-hillclimb-quota.py`) with unit tests covering threshold classification, Fable effective headroom, stale snapshots, and graceful degradation when `orca` or quota mirrors are absent.

## local-ai-studio 0.3.1

Add a direct MLX-Audio Qwen3 reference for work outside the `ai` CLI: model roles in the shared `MLX-Audio` folder, the launchers, word-level forced alignment with `Qwen3-ForcedAligner-0.6B-8bit`, restoring a removed model to its original path, and how `swift-evolutions` uses these models for cloned narration and cue timing. The trigger description is unchanged.

## model-fit-review 0.1.0

Add a skills-only Plugin for Claude Code and Codex that reviews your own past sessions to build judgment on when Fable 5.2, Opus 5.5, Sonnet 5.5 or Haiku 5.5, and which effort, fits a task. It writes case cards from real episodes, runs a baseline and a held-out practice round through AskUserQuestion, writes a one-page guide that cites only round-1 cards, and optionally runs blind counterfactual replays judged by a different vendor (gate G1). Recurring method corrections are checked against existing rules; any change to CLAUDE.md, memory, settings or hooks needs approval per change (gate G2). Standard-library scripts read Claude Code logs, or a read-only snapshot of a T3 Code state DB when one exists, take a UTC date range, count only human messages (log entry fields, a documented prefix denylist, and the T3 DB as the authority when present) and distinct runs, keep injected prompts as agent-initiated runs on the timeline, take a reaction only when no other run of the thread completed first (otherwise `superseded`), never take a message on a non-Claude run as a reaction, separate reactions from messages sent during the run, exclude session commands, and group runs into episodes at a `new_topic` reaction. Hand labels win over classifier labels; exported items carry a `kind` and mask model names; classifier use needs consent (gate C0). Tests on synthetic fixtures cover these rules. The skill has not been run end to end from the installed Plugin.

## fstack 2.0.0

Rename all 35 specialist commands and 24 principle commands. Comment reviews return findings, feature requests finish with local verification, and decision logs use a local evidence check. Both entry points share the workflow index. Keep the fstack entry point and saved role keys. Update direct invocations using the [Korean command guide](plugins/fstack/commands.ko.md).

## korean-tech-writing 0.1.0

Add a skills-only Plugin for Claude Code and Codex with two skills. `korean-tech-writing` writes and edits Korean developer documents in three passes: requirement strength (five fixed Korean forms for RFC 2119 and RFC 8174 keywords, with MAY written as "…해도 된다" so that "할 수 있다" keeps its capability meaning, and an optional uppercase keyword in parentheses for traceability), sentences (ASD-STE100 principles adapted to Korean without word-count limits), and facts with explicit verification levels. `pr-suggest` posts an improvement to someone else's pull request as one COMMENT review of GitHub suggestions. Its `suggest.py` reads the base text from the head commit and splits lines on `\n` only, as GitHub does. It applies its own suggestions back to that text and stops unless the result equals the edited copy. It also stops when a range falls outside one hunk of the pull request diff (GitHub would reject the whole review), when ranges overlap, or when a file has CR line endings. It writes the review for the T3 Code `pull_request_review` tool, including the repository and number, or for `gh api`. The diff settings match GitHub's "Files changed" view (3 lines of context, hunks one line apart joined); the hunks it computed matched GitHub's for all 476 files of 18 pull requests in this repository. On a throwaway pull request, reviews posted through both the T3 tool and `gh api` landed on the expected lines and rendered as suggested changes, including a renamed file, a deletion and a block that contains a code fence. Applying suggestions with "Commit suggestions" was not tested.
## fstack 1.1.0

Use Korean or English to request a development outcome through fstack. The entry selects and combines bundled procedures, including less common methods through the specialist index. Standalone pstack and role setup are optional.

## fstack 1.0.0

Replace the fstack 0.1 router with the portable pstack skill set under the existing plugin ID. Bundle 59 workflows and principles, 22 playbooks, two worker roles, host-scoped model settings, an activity-aware worktree inventory and the optional Benny automation sources. Preserve the project journal and trace checker. Cursor, Claude Code and Codex use one skill tree.


## Unreleased

- Add `fstack` 0.1.0, a skills-only Plugin that merges ideas from pstack (Lauren Tan, MIT), tstack (Toby Lee, MIT) and dual-brain (Hanmin Kim, MIT) into one router: pace (step by default, drive on explicit grant) and spec tier (T0–T2) chosen per task, gates G1–G3, a decision ledger, 11 playbooks, 12 principles, an optional two-lens (macro and micro) review with an evidence bar for findings, a disclosed single-agent fallback, and `trace.py`. Routing and behavior cases for `claude plugin eval` ship in `plugins/fstack/evals/`. It follows project conventions for code style and delegates refactoring, handoff, orchestration and model choice to existing Plugins.

- Add `project-wiki` 0.1.0 for Claude Code and Codex, a skills-only Plugin that keeps a per-project Obsidian wiki in `_context/wiki`: one episode note per finished request with an owner-side and an agent-side retrospective, one lesson per note with an application log (`효과`: 있음 / 없음 / 모름 / 미적용, where 미적용 is a missed application counted as `missed`, not as `applied`) and a candidate → adopted → encoded → retired lifecycle in which the agent records facts and the owner decides status changes, knowledge notes, retros, and an optional global vault for cross-project lessons. `wiki_init.py` creates or updates the vault without overwriting files you edited; `wiki_sources.py` finds earlier Claude Code transcripts (git and T3 worktrees, former project paths), Codex sessions, handoff notes, agent memory and git history, prints only the owner's prompts, and keeps a watermark per source; `wiki_lint.py` checks the schema, links, Bases views and YAML, lesson counters, duplicate episodes, evidence paths and personal data, sets the counters with `--fix-counts`, and gives retro numbers with `--summary`; `wiki_guides.py` rebuilds the guide notes' lists from lesson status. No hook. Built from a hand-made wiki for one app project and field-tested on it through a first retro (58 lessons; lint 0 errors, 0 warnings); on that project the prompt extraction returned 153 of the 157 hand-selected owner prompts, and the 4 it dropped were retry and resume buttons, a context summary and an agent message. Trigger evals in `plugins/project-wiki/evals` (6 should-fire, 3 must-not-fire, 1 lint behavior case) passed 30 of 30 runs on 2026-11-26.

- `fstack` 0.1.1: the macro and micro lenses now run on every substantive task, not only in the review playbook. The macro lens checks a design before it is fixed and the micro lens checks the final diff after consequential edits, at points fixed in `references/review.md` for Design docs, Build, Fix and Drive; trivial edits get no agents. Adds the shared brief, the post-edit recheck, a debate on request, assigned implementation ownership for the micro agent, and a read of existing records at Frame.

- `fstack` 0.1.2: (1) the trigger text now covers short or vague requests in a code repository (a bug or odd behavior, a feature change, a vague wish, a "which of two approaches is better" question, a review of a change or diff in Korean or English), so the skill loads without the words "workflow" or "fstack"; reviewing a diff is now in scope, but a generic English request such as "Review this diff" may be handled by the host's built-in code review instead (fstack loaded in 3 of 6 Claude Code eval runs; the built-in `code-review` skill took the others), and naming fstack or asking for a review against the spec or the recorded decisions selects fstack; factual questions about what existing code does or returns, one-line explanations and typos stay out. (2) A drive grant no longer permits a commit: fstack commits only when the request or a project rule says to, otherwise it leaves the changes in the working tree and says so in the report. (3) A "which of two approaches is better" question that a run can settle is answered from a measurement of throwaway variants, not from reading the code; the trigger text names that question form, and a standalone question of that kind loaded the skill in 4 of 4 eval runs. (4) Kickoff lists the candidate problems behind a vague request and restates the request in the practitioner's terms, with every cited link opened and confirmed, before it asks; both steps are adapted from pstack `reframe` and `sharpen` (pstack 0.15.48). Its pick among the candidates is a recommendation, not a decision: kickoff asks the purpose first and each remaining choice that changes what gets built as its own numbered question, starts no work that depends on the answers, and ends the report with the questions. New eval cases cover under-specified Korean requests, the prototype question and the no-commit rule; the English diff review is an observe-only case for the skill load, with its outcome graders scored. The drive eval prompt now states the symptom without the ambiguous "돌려줘".

- `fstack` 0.1.3: a project-wiki vault (`_context/wiki/.wiki/config.json`) counts as the project journal, and Frame checks for it because git ignores it. Wrap-up writes the journal entry as one episode note with an owner-side (`회고: 지시`) and an agent-side (`회고: 대응`) retrospective, and adds a 적용 기록 row to each lesson the work applied without changing its status; reflect reads the lesson notes as signals and writes only status changes the user approved, with `encoded_in` for an encoding. fstack does not require project-wiki: without the skill it uses the vault's own episode template. The new eval case `behavior-fix-wiki-journal-ko` covers a vault project; `behavior-fix-step-pace-ko` now also checks that nothing is written to `_context/wiki` without a vault. On 2026-11-26 the wiki case passed 3 of 3 runs and the step-pace case 2 of 2; before Frame checked for the vault, one of 2 wiki runs wrote no episode, and one run wrote `outcome: done` before the template listed the allowed values.

- `handoff` 0.1.2: the Plugin is manual-first. The Stop hook is removed, so no session is interrupted to write a handoff at a token threshold; you decide when to run the skill. In 15 days of use (2026-11-10 to 11-24) the hook forced 196 handoff turns, about 1.96 million processed tokens each; 72 of those sessions went on without `/clear`, and only 16 handoffs were picked up after `/clear`. SessionStart now adds nothing on resume or fork (T3 Code resumes a session on every message and had repeated the pointer up to 20 times in one session) or in T3 Code delegated threads, and the fresh-start pointer carries only the path and the goal, not the next steps. `prepare` archives the previous handoff when the session ID is unknown, as in Codex, instead of overwriting it. `HANDOFF_TOKENS` and `HANDOFF_TOKENS_STEP` are no longer read, and `~/.claude/state/handoff/` is no longer written; both can be removed.

- Retire `evidence-first-engineering`. The marketplace no longer lists it. `fstack` carries its verification, root-cause and report rules, and code style follows each project's conventions instead of fixed rules. Remove existing installations through your host; see [Retired Plugins](docs/plugin-installation.md#retired-plugins).

- `wild-reading-coach-builder` 0.2.0: a generated coach records each reading experiment as a numbered entry in the reader profile. On request, it writes a local experiment page, `experiment.html`, where the reader drafts an action and a prediction and later sees the prediction beside the reported result. The page stores nothing and holds no book text. `make_coach.py --update-coaching` gives an existing coach the new instructions and keeps the earlier `SKILL.md` as `SKILL.md.previous`.

- Add `wild-reading-coach-builder` 0.1.0 for Codex and Claude Code. It builds a personal reading coach from a book or excerpts, with an edition-specific index and a private reader profile.

- Add `review-moment` 0.1.0 for Claude Code and Codex to select, implement, and verify app-specific StoreKit review requests on iOS and macOS.

- Add `apple-app-design-audit` 0.1.0, a skills-only Plugin for auditing and improving native Apple app design against the HIG and Liquid Glass: read current guidance through Xcode MCP `DocumentationSearch` and the guides bundled in Xcode, check API availability in the SDK, run the app across a state matrix, report findings with captures and sources, ask only about what the user can see, fix with system components first, and verify in the running app. Includes a twelve-item checklist and fixes for WKWebView Dark Mode and scroll edge, toolbar overflow, toolbar titles, and sandboxed Trash recovery, taken from a macOS document app audit.

- `handoff` 0.1.1: republish the Stop hook change for unattended T3 Code delegated threads under a new version. It shipped as 0.1.0, so installations made before it did not update.

- `evidence-first-engineering` 0.1.1: the report always uses the five headings, and a bug that does not reproduce leads to a request for the exact command, environment, full error output and original input. The earlier changes shipped as 0.1.0, so existing installations did not update.

- Add `evidence-first-engineering` 0.1.0, a skills-only Plugin for an evidence-first senior engineering workflow: restate the goal, gather how and why context, reproduce bugs, fix root causes, verify by running the change instead of adding mechanical tests, add no comments, confirm irreversible actions, and report goal, changes, verification, basis and remaining work. Adapted from a user-supplied X post; project and user instructions take precedence.

- `graph-flow` moved to [oozoofrog/graph-flow](https://github.com/oozoofrog/graph-flow). Version 0.2.1 was the last version distributed from this marketplace. Remove existing installations through your host, then install from the new marketplace using the [migration instructions](docs/plugin-installation.md#graph-flow-migration). User run data in project `.graph-flow/` folders is untouched.

- `graph-flow` 0.2.1: `gf setup` installs the command as `graph-flow` as well as `gf`, because many shells already alias `gf` to `git fetch`; a foreign `gf` file is left alone while `graph-flow` is still installed, and the skill checks for `graph-flow` before offering setup and tells people to type `graph-flow`. The launcher ignores cache folders that are not version numbers when choosing the newest version. `gf status` with no run selected lists the project's runs with their status and open decisions, so a new session can pick one up. The expired-tab page and the answer notice now say what to do next: run `graph-flow open`, and tell a stopped leader session that you answered. The graph has fewer marks and a complete legend: text on a line only names what is handed over, review lines are dotted, attempts are written as words instead of pips, a card that came back says how often and which checks did not pass, and a card with an open decision shows the question and a button to answer it. The graph no longer shrinks below 75%; a wider graph scrolls and first shows the leftmost unfinished card. The `attemptPips` and `failedBadgeCount` exports are removed. The page opens on the graph again; “할 일과 기록” is the second tab.

- `graph-flow` 0.2.0: the dashboard opens on “할 일과 기록” (To do and log) instead of the node graph. It lists the decisions waiting for the person, the work in progress with its worker and session, and a record of what happened in time order, newest first, with one entry per attempt. An attempt entry opens to its real checks (title, result, command, exit code, duration, files touched outside its own, and the log on request), the worker's note, review findings and changed files. Filters show only the person's decisions or only what came back, and a table lists every task. The node graph moves to its own “그래프” (Graph) view; selecting a card there shows the node's attempts and checks in the side panel in place of the generic make/check/fix drawing. Counts appear once, in the header, which also names the project and run id. Finding an answered decision scrolls to its answer in the record, and finding a node shows that node's entries. Pressing an id copies `<id> · <title>` for the chat. `gf` now records the host's chat id as the session when `GF_SESSION` is unset (`T3CODE_THREAD_ID` as `t3:<id>`, else `CLAUDE_CODE_SESSION_ID` as `claude:<id>`). The view gains `run`, `project` and `timeline`; commands, exit codes and log paths, which the view used to leave out, now appear in `timeline`. The separate history view and its `innerLoopState` export are removed.

- `graph-flow` 0.1.1: add `gf open`, which opens the dashboard in the person's default browser and starts a detached `gf serve` when none is running, and `gf open --stop`, which stops it. Neither prints the address or the token, so an agent session may run them when the person asks to see or close the dashboard. Answering stays with the person: an agent session still never runs `gf serve`, reads `server.json` or `human.key`, sends requests to the dashboard, or operates its page. Add `gf setup`, which writes a `gf` command to `~/.local/bin` (or `--bin-dir`) that runs the newest installed version, refuses to replace a file it did not write, and reports the `export` line when the directory is not on PATH; `gf setup --remove` deletes it. The skill has the leader offer this once when `gf` is not on PATH and run it only after the person agrees. The dashboard now moves: a walking frog, glow and blinking pip on a running card, dashes flowing along open routes into it, a one-time pop when a card starts or finishes, a one-time shake when it is returned, and a pop and waving frog at completion. Motion repeats what text and colour already say and is off under `prefers-reduced-motion`. The decision view shows only recorded sections instead of repeating "Not recorded", says why sending is unavailable, and labels the way back as leaving unanswered; the history view names returned attempts as checks that did not pass. Agent messages and the dashboard now share references: the page shows each decision id with who asked and when, and each node id with its model and session; a find box takes either; `gf open --decision <id>` and `gf open --node <id>` open the browser on that item, and `gf decide ask` returns the command as `show`. The leader is told to quote the question, name the node by title and open the decision instead of citing an id alone.

- Retire `auto-flow` and `guided-execution`: remove both Plugins, marketplace entries, dedicated distribution checks, the guided-execution CI step, and their usage/validation documentation. Use `graph-flow` for multi-step planning, delegation, and verified execution. Existing installations require removal through the host; user workspaces and handoff data are preserved without migration.

- Add `graph-flow` 0.1.0 to both repository marketplaces using its existing Codex discovery metadata and MCP configuration alongside the existing Plugins. Document graph-based planning, per-node delegation and checks, human decisions, invocation, and the user-run `gf serve` dashboard. Add distribution contracts and isolated Python graph-flow tests to CI.

- `auto-flow` 0.3.0: add a `security` tier for defensive reviews, threat models and attack-scenario tests of the user's own systems (Fable 5.2/high execution, Opus/high verification, at most 2 units, gpt-6-astra/high cross review in T3 Code). Security units work from code and synthetic data only and report `blocked: "safeguard"` instead of working around Fable's safeguards; verification can return kind `safeguard`, which is never escalated automatically. The Workflow returns `safeguardBlocked`, and the leader may hand only those units to a Claude Mythos 5.2 background session (`claude --bg --model claude-mythos-5-2`) after asking the user each time, stating that Mythos requires an Anthropic-verified organization and 30-day data retention; a rejected model ID is reported, never substituted.

- `jev-client` 0.2.0 and `openai-decisions` 0.3.0 share one calling contract for use from other skills, scripts and hooks. Exit codes: `2` bad arguments or request, `3` not ready (no key or CLI), `4` API failure or timeout that may have been billed; codes 2 and 3 send nothing. `status` prints `ready` and `contract` and exits `3` when not ready (`openai-decisions status` previously exited `1`). `jev-client ask --summary` and `openai-decisions create --summary` print the same summary shape (`yesno`, `choice`, `score`, plus `refusal`/`unknown`); the default output is still the raw response. `jev-client ask` now requires `model` before sending, rejects a non-numeric `--timeout` instead of using 60, and accepts `--long-context`. `openai-decisions` accepts list-form question `instructions` for per-question images. `tools/jev-client/Scripts/install.sh` also links `openai-decisions` into `~/.local/bin`.

- Agent-using skills work in English except for the answer to the user (`auto-flow` 0.2.0, `guided-execution` 0.6.1, `model-advisor` 0.1.1, `high-council-implementation` 0.1.0). The session that received the request is the leader; it translates the user's instruction into English before passing it on, briefs every sub-session in English, and answers the user in the user's language. `auto-flow`'s Workflow prompts, phase descriptions, logs, notes and its `flow-planner` and `flow-verifier` agents are now English, and each sub-session is told to work and reply in English, report only to the leader, not ask the user, and start no further sub-sessions.

- Rename `astra-implementation-prompt` to `high-council-implementation` 0.1.0. The prompt author and optional council reviewers are chosen from the high-tier models the host's current tool schemas actually accept instead of a fixed Astra author and Sol or Terra implementer; an unavailable model is reported, never substituted. The old Plugin name is no longer distributed; uninstall it and install `high-council-implementation@oozoofrog-plugin`.

- Add `jev-client` 0.1.0: a Swift command (`tools/jev-client`, installed by `Scripts/install.sh`) that lists TypeSafe models, sends System One requests, and saves TypeSafe or OpenAI API keys in the login Keychain from a hidden prompt, the pasteboard, stdin or a secret file. Keys are written through `security -i` stdin, kept out of argv and redacted from API errors; requests are not retried. The OpenAI key goes to `local.openai-decisions`/`openai`, which `openai-decisions` reads first.

- Remove `jev-native`: the Plugin, both marketplace entries, the pinned `tools/jev-native` source snapshot and its provenance note. Run records under `~/Library/Application Support/JEV Native` are user data and are not touched.

- `openai-decisions` 0.2.0: bundle `scripts/openai-decisions`, a dependency-free Python 3 command over the official OpenAI CLI's `openai decisions create` (1.51.2 or later), used the same way from Codex and Claude Code. `status` reports the CLI version and the available credential source without an API call; `create` converts the `state`/`image_urls`/`timeout_seconds` request (or passes a native one through), passes `prompt_cache_key`, `prompt_cache_options` and `safety_identifier` through, validates questions before the call, reads the key from `OPENAI_API_KEY` or Keychain into the child environment only, refuses a custom `OPENAI_BASE_URL` before reading Keychain, and never retries a timeout. The skill no longer refers to the removed `openai_decide` MCP/Pi tool.

- Add `auto-flow` 0.1.0: task-tiered Claude model/effort planning, execution, integrated verification and one escalation, plus T3 Code cross-provider review and execution sharing using local usage data. Resolve scripts from the loaded skill directory; try namespaced plugin agents, bare names, then the default agent while logging fallbacks. Codex receives the skill only; the Workflow script and two agents require Claude Code, and cross-provider steps require T3 Code. Add both marketplace entries, bilingual catalog documentation and distribution/fallback tests.

- Make `plugins/<plugin>/skills/<skill>/` the only source of every skill. Remove the 12 top-level standalone copies and `scripts/sync_skill_mirrors.py`; distribution tests, CI and documentation links now read the Plugin copy and fail if a top-level copy returns. Standalone installation uses the same Plugin skill folder.

- `handoff`: the Stop hook no longer asks for a handoff in unattended T3 Code delegated threads, where no one can `/clear` and the request only adds a costly turn on a large context.

- Add `model-advisor` 0.1.0: recommend a Claude model and effort for a task, and on request hand it to a subagent (`model`, `effort`) or a background Claude Code session (`claude --bg --model --effort`) with a self-contained brief, then confirm the running model from `claude logs`. Prices are written without dollar signs so skill arguments are not substituted into them. Codex receives the skill only.

- Add `handoff` 0.1.0: project-local handoff documents in `_context/handoff/<branch>.md` with Claude Code SessionStart, Stop, PreCompact and PostCompact hooks. Stale handoffs (age, commit distance, diverged history, pre-compaction) are reduced to a pointer; finished and orphaned handoffs are archived and old archives expire. Codex receives the skill only.

- Add a Claude Code marketplace (`.claude-plugin/marketplace.json`) and per-Plugin Claude manifests for all 11 Plugins, using the same `<plugin>@oozoofrog-plugin` selectors. `swift-intelligence` and `winpilot` declare Claude-specific MCP settings rooted at `${CLAUDE_PLUGIN_ROOT}`; Codex manifests and `.mcp.json` files are unchanged.

- Remove `team-coordination`, `audit`, `outcome-brief`, `verify-work`, `choice-interview`, `obsidian-projects`, and `korean-travel-guidebook` from standalone sources, Plugin mirrors, and the marketplace. Retire the bundled team harness, its CI and installation guidance. Preserve historical records and user data; installed copies require separate removal.

- Move Mac desktop and iOS Simulator automation into the independent [Mac Pilot repository](https://github.com/oozoofrog/mac-pilot), removing their source packages, duplicate mirrors and catalog entries here while preserving user data at the new project.

- Add `astra-implementation-prompt`: draft an implementation prompt with Astra Max, review it, and optionally start an approved Sol Ultra or Terra Ultra implementation chat.

- Add an independent generated Xcode project and real Run Script verification for normal/incremental builds, configuration rechecks, lint/missing/non-executable tool failures and recovery, with Script Sandbox enabled and object reuse evidence.

- Add a pinned SwiftPM/SwiftLint 0.65.1 example and reproducible real-build verification for source/configuration incremental rechecks, non-executable/missing tool failures, recovery and executable output. Preserve initial verifier failures and distinguish this Mac result from standalone Xcode/CI/device execution.


- Generate the auto-sync launchd plist with Python `plistlib` while preserving launch arguments and settings.
- Remove the unused team profile `desired_overlay` helper from all distribution copies.

## Guided Execution [0.6.0] — 2026-11-11

- Add requirement todos: `plan.requirements` records what the user asked for, and `loop_control.py todo-add` / `todo-set` record small todos per task in `state.json` (pending, in progress, completed, dropped with a reason) without changing the plan digest or any task check. The skill mirrors todos into Claude Code's task list (TaskCreate/TaskUpdate). The web dashboard has separate `세션 작업` and `요구사항 할 일` tabs; the terminal pane adds a third view and the band shows todo progress. Older runs stay valid and show an empty todo view.

- Fix `/guided-board` reporting no runs after `/clear`: the board is read again when session state was emptied, even though the run records are unchanged.

## Guided Execution [0.5.0] — 2026-11-11

- Quick-view files the session touched (current text, 200KB, secret-looking and binary files refused, only observed paths), explain used commands in Korean on hover or focus with Haiku on demand (waiting state, cache, off with AI off), and show Claude's AskUserQuestion on the dashboard where it can be answered; the first answer, dashboard or terminal, wins. Same-column prerequisite links now run along the left side.

## Guided Execution [0.4.0] — 2026-11-11

- Show live per-task activity. The Claude mod observes tool calls (pass-through) and attributes each to an explicitly named, subagent-linked, only-running or in-scope task, else the session; the pane and the prompt band show calls in flight, recent calls, elapsed time and counts. `serve_dashboard.py` accepts that activity in memory (`/api/activity`) and adds per-task timelines, start time, scopes and evidence paths to `/api/records`. The web dashboard is redrawn as a dark ontology graph (session hub, decision gates, check-ring task nodes, typed links, live node states, activity lanes) with a plain-language task panel. Activity never changes a record.

## Guided Execution [0.3.0] — 2026-11-11

- Add a read-only Claude Code mod to the Claude manifest (`claude-mod/`): a `guided-board` side pane with list (task → checks, attempts, readiness, pending decisions, block reasons) and relation views, a one-line progress band above the prompt, and `/guided-board`. It polls `.agent-loop/<run>/` and keeps the last good board on a mismatched read. The Codex manifest is unchanged.
- Add `serve_dashboard.py`: a token- and Host-checked `127.0.0.1` live dashboard that re-validates the run on every request, never writes it, and exits with its launching process. It draws a motion pipeline (stage, task, check, decision gate) whose colors come only from records, with motion-off and reduced-motion fallbacks.
- Lead the dashboard with what needs the person: pending decisions with their questions, blocked reasons, failed or exhausted work, running and ready tasks. Select a task by click, Enter/Space or those lists to see its checks, gates, prerequisites and dependents with neighbors highlighted and a `#task=` link; Escape clears. Add a progress bar, two-line card titles, glyphs beside every status color, fit-to-width layout and a stacked narrow layout. Replace sentences that explained the page and the pane with structure and state: the detail panel exists only while a task is selected and returns focus on close, a waiting AI layer is one status line, and list overflow is a `+n개 더` button.
- Rework dashboard motion from the collected references: static arrows on every edge and flowing dots only on the selected task's edges (one dot for prerequisites, two for dependents, matched by solid and dashed lines); staged 240ms transitions for changed cards only (move, then status with a brief outline); one 400ms emphasis plus a '새' badge for newly needed decisions or blocks. Reduced motion and the motion switch keep every static cue.
- While the dashboard runs, the mod can ask Haiku to group and label tasks from the records and a clipped session digest (no tool output). The server keeps labels, order and known task references only, and the page marks the layer as an AI summary, not a record. It can be switched off in the pane.

## Guided Execution [0.2.3] — 2026-11-10

- Record effective project tools, host limits and scoped preference/lesson reuse. Add explicit state transitions and offline read-only HTML reports while retaining existing commands and schema 1.
- Add real-project failure/repair, rejection, resume, invalidation and exhaustion scenarios. Validate archived evidence integrity and run the guided-execution suite in distribution CI.
- Render a minimal-text ontology graph with typed task/agent/check/decision entities, provenance-aware directed edges, recorded rework paths and a separate mobile layout. Do not invent missing agents or execution history.
- Add reference-informed styling, CSS-only directional beam/packet motion and local relationship focus. Preserve static facts with motion-off, reduced-motion and static SVG fallbacks; label effects as presentation rather than live events.
- Synchronize the standalone skill, Plugin mirror, metadata and bilingual documentation. Local tests and static visual checks do not establish browser animation, assistive-technology behavior, user-device installation or fresh-session exposure; see the validation record for scope.

## Guided Execution [0.1.1] — 2026-11-09

- Ask one contextual alignment question after inspecting new multi-step work, recommend a direction, and wait for the answer before dependent implementation. Technical feasibility, existing conventions, and reversibility alone no longer justify skipping human input.
- Limit zero-question exceptions to explicit settled human decisions, explicit delegation or a no-question request, and unchanged-scope continuation with settled decisions. Count the initial question within the existing request-wide cap of three independent decisions across two rounds; preserve earlier authorization without repeated permission-to-start questions.
- Align invocation prompts, Plugin metadata, bilingual documentation, and the synchronized Skill mirror. Keep the record helper and its 26 tests unchanged; instruction-level behavior evaluation is distinct from record validation.

## Guided Execution [0.1.0] — 2026-11-09

- Add `guided-execution` (협업 실행) as a standalone skill and matching skills-only Plugin, with marketplace registration, portable metadata, bilingual usage guidance, and the existing mirror synchronization workflow.
- Inspect projects before asking; default to zero questions when clear or at most three discretionary decisions across two rounds per request. Preserve earlier answers, authorization, question usage, and attempt history.
- Create project-local loop workspaces with task dependencies, bounded correction, scoped human feedback, and current verification evidence. Include the standard-library record helper and its 26 tests; actual execution and permission checks remain the host agent's responsibility.

## OpenAI Decisions [0.1.0] — 2026-11-08

- Add `openai-decisions` as standalone skill source and a matching skills-only Plugin, with marketplace registration, discovery metadata, portable CLI guidance, and preserved existing MCP/CLI credential configuration.

## MacPilot [3.7.0]

- Apple silicon 전용 배포로 전환했습니다. 메인 실행 파일과 Simulator helper는 arm64만 포함하며 Intel Mac 지원을 종료합니다.
- 설치 전 Apple silicon을 확인하고, 두 실행 파일의 단일 arm64 아키텍처를 검증합니다. 배포 ZIP 이름은 macos-arm64로 변경했습니다.
- 첫 다운로드 검사는 Rosetta 강제 실행 대신 arm64 네이티브 실행을 확인합니다.

## MacPilot [3.6.0] — 2026-11-01

- Add a common delivery/retry disposition to CLI and MCP success and error responses while preserving existing status and outcome fields.
- Keep AX timeouts unsafe to replay and preserve completed action results and receipt identifiers when a later controller check fails. Distinguish already-satisfied state from delivery and reject missing AX readback as proof of an empty value. Unknown delivery does not authorize automatic retry.
- Document verification scope and the pinned Agent Desktop reference; retain existing observation, input, permission and WindowServer guards.

## Local AI Studio 0.3.0 — 2026-10-30

- Add local Whisper speech recognition, transcription and timestamp estimates through a separate `whisper-cli` workflow, with verified large-v3-turbo model identity and read-only reuse.
- Preserve crop provenance, distinguish JSON segment/token intervals from experimental DTW points, and retain process failures, hallucinations and listening/alignment limits. Transcription does not establish verified sung boundaries or authorize existing subtitle replacement.
- Update the standalone skill, matching Plugin, discovery metadata and installation documentation. No model weights, runtime binaries or native app integration are bundled.

## Refactor 0.2.0 — 2026-10-29

- Add requested SwiftLint build integration for Xcode and SwiftPM projects, including generator-owned configuration, target coverage, pinned tools/configuration, incremental builds and failure propagation.
- Route integration-only requests directly, preserve existing checks and trust controls, and require real build evidence before claiming integration works. General refactoring does not automatically change build settings.

## Refactor 0.1.1 — 2026-10-29

- Require SwiftLint diagnostics for Swift work, including analysis-only requests. Reuse valid diagnostics only for matching inputs, configuration and tool version. Missing diagnostics block completion; source analysis is not a substitute.
- Keep installation permissions separate from the mandatory diagnostic requirement and align entrypoint, Swift guidance, invocation prompts and documentation.

## Refactor 0.1.0 — 2026-10-29

- Migrate the reviewed personal Refactor skill into standalone source and a matching skills-only Plugin, with marketplace registration and distribution checks.
- Preserve behavior, scope selection, existing user edits, repository checks and SwiftLint version/configuration guidance. Remove blanket SwiftLint installation permission from the default prompt and clarify analysis-only handling when tools are missing.

## Team harness [0.6.1] - 2026-10-29

- Add evidence-based adaptive collaboration guidance to Team Coordination: provisional initial allocation, session-level observations, cause-aware leader adjustments and independent review of consequential allocation claims.
- Separate delivery acceptance from reusable learning, preserve human model choices and original checks, and distinguish task adjustments, project rules and authorized shared-skill maintenance. This adds no automatic router, state schema, permanent audit role or active-team adoption.
- Team Coordination now defaults to direct work and existing-owner reuse. New chats need explicit creation authority and a concrete benefit; Astra bootstrap is optional. Preserve required independent review and safe ownership while reducing redundant roles, handoffs and status-only wakeups.

## Team harness [0.6.0] - 2026-10-27

- Add a read-only collaboration doctor and a coordinator-led recovery workflow. Inspect configured tool policies and public-tool evidence for exact pending requests, stale packets, direct member questions, identity/decision-route errors, message outcomes, model capacity and declared owner conflicts.
- Keep already-approved settings unchanged; do not infer a blocked command from generic `waitingOnApproval`, treat send submission as acknowledgement, retry an uncertain producer or work around an observed denial. Recovery plans require current delegation and supported client controls.
- Expose `run.py collaboration-doctor` and the standalone script, with Python 3.11+ for this optional command. The existing installer doctor remains separate. Add direct regression coverage and preserve the distinction between configuration, observation, native popup behavior and product acceptance.

## Team harness [0.5.9] - 2026-10-27

- Treat an actionable skill invocation as delegation for necessary same-task collaboration to its leader and members. Carry the original human source, team IDs and decision route in every role packet; no separate per-destination or per-message approval is needed within that delegation.
- Route every member's approval, clarification and choice needs to the leader. Keep ordinary decisions inside the team, continue independent authorized work and consolidate indispensable user actions in the leader's report. Preserve actual permission gates, ownership and independent review.
- Document official user-wide `approve` overrides for six collaboration/continuation tools, distinct from conversational task authority. One coordinator applies and validates the narrow configuration change; preserve unrelated settings and restrictions. Saving settings does not attest active-session adoption or absence of native popups.

## Team harness [0.5.8] - 2026-10-26

- Carry the human's goal-scoped team coordination instruction and trusted source through role packets. Routine team instructions, questions, review requests and result reporting continue without initial or repeated messaging-approval prompts, including while the user is away.
- Preserve the original human instruction, exact task/team membership and changes or revocation across formation, resume and handoff. Keep entrypoint guidance, leader instructions and Plugin prompts consistent with the same scope.
- This release changes coordination guidance. It does not implement pending-prompt detection or automatic approval of native tool permission requests. Plugin installation and active-project contract adoption remain separate.

## C4fy 0.3.0 — 2026-10-26

- Infer project domains, types and roles with explicit overrides and visible provenance; apply stable domain colors, type shapes and role icons, and preserve assignments in JSON.
- Add eight theme choices and seven circuit effects. Cyberpunk uses dark-only near-black cards, neon borders and enlarged, more frequent sparks; leaving the theme restores the appearance preference.
- Preserve readable text and connectors, selected outlines, type decorations outside text, Nouveau corners and Liquid gradients. Export theme fonts, borders, gradients, shadows and scope styling to SVG.
- Add semantic classification, theme appearance, narrow-screen, selection and export regression checks.

## Team harness [0.5.7] - 2026-10-25

- Start user-requested sidebar teams with a separate Astra project-analysis and formation chat, followed by a tailored coordination-only leader and professionally distinctive teammates. Reuse task-known chats and prevent delegated-role recursive formation.
- Preserve official app messaging authorization, pending/ready creation receipts, exact requested role models/efforts and the boundary between sidebar guidance and managed adapter enforcement. Plugin installation creates no chats and does not migrate active project contracts.
- Validate the source-directed live flow through actual Astra formation, role packet acknowledgements, independent scoped review and scoped acceptance. No product writes, recursive teams or cross-chat messages occurred. Installed fresh-chat discovery and provider execution model/tier remain unverified by that trial.

## C4fy 0.2.0 — 2026-10-25

- Add optional component-scoped C4 code diagrams with typed, source-backed code nodes and relationships; extend animated drill/return, localized details, role labels/icons, SVG/JSON exports and backward-compatible validation. Add the pinned MacPilot BrowserBridge code example and desktop/narrow-screen browser checks.

## C4fy 0.1.0 — 2026-10-25

- C4fy: support project-defined roleLabel and validated generic icon identifiers on cards and SVG exports, retaining C4 kind in details and backward-compatible defaults.

- C4fy: retain full C4 diagrams and morph navigation with viewport-fit layout and paginated bottom details.

- C4fy: remove duplicate transition titles, reverse the easing curve on collapse, and synchronize child/edge visibility after continuous light/dark browser review.
- C4fy: preserve opening card content through the initial expansion and overlap its linear fade with the moving title and child reveal.
- C4fy: crossfade actual card title, icon and description into the closing scope before the transition ends.
- C4fy: match morph endpoints to computed card backgrounds, borders, shadows and scaled corner radii in both navigation directions.
- C4fy: update transition wire endpoints from moving card geometry each frame; move relationship labels and delay child visibility to avoid stacked-card flashes.
- C4fy: replace whole-scene scaling with a clipped card-to-boundary morph, constant-scale child cards, moving scope title and reversed return keyframes.
- C4fy: unfold child structures from the selected card with timing symmetric to parent folding.
- C4fy: animate parent navigation by folding the outgoing structure into its parent-view card.
- C4fy: replace the top back button with a faded parent-scope card inside the diagram.
- C4fy: selected connections show moving direction markers from source to target, with static emphasis under reduced motion.
- C4fy: single-click focuses connected flows; double-click expands the selected C4 scope. Escape or canvas background clears flow focus.
- Add C4fy 0.1.0: an original offline C1/C2/C3 renderer and Skill/Plugin with semantic zoom transitions, reduced-motion support, source evidence, SVG/JSON export, deterministic model/layout validation and atomic delivery receipts. Archify is conceptual inspiration only; local catalog preparation is not remote publication.


## WinPilot [0.5.1] - 2026-10-25

- Request game elevation directly through native `ShellExecuteExW(runas)` with STA COM initialization, explicit working directory, process-handle cleanup and Win32 error reporting. PowerShell remains only an optional compatibility wrapper.
- Parse Korean click plans as UTF-8 in the executable, reject malformed plans without printing screenshots, and pin the plan SHA-256 across the elevation boundary. Retain target identity, expiry and pixel checks after elevation.
- Verify real Mabinogi Mobile gold-detail opening with a High-integrity helper after confirming ordinary input is rejected with `elevation_required`. Preserve raw dispatched-unverified records separately from visual confirmation.

## WinPilot [0.5.0] - 2026-10-25

- Plugin build `0.5.0+codex.20261025.1` suppresses slow Windows PowerShell download progress, bounds download time to 120 seconds, and allows 180 seconds for first MCP startup. The verified 0.5.0 runtime archive remains unchanged.

- Migrate the operational Windows Pilot 0.4.0 C# controller and fixture tests into `winpilot/`, with a matching Plugin, discovery metadata and MCP configuration. Preserve WGC/UIA, foreground consent, stop controls, external-input cancellation and request replay protection.
- Replace the build's private full-screen game capture dependency with the required 28×28 icon sample. Keep historical captures, experimental hooking code and original local data outside distribution.
- Add a self-contained Windows x64 runtime ZIP, pinned archive/file SHA-256 verification, staged installation, and portable helper executable selection. Dispose parsed MCP JSON documents promptly.
- Recheck cursor arrival and window ownership before title-bar activation clicks, and report activation diagnostics. Verify 43 self-tests, 15 MCP fixture checks, four foreground-input checks, two automatic verification checks, and runtime installation integrity on Windows.

## Interface First Design [0.1.0] - 2026-10-25

- Add `interface-first-design` 0.1.0 as a standalone skill and skills-only Plugin for product UI design, implementation and review. Its positive workflow preserves known meaning and essential text, exposes actions and state, and distinguishes observed UI checks from proposed verification. Include synthetic examples, discovery metadata, marketplace registration, installation guidance and structural distribution checks.

## Team harness [0.5.6] - 2026-10-25

- Preserve profile reasoning and unrelated config keys when bounded recipient sandbox configuration is added. Creation policy replaces conflicting sandbox values as a whole; model/reasoning substitutions fail before creation. Add explicit raw-byte/revision-CAS paused-recipient settings reconciliation and versioned predelivery packet refresh, preserving original identity, failures, ownership, content and permission baselines. Cold loading requires separately authorized empty-queue/inactive-goal preflight and the original backend namespace; no automatic load or model turn is added.

## Team harness [0.5.5] - 2026-10-24

- Publish the combined locally reviewed 0.5.0–0.5.5 changes after 0.4.1, with Korean installation/update/project-adoption guidance, a deterministic allowlisted source archive and commit-pinned CI. Preserve previous releases and separate requested model/Standard settings from unavailable provider execution identity.

- Inventory contained descendant symlinks as exact literal metadata with mode and replacement identity; never follow links or expand claim roots or recipient permissions. Preserve strict canonical roots and reject lexical escapes, private trees and special devices.
- Read regular files and recurse directories through no-follow descriptors with race checks. Share inventory between product and management baselines and add a pure all-claim compatibility preflight without state, lock or session writes.
- Cover SwiftPM-style links, mixed twelve-claim management handoff, target/type/mode/replacement changes, dangling/chained/cyclic links, filesystem races and unsupported entries. Installation and project adoption remain separate owner operations.

## Team harness [0.5.4] - Unpublished candidate

- Retain the exact canonical management-directory ownership claim without granting it to recipient workspace writing. Inventory every administrative entry and preserve product baselines.
- Validate complete canonical state/history and exact serialized bytes under the existing lock; commit the next consistency digest from the applied in-memory transaction, rejecting same-revision edits and mid-transaction state/product drift. This is not OS authentication.
- Admit only new exact phase-validated source-observation and postcommit owner-ACK evidence files. Keep packet/baseline hashes immutable, retain FAIL/task states, and retire operational guarding only after resumed ownership and a valid current recipient context ACK.
- Installation does not adopt existing projects. No new permissions, budgets, approval layers or administrative work cycles are introduced.

## Team harness [0.5.3] - Unpublished candidate

- Add explicit cross-tool source handoff with exact identity, supported-tool final evidence and actual owner stop attestation; unavailable source sessions never imply pause.
- Preserve directory claims with content/type/mode/empty-directory baselines, retained failed reviews and owner-bound authority invalidation at atomic transfer.
- Add optional exact workspace write roots with scoped cwd, temporary roots excluded, network disabled and normal approval review; verify official effective permission readback and repeat bounded policy per turn.
- Retain known official creation IDs before post-create verification and allow explicit metadata-only reconciliation of that exact ID. Unknown creation and stale contracts block dispatch.
- Existing installations and projects remain unchanged until separately reviewed adoption; no public release or automatic project migration.

## Team harness [0.5.2] — Unpublished candidate

- Add same-owner `claim_expand` for drained ready-for-review tasks, with exact canonical path union, parsed/raw CAS and idempotent receipts. Preserve failures, task obligations, diagnostic/checkpoint history and old authority records; clear current authority and ACKs before separately authorized correction. Same-task nested claims remain usable while different-task overlaps remain blocked.
- Correct Normal/Standard resolution for priority-only or empty additional tiers. Each new owned idle Normal turn explicitly requests `serviceTierForTurn: "default"`, without changing persistent tier settings or falling back to Fast.
- Select the versioned 0.163 client schema contract at official RPC factories; unknown/legacy transports or rejected fields stop without retry. Keep accepted requests, configured settings and provider execution separate, including repeated turns and configuration verification.
- Retain concurrency occupancy after request acknowledgement, actual permission recovery, ownership and fresh review/ACK requirements. No global installation or existing project migration is performed.

## Team harness [0.5.1] — Prepared locally, not publicly released

- Add append-only permission recovery for closed, known-not-executed observations whose environment failed before collector initialization. Bind the unchanged method, exact original command/environment/input, current independent review and fresh ACK while preserving failures and scope.
- Require normal command-specific native tool authorization; explicit denial, uncertain execution, stale evidence and duplicate successors remain blocked. Existing schema-2 projects require policy refresh only when the effective contract differs; global installation does not migrate them.

## Team harness [0.5.0] — Reviewed locally, not released

- Remove internal token budgets, reservations, synthetic charges, increase approvals and arbitrary packet/review-count stops. Preserve exact old state bytes privately through explicit CAS migration.
- Clarify purpose, criteria, ownership, next action, observed failure and alternatives. Allow anchored, materially changed observations/corrections with actual scope and independent review, preserving prior failures and uncertain/access guards. Missing provider usage remains null; no billing or capacity bypass is claimed.
- Prepare matching portable source, integrity manifest, Korean installation/update guidance and commit-pinned harness/distribution CI. Version 0.5.0 was not officially published; these changes are included in 0.5.5 after the 0.4.1 release. Installing guidance or runtime does not migrate existing project contracts.

## Team harness [0.4.1] — 2026-10-23

- Team harness 0.4.1 adds explicitly approved per-project budget administration and bounded same-task source diagnostics. Full-state CAS, copied approval evidence, fresh packet ACKs and one consumed diagnostic cycle preserve failures, claims, reviews and accounting.

- Defaults request Normal for every role, Astra/Sol high and Luna medium. This version introduced a literal Normal catalogue gate; the incorrect requirement is corrected in 0.5.2 using the explicit per-turn Standard protocol sentinel. Explicit Fast remains opt-in. Requested defaults remain separate from native-session configuration and runtime identity.

## MacPilot [3.5.1] — 2026-10-23

- MacPilot now keeps help, tool catalogs, MCP metadata, and connection diagnostics available when the current invocation cannot establish a WindowServer session. Desktop operations return a pre-dispatch session error; skipped permission probes remain unknown instead of appearing denied.

- Retry transient partial AX reads within the original condition-wait deadline without replaying a workflow mutation. A final unresolved partial read remains unknown, and partial reads reset the stable-frame interval.
- Reject incomplete, aborted, image-only or incomplete-inventory acceptance reports at the release gate. Versioned reports become complete only after all 45 required checks and fixture cleanup succeed; original failure prefixes remain available.
- Package runtime ZIPs without AppleDouble/resource-fork metadata so extraction preserves the signed app on clean installation paths.

## Unreleased — team harness 0.4.0

- Request distinct Astra leader/advisor model, ultra reasoning and Fast mode; resolve the current catalogue wire tier without fallback. Preserve Sol/Luna roles, configured versus execution evidence, and active project contracts. Add a separately journaled requested-default overlay with ordered rollback.

## Unreleased — team harness 0.3.1

- Add atomic same-owner rework after a failed review, preserving claims, review allowance, evidence and reservation history. Full-state CAS, consume-once failed-review receipts and exact duplicate readback require fresh context ACK before execution. No automatic installation or project migration.

## Unreleased — team harness 0.3.0

- Add reviewed compact checkpoint working views, immutable full-history snapshots and explicitly allowlisted portable evidence. Administrative checkpoint/policy migration keeps the context guard, ownership and accounting intact and requires fresh member ACKs before execution. Missing or corrupt archives fail closed; native clients remain advisory.

## Unreleased — team harness 0.2.0

- Add explicit session model/effort inspection, pending next-turn configuration changes and later default-turn verification. Keep runtime identity unavailable when official telemetry does not expose it.
- Add project-scoped unmanaged-to-managed handoff with real packet receipt, atomic ownership transfer, source dispatch disabling and a separate committed-revision owner ACK. Preserve native endpoint and external-dispatch limits; no automatic global application.

## Unreleased — Korean product writing

- Add the tested Korean-writing guide and matching skills-only package after a six-case reused-input regression. Preserve original failures, raw generated text and bounded runtime/loading limits separately from current source.

## Unreleased — instruction audits and interviews

- Add user-confirmed Audit and Choice Interview with complete mirrors, metadata and the original mixed-response form. Preserve bounded audit permissions and explicit interview submission.

## Unreleased — JEV Native stable source

- Import only the pinned public controller/companion source, original icon assets and NOTICE. Keep binaries, evidence and newer dirty revisions out; runtime source routing now uses this repository.

## Unreleased — portable personal workflows

- Add portable travel, vault-record, task-brief and project-verification skills with matching skills-only Plugin packages. Preserve the font OFL; omit private local agreements and project receipts.
- Record all inspected candidates, external sources and deferred moving revisions. Keep Korean product writing only as an inactive non-discoverable draft because behavioral validation failed.

## Unreleased — team harness migration

- Move the portable public team harness source, installer/recovery documentation and opt-in skill/catalog into this repository. Retain the legacy release; do not install globally or claim main migrated before merge.


이 저장소의 의미 있는 패키지 변경을 기록합니다.

## MacPilot [3.5.0] — 2026-10-18

- 읽기 전용 `mac_analyze`에 네이티브 AX 요약·검색·속성/액션·UTF-16 범위·hit test와 텍스트 bounds/행 조회를 추가했습니다. 외부 AX 패키지와 Baepsae 실행 파일을 의존하지 않습니다.
- `mac_simulator`에 명시적 UDID·기기 정체성·부팅 정체성 기반 목록·상태·부팅/종료·앱 설치/삭제/실행/종료·URL·PNG·동영상과 선택 창의 iOSContentGroup 분석을 추가했습니다. 다른 기기나 창으로 대체하지 않습니다.
- 선택적 IndigoHID 드라이버를 별도 native 프로세스로 격리했습니다. 탭·길게 누르기·스와이프·드래그·핀치·Home/Lock·제한 키 입력은 매 호출의 `privateAPI=true`가 필요하며 취소/오류 시 해제를 시도합니다. Simulator 기능에는 Xcode·런타임이 필요합니다.
- 일반 사용자는 Swift·Xcode 없이 고정 SHA-256과 서명을 확인한 arm64/x86_64 Universal 배포 앱을 내려받아 실행합니다. 소스 빌드는 명시적 선택이며 다운로드 실패 시 자동 컴파일하지 않습니다. 배포 스크립트에 최종 실행 파일 고정과 Universal 패키징을 추가했습니다.

## MacPilot [3.4.0] — 2026-10-18

- `scripts/release_plugin.py`와 배포 프로필을 추가했습니다. 버전 변경·정확한 인덱스 검증·선택 커밋·해시를 확인한 draft 게시·설치를 분리하고 실행 근거를 기록합니다. 설치된 파일·앱 서명·격리된 MCP를 확인하며 기존 MCP를 재시작하지 않습니다.

- `mac_wait_for`에 같은 프로세스·창의 존재·소멸·활성·포커스·값·위치 안정 조건과 알림/폴링을 추가했습니다. 부분 AX 트리와 중복 대상은 검증 근거로 사용하지 않습니다.
- CLI·MCP 결과에 `macpilot-outcome/1`을 추가했습니다. 요청 수락·부분 전송·선택 후조건 검증과 전체 업무 완료를 구분하며 기존 상태 필드는 유지합니다.
- 전역 입력에 수동 입력 감지와 키 해제를 연결했습니다. 입력 모니터링 권한이 필요하며 중단한 작업은 명시적으로 재개합니다. 물리 입력 동등성을 보장하지 않습니다.
- `mac_trace`는 기본 비활성이며 텍스트·화면 저장을 별도로 선택합니다. 전후 상태·이미지 해시·로컬 HTML, 보존 한도와 저장 실패 분리를 제공합니다.
- `mac_image_search`는 VisionKit과 로컬 EmbeddingGemma 2를 쓰는 선택 기능입니다. 모델·Python 경로를 명시적으로 설정하고 고정 버전과 파일 해시를 검사합니다. 후보 벡터를 재사용하며 모호함·약한 점수·검색 중 화면 변경을 거부합니다. 모델 자동 설치·다운로드와 자동 클릭은 없습니다.
- `mac_workflow`는 전체 계획을 사전 검사하고 문자열을 리터럴로 전달합니다. 단계별 후조건·취소·실행 기록·같은 `runID` 재실행 차단을 지원합니다. 배포·설치와 기존 MCP 교체는 별도입니다.

## MacPilot [3.3.0] — 2026-10-18

- `mac_game_input`으로 서로 다른 키 1–8개를 최대 10초 동안 유지하거나 반복해서 누릅니다. 전경·포커스·Secure Event Input을 재확인하고 완료·취소·오류 시 키를 해제합니다. 선택적 `eventSource=hid`는 공개 Quartz 상태를 사용하며 가상 HID 장치를 만들지 않습니다.
- 전역 키보드·마우스 입력 중 모든 디스플레이에 가장자리 효과와 작은 조작 중 안내를 표시합니다. 안내는 입력·포커스를 받지 않으며 실제 표시 확인 전에는 입력을 보내지 않습니다. 시작 대기 중 소유 상태를 갱신하고 최대 5초 동안 기다리며, 안내가 중단되면 추가 입력을 차단합니다.
- IME utility 창을 원래 창의 private ID 재검사 후보에서 제외하고, 화면·위치·값이 변하지 않는 입력을 현재 상태의 실패로 판정하도록 지침을 보완했습니다. 실제 게임 수신, 물리 HID 동등성, 스테이지 완료는 별도 검증 범위입니다.

## MacPilot [3.2.1] — 2026-10-18

- Blender 저장 입력의 modifier 전환·Unicode scalar별 전송·중단 시 전체 key release를 보완했습니다. `mac_key|mac_type inputSource=ascii`는 전경에서 기존 ASCII 소스를 일시 선택한 뒤 복구하는 명시 옵션입니다.
- 단일 창 캡처에서 child/group 합성을 제외해 image 좌표 범위를 맞추고, raw 클릭 전에 mouse-move를 보냅니다. 전송 성공과 실제 입력·저장 후조건은 별도로 확인합니다. 새 보안권한·전역 설정·실행 중 MCP 재시작은 포함하지 않습니다.
- 입력 소스 전환·시트 종료 뒤 AXWindows 순서가 바뀌어도 유일한 frame/title로 같은 창을 찾습니다. 겹친 동명 창은 계속 차단합니다. 전용 입력 회귀 실행기로 단축키·Unicode·보안 포커스 중단·모달 차단·ASCII 소스 복구를 검사합니다.

## MacPilot [3.2.0] — 2026-10-18

- MacPilot 권한 안내에 사용자의 직접 드래그를 시연하는 애니메이션을 추가했습니다. 아이콘을 잡으면 멈추고, 자동 재생은 두 번으로 제한하며, 동작 줄이기를 따릅니다. 별도 ID의 실제 무권한 앱에서 항목 전환·자동 추가 차단·파일 URL 드래그·시연 중지를 검사하는 실행기를 추가했습니다. 현재 macOS의 ‘전체 디스크 접근 권한’ 제목도 인식합니다. 기존 TCC 승인을 초기화하거나 사용자 동의를 자동 선택하지 않습니다.

- MacPilot 앱 아이콘을 추가했습니다. 1024px 투명 PNG에서 표준·Retina 크기의 ICNS를 빌드하고 앱 번들에 연결합니다. Finder와 권한 안내 패널이 같은 앱 아이콘을 사용합니다.

- 권한 안내 패널의 라운드 바깥으로 배경 재질이 보이지 않도록 `NSVisualEffectView.maskImage`를 적용했습니다. 창 배경과 네 모서리의 투명도를 검사합니다.

- MacPilot `3.2.0`에 macOS 시스템 설정 옆에 붙는 88×88pt 아이콘 전용 권한 안내 패널을 추가했습니다. 설정 창 이동 추적, 다른 앱 전환 시 숨김, 패널 아이콘의 실제 앱 파일 드래그, 우클릭 메뉴의 선택적 자동 추가·권한 전환·요청·재검사를 지원합니다. Finder와 큰 별도 설정 창은 열지 않습니다. Automation은 대상 앱별 macOS 동의를 사용합니다. 일반 제어에 불필요한 입력 모니터링·전체 디스크 접근은 선택 항목으로 남깁니다. 인증·재실행·최종 승인은 사용자가 진행합니다.

## [Unreleased]


- MacPilot에 `permission-setup`과 `mac_permission operation=setup`을 추가했습니다. 실행한 앱 번들을 시스템 설정에 드래그하는 네이티브 창, 설정 바로 열기, Finder 표시와 창 프로세스 기준 권한 상태를 제공합니다. 기본 권한 요청은 유지하며 드롭 수락과 실제 사용자 승인·현재 MCP 권한을 구분합니다. 백그라운드 유지 작업과 다른 작업의 시스템 입력 잠금에서는 권한 요청·설정 실행을 사전에 차단합니다.

- MacPilot `3.1.0`에 `mac_connection status|probe`와 CLI `connection-check`를 추가했습니다. 현재 프로세스·부모의 PID·시작 ID·instance ID, 호출 경로와 권한을 반환합니다. 별도 임시 상태에서 실제 MCP handshake·도구 목록·읽기 호출을 검사하고 생성한 자식만 정리합니다. 기존 연결·설정·Codex 앱을 변경하지 않으며, 별도 연결 성공을 현재 대화 재연결로 보고하지 않습니다. 실행 잠금 중 진단, PID 재사용·EOF·프로토콜 오류·시간 초과·취소와 두 MCP 사이의 격리를 검증합니다. 스킬과 배포 미러에 복구 지침을 연결했습니다.

- 기본 `README.md`를 영어로 전환하고 한국어 안내를 `README.ko.md`로 분리했습니다. 두 문서 상단에 언어 전환 링크를 추가했습니다.

- 2026-10-17: `gptplease` standalone·Plugin·상담 runtime 배포를 제거했습니다. Marketplace·설치 안내·미러 동기화·전용 배포/정책 검사를 정리했습니다. 남는 Plugin은 `swift-intelligence`, `local-ai-studio`, `macpilot`입니다. 과거 검증 문서·상담 패키지·로그인 프로필은 보존합니다.

- Local AI Studio의 Qwen3-TTS 사용 예제를 한국어 기본 음색 `Sohee`에 맞췄습니다. LocalAIHub 앱·CLI와 직접 실행 launcher의 기본 음색을 Sohee로 변경하고, 명시한 다른 음색은 유지합니다.

- 2026-10-17: `astra-team-building`, `figma-computer-use`, `session-continuity`, `ponytail-beck-tdd`, `unreal-agent`의 standalone·Plugin 배포와 Unreal Agent 전용 설치기를 제거했습니다. Marketplace는 `gptplease`, `swift-intelligence`, `local-ai-studio`, `macpilot` 4개만 제공합니다. 설치 안내·미러 동기화·배포 검사를 갱신하고 과거 검증 문서·사용자 작업 기록·별도 실행기와 모델은 보존합니다.

- 저장소와 Codex marketplace 이름을 `codex-skills`에서 `oozoofrog-plugin`으로 변경했습니다. 개별 플러그인 이름은 유지하고 카탈로그 표시명·GitHub repository URL·등록/설치/갱신 명령·Unreal Agent 설치기·배포 검사를 새 이름에 맞췄습니다. 과거 검증 기록과 폐기된 플러그인의 이전 선택자는 보존하며, 기존 설치·활성화·사용자 데이터는 자동 이전하지 않습니다. 같은 대화에서 구현한 MacPilot 소스·플러그인 배포본을 함께 게시합니다.

- `macpilot`에 `mac_record`를 추가했습니다. macOS 15+ ScreenCaptureKit으로 창·디스플레이·선택 영역과 오디오를 H.264/AAC MP4에 기록하고, 파일의 트랙·코덱·PCM 신호·시간별 프레임을 검사합니다. 마이크 없이 녹화하며 앱 귀속 오디오와 전체 시스템 오디오, 완료·무음·취소를 구분합니다. Safari와 실제 GUI Chrome의 YouTube 녹화, FFmpeg 독립 디코딩과 MCP 취소 검증을 별도 증거로 남깁니다.

- `macpilot`에 `mac_browser_developer`를 추가했습니다. Safari 웹 개발자 기능·Apple Events JavaScript와 Chrome 확장 개발자 모드를 실제 UI에서 조회·준비하고, 사용자가 네이티브 대화상자를 승인하면 선택한 설정 하나를 켭니다. 승인 플래그 우회 없이 취소·시간 초과·대상 변경을 차단하고 단일 클릭 후 값을 다시 확인합니다. 격리 Chrome의 실제 토글과 네이티브 승인 시간 초과를 검증하며, 테스트 승인 주입·Safari 상태 조회·사람의 실제 승인 검증을 구분합니다.

- `macpilot`를 `3.0.0`으로 확장했습니다. Swift 코어에 작업별 상태·취소·자원 잠금, 실제 macOS 화면의 화살표형 멀티 가상 커서와 접근 대상 창 강조, 통합 포커스, 제목 표시줄 없는 SCStream 라이브 프리뷰·숨김·재열기, 파일 해시·Finder 태그·CoreAudio 동작을 추가했습니다. 데스크톱 커서·대상 강조는 프리뷰와 독립적으로 유지하며 프리뷰 안에는 커서를 합성하지 않습니다. 커서는 작업·대상 라벨과 Bézier·minimum-jerk 이동을 사용하며 앞의 앱 창에 가려집니다. 프리뷰 드래그, 더블클릭·열기 버튼의 대상 활성화 후 프리뷰 종료를 지원합니다. Chromium 확장·Swift native host와 Safari Apple Events로 탭·DOM·프레임·업로드를 지원하며 Chromium 다운로드·상태 조회도 제공합니다. Safari 교차 출처 프레임·다운로드·screenshot은 호스트·네이티브 도구가 필요합니다. `_AXUIElementGetWindow` opt-in 백엔드와 private 심볼 조사 카탈로그, 로컬 오류 대기열·중복 방지·실제 Codex app-server 전송·응답 추적을 추가했습니다. 자동 전송은 명시적 설정이 필요하며 응답 완료가 코드 수정·배포를 뜻하지 않습니다. 전용 앱·Chrome·Safari·합성 파일·실제 Codex 진단으로 실행 검증하며 OS·브라우저별 미검증 범위를 문서에 분리했습니다.

- 기존 사용자 범위의 `macpilot` 스킬과 SwiftPM 소스·테스트·빌드 런처·검증 스크립트를 `macpilot/`로 가져왔습니다. 버전 `2.0.0`의 Plugin manifest·로컬 marketplace 항목·배포 미러를 추가했습니다. 편입 빌드에서 발견한 `public` 기본 인수의 `internal` 이미지 제한 상수 참조 오류는 `@usableFromInline`으로 수정하고 제한값과 호출 방식을 유지했습니다. 설치 경로에 의존하던 예시를 스킬 디렉터리 기준으로 바꾸고 바이너리·SwiftPM 캐시·화면·로그 증거를 Git과 미러에서 제외했습니다. 기존 전역 설치본과 MCP 설정은 변경하지 않습니다. 원격 게시·Plugin 설치·새 세션 노출·실제 앱 입력 검증은 별도 단계입니다.

- Jev 스킬·Plugin 전체(`jev-start`, `jev-blender-use`, `jev-computer-use`)와 전용 CLI를 제거했습니다. Marketplace·미러 동기화·설치 안내·배포 검사에서 해당 패키지를 제외했습니다. 아래 Jev 항목은 제거 이전의 변경 이력입니다.

- `jev-blender-use`를 `0.2.1`로 개선했습니다. Codex가 작업 규모에 맞는 절차를 선택하도록 하고 health·전체 예제·독립 검토·환경별 사전 시험을 매 작업의 필수 조건에서 제외했습니다. 기존 원본/후보 보호를 유지하며 완료 evidence와 명시적 Codex 판단을 조립하는 `completion-state`/`verdict`, plan 범위에 맞춘 MCP `inspect --plan`, 선택적 protected 목록 처리와 사용 중 schema/context 복구 지침을 추가했습니다.

- `jev-blender-use`를 `0.2.0`의 closed-loop Blender agent skill로 확장했습니다. CLI/bpy와 선택적 stdio MCP, plan·checkpoint·수치 validator·Vision receipt·기존 Jev 전송을 재사용한 strategy/risk/completion·scoped retry·benchmark 기록과 5개 실행 예제를 추가했습니다. 후보/최종 저장 분리, 보호 signature, 판정 freshness, mock/live 구분, 설치/복구/외부 통합 조사를 포함합니다.

- `jev-start`를 `0.2.0`으로 확장했습니다. 선택적 작업 맥락 진입점으로 역할을 명확히 하고, PR·위험·정책·테스트·release·구현 비교의 결정 위임 예시를 추가했습니다. 수치 임계값 비교·필수 조건·실행은 코드에 두고 Jev에는 근거와 기준이 있는 의미 판단을 맡깁니다. 매 세션·매 턴 강제 사용을 요구하지 않으며 API 지침과 앱별 실행 기능의 역할을 구분합니다.

- `jev-blender-use`에 신규 캡슐 로봇의 리그·두 걸음·상자 점프·착지·Cloth 망토·120프레임 렌더를 생성하는 전용 recipe를 추가했습니다. 재열기 후 evaluated 좌표로 발 접지 오류를 발견·수정했으며, background API 실행과 GUI 확인을 구분합니다.

- `jev-blender-use` Skill과 Plugin `0.1.0`을 추가했습니다. 저장된 Blender 장면 조사·정적 메시 미리보기·GLB 묶음 출력을 Python 실행기로 제공하고, 선택적 Jev 후보 판단을 별도 HTTP 단계로 분리했습니다. 원본 fingerprint·새 출력 디렉터리·미지원 상태 반환·Codex 확장 절차와 배포 카탈로그를 포함합니다.

- `jev-start`를 skills-only Plugin `0.1.0`으로 등록했습니다. 저장소 전용 스킬만 추가해 marketplace 업데이트에서 보이지 않던 배포 누락을 수정하고, 동일한 스킬·UI 파일을 Plugin 안으로 옮겨 중복 노출을 피했습니다. marketplace inventory·설치 안내·배포 검사와 저장소 배포 지침을 갱신했습니다.

- `.agents/skills/jev-start`에 작업 시작용 Jev 지침을 추가했습니다. GPT가 개발 보조에 유용한 좁은 의미 판단을 선택하고, 실제 호출 시 기존 `typesafe-ai`를 참조합니다. 본문과 UI 메타데이터만 제공하며 전용 실행기·Plugin·전역 설정은 추가하지 않습니다.

- `astra-orchestrator` Plugin을 제거하고 `astra-team-building` 0.1.0으로 대체했습니다. Astra·Sol·Luna와 thinking level을 난도·불확실성·검증 가능성에 따라 선택하며 고정 인원 대신 독립 과제·슬롯·격리 환경·공유 자원·통합 여력으로 팀을 조절합니다. 역할과 세션의 분리, 선택적 독립 검토, 모델/effort 재배정, 단일 복구 지점과 관측 증거를 정의했습니다. marketplace·설치 안내·배포 검사·행동 시나리오를 갱신하며 과거 작업 기록은 보존합니다.

- Jev standalone 스킬 9개와 저장소 내 설치기·운영 문서·전용 테스트를 제거했습니다. `~/.codex/skills`의 Jev 스킬 8개와 오래된 Jev 설치 백업·marketplace 스테이징 스냅샷도 정리했습니다.

- `unreal-agent` Plugin을 `0.1.2`, `local-ai-studio` Plugin을 `0.2.1`로 올렸습니다. 배포 버전과 설치 캐시 식별자만 갱신했으며 스킬 동작은 바꾸지 않았습니다.

- `scripts/install_unreal_agent.sh`를 추가했습니다. GitHub curl 명령으로 고정 upstream runner v0.2.0과 지정한 Codex Plugin을 설치합니다. Go 1.27+에서 로컬 빌드하고 관리본만 재설치하며, Codex marketplace/Plugin 목록을 확인하고 Codex 변경 전 config·inventory를 백업합니다. 기존 미관리 바이너리·충돌 marketplace·비활성 Plugin·인증은 건드리지 않습니다. 오프라인 fixture로 설치·재실행·충돌·실패 보존을 검증합니다.

- `local-ai-studio` Plugin을 `0.2.0`으로 갱신했습니다. LocalAIHub/CLI 또는 필요한 모델 그룹이 없을 때 소스 버전·저장 위치·용량·라이선스를 확인하고 요청 그룹만 설치한 뒤 원래 작업을 이어가도록 했습니다. 공개 소스와 로컬 체크아웃의 기능 차이는 실제 `ai --help`로 확인하며, 설치·readiness와 추론 결과 검증을 분리합니다. Plugin 자체에는 모델·런타임·미디어를 포함하지 않습니다.

- `local-ai-studio` standalone 스킬과 byte-identical skills-only Plugin `0.1.0`을 추가했습니다. 설치된 Local AI Studio `ai` CLI로 로컬 이미지·음성·영상·음악 및 영어→한국어 번역 작업을 실행하고 결과를 검증·전달합니다. 최신 CLI 발견, 사용자 지정 도구·출력 우선, 출력 경로 계약, readiness와 실제 추론 구분, Qwen Image 라이선스 확인, 대형 모델 직렬화 지침을 포함합니다. marketplace·미러 동기화·배포 검사·설치 안내를 갱신했으며 모델 가중치·생성 미디어·인증·실행기는 포함하지 않습니다.

- `unreal-agent` Plugin을 `0.1.1`로 올리고 runner 요청마다 작업 복잡도에 맞는 Codex 모델·thinking level을 선택하도록 지침을 추가했습니다. 사용자 지정 값을 우선하고 지원 여부를 확인하며, 현재 Codex 대화의 모델과 runner 모델을 구분합니다.

- 로컬 `unreal-agent/SKILL.md`를 내용 변경 없이 standalone 원본으로 추가하고 byte-identical skills-only Plugin `0.1.0`으로 등록했습니다. 명시적 호출 정책과 Codex의 결과 검토 경계를 유지하고 UI 메타데이터, marketplace 마지막 항목, 미러 동기화·배포 불변식 검사를 추가했습니다. 외부 runner·인증·모델 가용성이 필요하며 실행기 바이너리·인증 정보·MCP·app·hook은 번들하지 않습니다. 설치·호출 안내와 정적 배포 검사/실제 runner 실행·새 세션 노출의 검증 경계를 문서화했습니다. 전역 원본은 수정하지 않습니다.

- `ponytail-beck-tdd`에 기존 구현·테스트 점검 및 개선 경로를 추가했습니다. Test Desiderata·TDD Outcomes와 Meta TestGen-LLM·ACH, TestForge의 1차 자료를 조사해 실행 기준 확인, 기대값 근거, 문제별 개선 선택, 효과와 보장 보존 검증을 설계했습니다. 점검만 요청한 작업과 변경 요청을 구분하고, 기존 동작 테스트의 처음부터 통과, 실패 후보의 원인 분류, 필요한 범위의 결함 주입을 안내합니다. 커버리지 증가·테스트 개수·일괄 삭제·고정 반복 횟수를 의무화하지 않습니다. 두 격리 예제로 검증 기준을 확인했으며 실제 에이전트 행동 평가와 구분합니다.

- `ponytail-beck-tdd` Skill과 Plugin `0.1.0`을 추가했습니다. 켄트 벡의 공개 글 여섯 편을 근거로 한 번에 하나의 실패 테스트, 최소 구현, 통과 후 구조 정리와 조합 가능한 테스트를 안내하고 Ponytail의 간결한 구현 원칙을 결합합니다. 명시적으로 선택할 때만 적용하며 작은 테스트의 자동 삭제 규칙, 별도 실행기·MCP·Ponytail 의존성, 전역 개인 지시 변경은 없습니다. 원문과 적용 판단을 분리한 참고 자료, UI 호출 문안, marketplace 등록, 원본·Plugin 미러 동기화, 배포 검증과 설치 안내를 포함합니다.

- #45: `gptplease` 0.2.0에 지원 CUA 세션에서 호출하는 번들 상담 transport를 추가했습니다. 정책과 전송을 분리하고 Chat·Work 설정 readback, 실제 파일 첨부, 단일 Send, 전송 불명 상태, user/assistant ID 상관관계, 취소·읽기 복구, 전체 Markdown 및 artifact 참조 회수를 구현했습니다. 별도 서버·provider 변경·로컬 도구 역연결은 없습니다. 자동 계약 검사와 실제 계정 E2E의 범위·한계는 패키지 내 runtime-validation 문서에 구분합니다. 코드 블록의 UI 도구 모음은 본문 검사에서 제외하고 들여쓰기·줄바꿈을 보존하며, 업로드 파일명이 자동 변경된 경우에는 전송 전에 중단합니다.

- #31: 현재 README에서 제거된 릴리스 문서 링크가 다시 깨지지 않도록 루트 Markdown과 `docs/` 전체의 로컬 파일 링크 검사를 추가했습니다. 인라인 링크·이미지·참조 링크를 검사하고 코드 예시·외부 URL·문서 내부 anchor는 제외합니다.

- `session-continuity` Skill과 Plugin `0.1.0`을 추가했습니다. 일반 Codex 세션에서 기존 `AGENTS.md`·템플릿·task state를 보존하며 `.codex/work/<task-id>.md` 초기화, Git·관련 파일 대조 후 재개, checkpoint와 완료 정리를 지원합니다. Git 제외는 선택 사항이고 미실행 검증은 `NOT RUN`으로 기록합니다. 보조 도구의 격리 검사와 독립 에이전트의 오래된 state 재개 검증을 포함했으며, 자동 압축 감지·새 세션 생성·자동 commit은 제공하지 않습니다. Marketplace, standalone/Plugin 미러 동기화와 배포 검증에 등록하고 설치 안내를 추가했습니다. 사용자 환경의 실제 설치·새 세션 노출은 별도 확인이 필요합니다.

- `gptwork`를 `gptplease`로 이름 변경하고 Chat·Chat Pro 상담과 목적·복잡도에 따른 모델·사고 수준 선택을 추가했습니다. Luna/Terra/Sol/Astra를 작업 성격에 맞게 고르고 사고 수준은 별도로 조정합니다. 모드 미지정은 Work를 유지하며, 명시 설정·시간 및 비용 제한을 우선합니다. 자동 선택은 해당 모드의 실제 가용 후보를 활용하지만 명시한 조합이 없으면 보내지 않습니다. 같은 입력창에서 설정·실제 첨부를 확인한 뒤 한 번 전송하고 호출 세션이 완료 응답을 회수·처리합니다. 별도 설치 세션에서 Work Luna Light의 JSON 첨부·계산, Chat Sol High의 설계 검토, 같은 Chat의 Sol Pro 후속 응답을 완료 회수했고 원본·회수 첨부의 바이트 일치를 확인했습니다. 초기 스킬 목록은 삭제된 이전 캐시 경로를 가리켜 현재 설치 경로를 찾아 읽었으므로 최신본 자동 노출 성공과는 구분합니다. 기존 Work Astra 검증은 유지하며 Chat Astra 미노출을 Astra Pro 성공으로 취급하지 않습니다. `gptpro` Skill·Plugin·전용 런타임·설치/빌드 도구와 그 전용 검사를 제거하고 배포·문서·지침을 새 이름에 맞췄습니다. 과거 상담 패키지·승인·로그인 프로필은 보존하며, 제거한 런타임의 자동 검사·서명 수집·영구 receipt 보장을 새 스킬이 제공한다고 주장하지 않습니다.

- `figma-computer-use` Skill과 Plugin을 `0.1.1`로 갱신했습니다. 네이티브 Figma의 실제 생성·편집·컴포넌트·변수·프로토타입 이동/뒤로 가기·PNG 내보내기/가져오기를 검증했습니다. 표시된 입력값이 커밋되지 않는 포커스 문제, 숫자 AX setter 한계, 완료 후 붙여넣기 타임아웃, 연결 재초기화 및 파일 선택 절차를 지침에 반영했습니다. 기능별 실행 결과와 브라우저 연결·클라우드/이름 있는 버전 저장·고급 기능의 미검증 범위를 별도로 기록했습니다. 설치·릴리스 검증은 포함하지 않습니다.

- `figma-computer-use` Skill과 Plugin `0.1.0`을 추가했습니다. Figma MCP 대신 computer-use의 접근성 정보·스크린샷·UI 입력으로 탐색, 디자인 생성/편집, 프로토타입, 내보내기를 수행하도록 구성했습니다. 공식 매뉴얼 10개와 로컬 문서의 적용 범위를 검토해 내부 매뉴얼·출처 기록·호환성 기준을 추가했습니다. Figma 앱 `126.8.18`, 웹 제품 릴리스, CUA API, 스킬 버전을 분리하고 사용 시 변경 확인 및 요청 시 매뉴얼·버전·미러 동시 갱신 절차를 제공합니다. 원본/Plugin 동기화와 배포 검증에 새 패키지를 포함했습니다. 실제 관측은 Figma 홈·열린 탭의 읽기 전용 AX 연결이며 편집·재생·내보내기·클라우드 저장은 미검증입니다. 자동 감시·앱 업데이트·Plugin 설치는 수행하지 않습니다.

- `gptwork` Skill과 Plugin `0.1.0`을 추가했습니다. 사용자 요청을 독립적인 지시문으로 정리하고, 기본 모델 Astra와 난이도별 사고 수준을 설정·검증한 뒤 같은 Work UI 입력창에서 제출합니다. 호출한 세션이 응답 완료를 기다리고 전체 응답을 회수해 원래 요청에 따라 처리합니다. 생성 전용 요청만 대기를 생략하며, 부분 응답·중복 전송·중단 후 재개·검토와 수정 권한을 구분합니다. 기존 선택적 추천·네이티브 선전송 흐름을 제거했으며, 설정 확인 실패 시 전송을 보류합니다. 실제 새 Work의 Astra Light 응답과 Medium 후속 응답을 회수했습니다. 이전 대화를 복제하지 않은 새 세션에서 설치 스킬 자동 노출, JSON 파일 업로드, 첨부를 통한 고유값·합계 응답, 완료 회수 및 원본/회수 첨부의 바이트 일치를 검증했습니다. 검증한 업로드·첨부 확인·실패 처리 절차를 별도 reference로 추가했습니다. 이는 관측 UI 설정과 단일 JSON 사례의 증거이며 서버 내부 모델이나 모든 파일 형식을 검증한 것은 아닙니다. 기존 Desktop gptpro 런타임은 사용하지 않습니다.

- gptpro 첫 사용 안내를 개선했습니다. Codex가 Python CLI 실행 전에 필수 환경을 확인하고, 각 설정의 필요성을 안내한 뒤 사용자 선택에 따라 기존 설치 도구로 부족한 항목을 준비합니다. Launcher 선택, 사용자 직접 로그인, 연결·모델 확인, 중단 후 재개를 하나의 설정 지침으로 연결하고 이미 완료한 작업과 선택을 재사용합니다. 환경 설정 권한과 코드 전송 승인은 분리하며 설정용 시험 메시지는 보내지 않습니다. 스킬·매뉴얼·UI·Plugin 미러의 안내 변경이며 런타임·패키지 형식·버전은 유지합니다.

- `astra-orchestrator` Plugin `0.1.1`: 로컬의 간소화된 스킬을 배포본에 반영했습니다. 루트는 위임 판단·권한·완료 조건으로 축소하고 역할·검토 기준은 references로 분리했습니다. 고정 보고 항목, 무조건 위임, 횟수 기반 워커 교체를 제거했습니다. 기존 사용자 권한과 Git 안전 경계를 유지하며 서브에이전트/별도 Codex 작업 선택, Astra·effort·Standard 설정의 요청값/관측값 구분을 명시하고 UI·README를 맞췄습니다.

- gptpro `0.6.1`부터 버전 간 패키지 호환·마이그레이션을 지원하지 않습니다. manifest의 `runtime_version`이 현재 runtime과 정확히 일치해야 하며, 누락·불일치는 검증·승인·상담·응답 복구 전에 `PACKAGE_VERSION_UNSUPPORTED`로 거부합니다. 이전에 승인한 패키지도 업데이트 후 재사용할 수 없습니다. 기존 파일은 변환·삭제하지 않고, 새 상담은 새 패키지로 준비합니다.

- Git 삭제 컨텍스트와 현재 파일 선택을 분리했습니다. `git rm --cached` 후 남은 파일은 `--allow-untracked`일 때만 `tracked: false`로 포함하고, 같은 경로의 HEAD 삭제 diff와 함께 검증·승인할 수 있습니다. 파일↔디렉터리 교체도 지원하며, 정확히 선택한 경로의 diff가 비선택 하위 파일로 확장되지 않도록 제한합니다. 파일 한도와 지속 승인의 경로 목록은 현재 파일·삭제 경로의 합집합을 사용합니다.

- 삭제 diff를 강제 텍스트로 생성해 `.gitattributes`의 `-diff` 또는 NUL 바이트가 삭제 내용을 Git binary patch로 인코딩하여 비밀 탐지·UTF-8 검증을 우회하던 문제를 수정했습니다. staged/unstaged 비밀·잘못된 UTF-8 삭제 차단과 안전한 literal 경로 삭제의 원문 표시·지속 승인을 회귀 테스트로 확인했습니다. 현재 버전 패키지에서도 Git binary patch는 검증·승인에서 `DIFF_BINARY_ENCODED`로 차단합니다. 일반 문서·텍스트 diff의 같은 문구는 계속 허용하며, 구버전 패키지는 별도 버전 검사에서 거부합니다.

- PR #42 후속 수정: 선택 파일명을 Git literal pathspec으로 전달하고, 저장소 descriptor부터 각 상위 디렉터리와 마지막 파일을 symlink를 따라가지 않고 엽니다. HEAD 대비 삭제 파일은 stage 여부와 관계없이 같은 선택·제외·비밀정보 정책을 적용하며, 삭제 patch와 `diff.deleted_paths`를 inline header·manifest·지속 승인에 결속합니다. 검증은 현재 runtime 버전에서 준비한 패키지에만 적용합니다.
- GET-only `collect-response`가 목록의 `update_time`이 같아도 불일치 detail을 다시 조회하도록 수정했습니다. 정확한 메시지 ID·본문 대조와 최근 20개 제한을 유지합니다. 네 결함의 회귀 테스트를 추가하고 배포·실행 경로에서 제외된 ` 2.` 복사본 86개를 제거했습니다.
- 사용자 로컬 `astra-orchestrator`의 6개 파일을 내용 변경 없이 가져와 독립 Plugin `0.1.0`으로 추가했습니다. GPT-6 Astra 리더·워커·Git Steward·독립 리뷰어의 역할별 추론 정책을 제공하며, marketplace 선택 설치와 호출 방법·지원 환경·기존 로컬 스킬 중복 주의를 문서화했습니다. `gptpro` standalone installer와 기존 Plugin은 유지합니다.

- Launcher의 파일명·plist 표시명·오류 대화상자 제목을 `gptpro Launcher`로 통일하고, 원본 ChatGPT 테마에 주황색 실행 배지를 더한 PNG·macOS `.icns`와 재생성 스크립트를 추가했습니다. 설치·상태 확인에 아이콘 무결성 검사를 포함하며 기존 Launcher의 atomic 갱신·Trash 복구를 유지합니다. 실행된 Runner의 Dock·Cmd-Tab·메뉴·기본 창은 원본 ChatGPT 표시를 유지한다는 제한을 상태 출력과 문서에 명시했습니다.

- `gptpro/README.md`와 Plugin Skill 미러를 한국어 기능 안내로 재구성했습니다. Runner와 Launcher, 파일 선택과 불변 패키지, 두 승인 방식, 모델 검증, 단일 전송, signed 수집, 조건부 대화 분기 검증, GET 복구, 자동 import, receipt와 독립 평가의 이름·정의·한계를 구분하고, 설치·사용 흐름과 기존 자동 테스트·설치·실제 상담 증거를 정리했습니다. 배포에서 제외되던 standalone의 과거 ` 2` 문서·테스트 복사본 3개를 제거해 두 Skill 폴더 전체를 일치시켰습니다.

- Reject mixed valid/malformed SSE data batches instead of silently dropping invalid JSON. The bridge reports a sanitized stream failure without an uncaught binding-handler exception. Documented the observed topic-based handoff identity contract and bounded recent-20 recovery limit; removed an unsupported claim about how often branch-proof GET is needed.
- Verified a second signed-stream consultation with 261,496 outbound bytes and a 24,117-byte Korean review response. Automatic capture/import and a separate GET-only exact body/identity comparison passed. After the SSE/installer review fixes, new approved consultations also passed normal signed capture and controlled collector interruption followed by GET-only recovery; each package retained exactly one dispatch and reached independently accepted evaluation.
- Updated the local Skill and Launcher, then verified an independent installed-Skill consultation in a fresh Codex task: one dispatch, signed response capture, automatic import, zero tool routes, and accepted evaluation. Source, Plugin mirror, and installed Skill matched tree SHA-256 `2d6937d7a72e7345a0f9d5d8d9046d6c9bfb02bb279d86abff1dc08fb71421ac`. Installation hard-kill recovery and signed WebSocket reconnect remain separate limitations.
- Fixed installer rollback after staged publication fails: restore the existing installation even when the target path is absent, and retain its backup if restoration itself fails. Regression tests inject both publication and rollback failures without touching the real installed Skill.

- Verified the logged-in signed-stream first-turn path on 2026-09-05 with approved Schema-6 canary `20260904T163747Z-ask-ffe9bcc6`, Desktop `26.901.31953`, and exact `gpt-5-6-pro`/`standard`: one POST, signed completion, conditional zero-tool current-branch proof, automatic response import, and accepted independent evaluation. No standalone `collect-response` or resend was used. This is one uninterrupted canary, not reconnect/resume or general compatibility proof.
- Replaced the ChatGPT DOM completion observer and primary conversation polling with the POST `stream_handoff` and signed `conversation-*` WebSocket topic used by the current Desktop. The runtime validates the handoff turn identity, signed origin, authenticated recovery/catchups, conversation and turn IDs, parent stream-item chain, decoded deltas, and terminal `done`. A tool-role candidate or pre-handoff assistant/delta continuation may trigger a 30-second authenticated GET of only the known current branch after signed completion; it cannot supply response content or change the signed completion source. Missing handoff has no direct-completion fallback. The one-POST tombstone and no-resend rule remain unchanged; `collect-response` keeps separate authenticated GET correlation only as an explicit recovery command.
- `gptpro` 0.6 moves the normal Desktop endpoint to an isolated Runner process on loopback port 9223 with a dedicated owner-only profile. The ordinary ChatGPT app can remain open normally and no longer needs to be quit or relaunched with debugging flags. Listener verification binds the exact Runner profile and port; explicit alternate endpoints remain development diagnostics only.
- Simplified the Schema-6 Electron consultation to its minimal core: one secret-scanned `outbound.md`, one normal-Chat POST, signed-stream response capture, and independent Codex evaluation. Removed duplicate ZIP packaging, conversation continuation, and active legacy-schema verification.
- Hardened the one-send boundary with a pre-POST parent/child handshake, a durable `submission_dispatching` no-resend tombstone, package locking with revision checks, and one overall deadline across attestation, POST, and signed-stream completion. Failures retain only a fixed content-free last-stage label.
- A failed no-resend state or receipt write now stops before POST with `DISPATCH_EVIDENCE_WRITE_FAILED`; parent authorization failure and evidence-write failure have explicit zero-POST regression coverage. A transient listener process-table inspection failure is classified as retryable only while package diagnostics prove no submission was recorded.
- Desktop response capture now releases the app-host RPC result ID at decode while keeping its separate body pipe readable, requires SSE and a bounded raw POST `stream_handoff`, asks the private signing endpoint for a credential-free `wss://ws.chatgpt.com` URL, subscribes from offset `0`, and applies recovered catchups before live deltas and terminal `done`. Raw handoff detection precedes ordinary compact payload decoding, matching the installed Desktop handler. The Python parent closes authorization stdin and drains stderr concurrently so a child terminal error cannot masquerade as a hung consultation. Raw topic and signed URL are not persisted; only the topic hash, completion source, and optional content-free branch-proof label enter evidence. GET-only `collect-response` remains the explicit no-send recovery path.
- Stream validation now permits an incomplete assistant delta to omit `recipient`, while still rejecting every explicit non-`all` recipient immediately and requiring `recipient=all` on a completed assistant turn.
- Pro async tool-role snapshots are deferred until branch membership can be proven instead of being allowlisted by unstable metadata. Pre-handoff assistant evidence and signed delta continuation are also recorded as proof causes. After signed `done`, the runtime conditionally polls only the known conversation ID for at most 30 seconds and requires the deterministic user message, a zero-tool current branch, and exact signed assistant ID/visible-text equality. The same candidate without signed completion, a current-branch tool node, or any mismatch fails closed.
- Post-authorization child failures are normalized to non-retryable ambiguous state with GET-only recovery guidance, including the crash window before a `submitted` event. Branch proof has its own content-free progress stage, and completion evidence now requires an exact integer zero tool count plus a single string final text part.
- The signed WebSocket envelope's terminal `done` now supplies transport completion even when the last encoded SSE item remains `in_progress`; automatic import still requires final assistant text, message identity, `recipient=all`, and conditional exact-current-branch proof whenever compact branch provenance is ambiguous.
- Added an optional user-level `gptpro Launcher.app` plus install/status/uninstall commands. The deterministic native wrapper starts the real ChatGPT app with loopback-only CDP, refuses to stop an existing normal instance, installs no Login Item or daemon, and can be removed recoverably through Trash.
- Hardened launcher replacement with one owner-only process lock, macOS atomic exclude/swap renames, pre/post identity checks, managed-script hashes, explicit process-unknown and cross-volume errors, non-destructive cleanup warnings, and six user-visible ChatGPT mode states. Completed consultations now remind the user that prepared mode remains active until ChatGPT is manually reopened normally.

### Added

- `swift-intelligence` Plugin `0.1.0+codex.20260904035318`: Xcode의 SourceKit-LSP를 사용해 Swift 정의, 참조, 구현, hover, 심볼 및 진단을 읽기 전용 MCP 도구로 제공
- `gptpro` 0.5.0 clean-room Electron runtime for the logged-in macOS ChatGPT app. The Node 22+ CLI provides fail-closed `probe`, dynamic `models`, and one-message `ask` over loopback CDP to exactly `app://-/index.html`.
- Schema 6 `inline-immutable-snapshot` packages with secret/path scanning, Git identity, owner-only `prompt.md`, `system-prompt.md`, exact `outbound.md`, exact approval, standing approval v4, deterministic response wrapping, and independent Codex evaluation receipts.
- Package-specific canonical block framing verified directly from `outbound.md`. The fixed 262,144-byte limit, boundary collision check, raw newline preservation, exact model `gpt-5-6-pro`, normal-Chat mode, and outbound/system hashes are manifest- and approval-bound.
- `desktop-doctor`, safe `desktop-launch`, and `consult` commands. The launcher never terminates a running app and reports the one-time human relaunch checkpoint when remote debugging is unavailable.

### Changed

- Consultation delivery now uses the ChatGPT Desktop-owned authentication, integrity, DeviceCheck, conversation POST, signed response stream, conditional exact-current-branch GET proof, and separate GET-only recovery readback rather than UI automation or a custom ChatGPT App. Private contracts are isolated and explicitly treated as unstable rather than public OpenAI APIs.
- Owner-only runtime state moves to `~/Library/Application Support/gptpro/desktop/v5/`. Each consultation binds disclosure and delivery separately as `context_transport=inline-immutable-snapshot` and `delivery_channel=desktop-electron`.
- Model selection uses an exact ID from the live logged-in catalog and fails on missing or ambiguous intent. The default is `gpt-5-6-pro`; no static entitlement fallback or silent model downgrade exists.
- Repository context is sent directly as one verified `outbound.md` user message in normal Chat. Context over 256 KiB is reduced by selecting fewer files, never by automatic summary, split, truncation, or omission. Follow-up questions use a new package.
- Installation is a single-package atomic `gptpro` update. It retires an installed legacy companion only after terminal authorization, non-live controller, and exact-child stop evidence are verified; historical package files remain untouched and are unsupported by the current runtime.

### Removed

- Browser, Chrome, Computer Use, manual Send/Copy, custom ChatGPT App, Developer Mode, Secure MCP Tunnel, and `gptpro-mcp` from the active consultation and distribution path.
- Ungoverned direct Node submission, arbitrary Node `--output`, local-function signatures, repository tool-loop/audit, tool-result stdin continuation, conversation continuation, server-tool fallback, and the v0.4 local-tool capability gate. Internal `ask` now requires the parent approval handshake. Any explicit non-`all` assistant route fails immediately; a tool-author node fails when exact current-branch proof places it on the accepted branch, always without resend.
- New Schema 3/4/5 consultations, active legacy-schema verification, and standing approval v3 reuse. Historical files remain untouched. The current runtime does not verify or migrate them, and they cannot authorize delivery.
- Repository writes, shell/build/test, Git mutation, arbitrary filesystem/network tools, credential extraction, remote CDP, and automatic resend after ambiguous dispatch.

## [0.2.x development history]

### Fixed
- `gptpro` Web MCP package preparation now reuses an already verified owner-only Tunnel profile after a Codex restart without requiring the raw Tunnel ID again. Secretless `preflight` and bounded `mcp-profile-list` resolve one exact ready profile; an explicitly confirmed `mcp-profile-default` stores only its name and profile hash. Preparation binds the package-specific Tunnel hash internally, approval also binds the profile source/hash, activation rejects profile drift, ambiguous or stale defaults fail closed, legacy transient-ID preparation remains verifiable, and `mcp-status --summary` omits per-event protocol rows while retaining their count and final integrity evidence
- `gptpro` evaluation metadata now validates optional applied Git identifiers as full lowercase object IDs and supports an exact-prior-hash `correct-evaluation` command. Corrections replace the complete advisory verdict/evidence artifact while preserving the original `evaluated` receipt and appending a phase-preserving `evaluation_corrected` event; stale corrections and direct artifact/state divergence fail closed
- `gptpro` now tolerates the safe same-directory `FileExists` race when concurrent package lifecycle processes create their shared owner-only lock directory: the loser reopens the raced component with the existing `openat`/`O_NOFOLLOW` boundary and validates it instead of failing with `RUNTIME_STATE_UNSAFE`, while raced symlink or non-directory substitution still fails closed. A cross-process barrier regression test now proves that two sibling packages racing to bind one canonical Chat URL produce exactly one submitted receipt and one `CHATGPT_THREAD_URL_REUSED` loser
- `gptpro` now validates and scans Tunnel identities against the current official `tunnel_[a-z0-9]{32}` contract used by the pinned client. It rejects previously tolerated nonofficial legacy-shaped values before package creation, while no longer excluding implementation files merely because ordinary identifiers such as `tunnel_client_binary_sha256` resembled the former overbroad pattern; regression coverage keeps the current Web MCP implementation and test sources packageable without weakening exact resolved-ID reflection checks
- `gptpro` now treats ChatGPT's immediate `/c/WEB:<temporary-id>` post-submit route as transient rather than a recordable conversation identity, tells the operator to keep the same Chat open until canonical `/c/<id>` appears without resending, preserves the approved phase after rejection, and rejects URL query strings or fragments so they cannot enter receipts or response-monitor prompts
- `gptpro` submission now fails closed unless the operator confirms an empty new general Chat with zero prior turns and supplies its canonical URL. State and receipt bind `new-general-chat-empty-v1`, destination, model, transport, exact outbound artifacts, and connector identity; one trailing slash is normalized and a URL already used by a sibling local handoff is rejected. The sibling scan and receipt commit are serialized by a bounded cross-process root lock, while unsafe history or lock contention leaves the package approved without authorizing resend. Submitted packages predating this contract are not upgraded or treated as current evidence

### Added
- `gptpro` split-install transition safety: the optional `gptpro-mcp` component now provides mutation-free exact-session `transition-evidence` and an explicit owner-only `gptpro-mcp-residual-ownership-v1` adoption receipt. Installer dry-run and actual update share the same decision path, require terminal package evidence, keep `ownership_transferred` separate from `exact_child_stop_proven`, preserve receipts across exact-session archival and crash/retry, reject stale runtime/package/component bindings, and record only the verified machine-global receipt hash in the install descriptor. Operational MCP profile/package/approval/activation commands now enforce the exact base capability/tree handshake, while legacy offline verification and stop/recovery diagnostics remain available. The ChatGPT-visible read-only tool catalog and wire schema remain byte-identical and hash-pinned.
- `gptpro`/`gptpro-mcp` 선택 패키징: 기본 0.2 browser-first Skill에서 MCP runtime·Tunnel lifecycle·운영 진단을 제거하고, 이를 explicit-only `gptpro-mcp` 0.1 standalone/Plugin에 보존했습니다. 두 패키지는 독립 Marketplace 항목과 deterministic mirror를 가지며, owner-only install descriptor와 capability handshake가 정확한 base context 계약을 검증합니다. 구형 통합 설치의 미해결 MCP 상태는 호환 선택 구성요소 없이 update하지 않고, 기본 패키지는 선택 구성요소 없이도 Schema 2 실행과 legacy package의 읽기 전용 offline 검증을 유지합니다.
- `gptpro` browser-first consultation facade: owner-only platform state outside repositories, exact-repository or explicit trusted-root disclosure policies, directed Schema-2 paste preparation, official-Chrome JSON handoff/observation contracts, one-attempt Send evidence, canonical conversation and next-assistant-turn binding, bounded response waits, deterministic runtime response wrapping with distinct captured/wrapper hashes, and mutation-free browser readiness diagnostics. The normal path no longer requires Developer Mode, a custom MCP app, Secure MCP Tunnel, repository `.gptpro` initialization, or package-by-package approval when a bounded browser policy matches; existing commands and legacy packages remain verifiable.
- `gptpro` 범위 제한형 상시 승인: 사용자가 한 번 정확히 승인한 directed Schema-4 package에서 repository-local profile을 dry-run/confirm 방식으로 만들고, 이후 package가 같은 repository·Git identity·path·mode·model·app/workspace·Tunnel profile·dirty policy·task/file/MCP budget 안에 있을 때만 새 exact-package approval receipt를 자동 기록합니다. Profile은 owner-only `.gptpro/standing-approvals`에 저장되며 30일 이내 만료·명시적 철회·hash/권한 검증을 지원합니다. 외부 evidence/supplement, analysis note, 브라우저 로그인/OAuth/불확실한 Send, 범위 확대는 계속 attended exact approval 또는 사람 checkpoint를 요구합니다.
- `gptpro` 실패 진단 보고 계약: `--error-format json`이 기존 workflow·runtime 오류를 안정된 정제 JSON으로 반환하고 argument/예상 밖 예외에서도 secret·traceback을 숨깁니다. 새 `diagnostic-status`는 package recovery, lazy expiry, lock/runtime 생성, receipt/audit/state 쓰기 없이 기존 package·Tunnel·controller lease를 관찰하며, Skill은 실패·차단·증거 부족 시 전송/승인/저장소 변경과 재시도 안전성을 포함한 일곱 항목을 사용자의 언어로 빠짐없이 보고합니다.
- `gptpro` supplemental text documents: repeatable `--supplement LABEL=/ABSOLUTE/PATH` captures owner-controlled, no-symlink, secret-scanned strict-UTF-8 snapshots without requiring browser file upload. The source locator is local-only and cannot be reflected into outbound task/model/app/workspace metadata. Schema 2 supports bounded paste with independent supplement-set hashing and now cross-checks approval state against the exact receipt/manifest/outbound contract; Schema 4 reuses the approved evidence/artifact-read contract and shared limits without expanding repository paths or the seven-tool read-only catalog. GitHub, text-file, and schema-3 `mcp-read` combinations fail closed, and standalone/Plugin structure validation covers the new reference
- `gptpro` bounded response-completion monitor: after one visibly confirmed empty-new-Chat submission records the exact canonical ChatGPT conversation URL, Codex can attach a same-task heartbeat that checks only that conversation every two minutes for at most 15 runs/30 minutes. Monitor creation and terminal cleanup are additive hash-chain receipt events for schema 2/3/4; status distinguishes response collection retry from the always-forbidden prompt resend, prevents duplicate automatic monitors, and supports one-shot `send_message_to_thread` recovery when the original Codex task ended before collection
- `gptpro-mcp` explicit schema-4 `mcp-research` collaboration: an immutable local repository snapshot includes a bounded workspace index, a diff against the exact prepared Git SHA (including selected deletions), and explicitly selected secret-scanned UTF-8 evidence. Seven static tools expose only read/fetch operations; Pro returns findings in visible Chat, while separately approved exact-byte Codex context notes may be published to an owner-only ledger for later `gptpro_analysis_status` reads. Repository/local-state MCP writes, shell/build/test execution, Git mutation, network fetch, arbitrary filesystem access, CDP/desktop-renderer automation, and local tool relay remain absent. Stable worktree capture, HEAD/artifact size bounds, note receipt cross-binding, first-cause crash recovery, immutable expiry evidence, and response-import stop gates fail closed. The CLI `auto` transport remains non-MCP, and only an explicit `$gptpro-mcp` selection may propose this advanced package; standalone/Plugin packages retain mirror validation
- `gptpro` 한국어 사용자 매뉴얼: 터미널 없이 시작하는 설치·첫 상담, 다섯 모드와 전송 방식 선택, package-specific 승인, 사람 참여형 ChatGPT 단계, 실험적 read-only Web MCP 운영, 응답 검증, `.gptpro/` 관리와 문제 해결을 쉬운 용어로 안내
- `gptpro` opt-in Tunnel request-correlation diagnostic: a dedicated activation can read one bounded official v0.0.12 private admin-log snapshot over its owner-only Unix socket after revoke, convert allowlisted outer/JSON-RPC/connector request identifiers immediately to per-session HMACs, and align only complete evidence with the receipt-bound protocol trace and disclosure audit. Raw identifiers/payloads and the HMAC key are not persisted, normal logging remains `warn` to `/dev/null`, incomplete evidence is inconclusive, every durably audited physical call and committed returned byte remains budgeted, and the write-tool gate stays blocked
- `gptpro` owner-only MCP protocol diagnostics: a package-local, full-runtime-bound, mode-`0600`, 64-event hash chain retains only allowlisted decision/processed/response-flush sequence and version evidence, excludes IDs/client metadata/arguments/content/credentials, binds activation headers and active-session exact-stop final summaries into receipts, marks pre-active failure evidence as header-only rather than falsely lifecycle-bound, fingerprints safely readable invalid bytes, preserves forced-stop or unsafe-trace evidence without erasing disclosure audit evidence, and detects post-stop rewrites with `mcp-protocol-trace`
- `gptpro` experimental Phase-3 Web MCP runtime: owner-only user-global one-package authorization, package-local fail-before-return disclosure audit, explicit probe/activate/status/stop lifecycle, and cooperative exact-controller shutdown. The official `tunnel-client` v0.0.12 public foreground `init`/`doctor`/`run` flow is used; activation readiness additionally requires `health --require-control-plane-poll`, while ChatGPT Developer Mode, account/app/workspace selection, and prompt submission remain attended human steps
- `gptpro` Web MCP execution hardening: key-bearing Tunnel operations require the no-secret probe's exact binary path/hash, validate and bind the owner-only official-init profile, force canonical OpenAI control-plane/system-trust/no-proxy settings, pass a finite secret-filtered child environment, confine health/admin to an activation-owned owner-only Unix socket with no TCP listener, suppress persistent Tunnel logs, and hash an isolated absolute Python command (`-I -S -B -Xpycache_prefix=/dev/null`) that ignores user-site/startup injection and source-adjacent bytecode
- `gptpro` dependency-free Phase-2 Web MCP stdio core: exact three-tool legacy catalog, deny-all default authorization boundary, strict no-extraction immutable ZIP verification, HMAC-bound pagination, bounded literal search/read, cancellation, stable sanitized errors, and protocol/entrypoint tests. Phase 3 layers active authorization, audit, and Tunnel lifecycle on this core; logged-in ChatGPT Web E2E remains a separate evidence gate
- `gptpro` explicit `mcp-read` schema-3 foundation: browser delivery와 Secure MCP Tunnel connector를 context transport와 분리하고, immutable local ZIP의 최대 공개 file/hash set·정적 read-only tool schema·limits·TTL·package-bound Tunnel hash를 이중 사용자 승인에 결속
- `gptpro/references/web-mcp.md`와 dependency-free foundation tests: gptpro package/runtime artifacts의 raw Tunnel ID 비지속, owner-only official profile 경계, prompt-only outbound, schema-2 호환, 변조 및 허위 active-session 차단을 검증
- `gptpro/scripts/validate_structure.py`: PyYAML 없이 standalone/Plugin 구조, frontmatter, 링크, prompt placeholder, Python 문법·실행 모드와 mirror hash를 검증하는 표준 라이브러리 도구
- `gptpro` Skill: plan/ask/review/debug/architecture 모드, Git SHA와 packaged-tree pinning, secret/exclude scan, manifest/archive hash 검증, 승인 gate, visible Chrome handoff, response import, receipt/state, advisory 검증 계약
- `gptpro` skills-only Plugin과 repo Marketplace: Codex Plugin 브라우저 및 `$skill-installer` 기반 네트워크 설치 경로
- Plugin manifest, Marketplace entry, standalone/Plugin Skill mirror 일치 검증 테스트와 설치 문서
- `scripts/manage_skills.py`: `gptpro` 설치 상태 조회, dry-run, hash-checked atomic update
- 선택 설치 운영 문서와 단위/통합 테스트

### Updated
- `gptpro` trigger and UI guidance now align on the integrated project workflow: explicit project/repository consultations that require Pro to inspect, search, or navigate actual context propose narrowly scoped `mcp-research`, then stop at exact disclosure/ledger approval before activation or Send. Small fixed-context or explicitly requested GitHub/text consultations retain their ordinary path, and the legacy three-tool `mcp-read` is chosen only when specifically requested
- `gptpro` supplemental-document hardening now reconstructs Schema-2 context and deterministic paste bytes from the verified archive, rejects extra supplement keys and inconsistent empty/non-empty totals or hard limits, cross-checks Schema-4 supplemental totals against the evidence subset, and rejects evidence/supplement lines that the approved artifact reader cannot return. Source-locator reflection uses case-folded Unicode normalization; unresolvable `~user`, unsupported secure-open capabilities, symlinks, hard links, FIFOs and other unsafe local inputs fail with bounded errors. User examples use directed repository selection, distinguish a small complete payload from a small document, disclose local shell/process/tool-log locator visibility, and explain ChatGPT's visible `pasted text` rendering without reclassifying transport or approval
- 저장소의 현재 트리, 설치 도구, 운영 문서, Plugin marketplace를 `gptpro` 단일 패키지 계약으로 정렬
- `gptpro` 사용 문서를 일반 GitHub-first 상담과 명시적 schema-4 `mcp-research` 상담으로 나누고, 바로 복사할 수 있는 요청 예시, 사용자·Codex·ChatGPT Pro 역할 분담, package-specific 세 범위 승인, attended ChatGPT 단계, 별도 승인 context note, revoke/stop·응답 검증까지의 실제 운영 순서를 추가
- `gptpro` schema-3/4 disclosure accounting now charges the canonical bytes of the complete model-visible MCP success result—including structured metadata, hashes, cursors, counters, and the fixed text envelope—rather than only tool-specific evidence-body estimates. New audit schema 2 binds this meaning as `complete_model_visible_result_v1`; schema-1 logs remain verifiable but are labeled `legacy_tool_body_estimate` and cannot accept new calls. Audit versions now require exact JSON integers, every current audit requires the exact accounting pair, schema-4 requires it defensively before package publication, and schema-3 compatibility requires an actual legacy audit with omitted bindings rather than stripped current fields. Once MCP readiness is established, a structurally valid unadvertised tool name reaches the governance boundary, consumes one call only after a durable zero-content rejection, and returns JSON-RPC `-32602` with stable code `MCP_INVALID_ARGUMENT`; the audit uses a reserved label plus requested-name hash without retaining the raw name. Pre-append audit failure no longer desynchronizes the in-memory counter; a post-append failure reconciles any provable counters, latches the process session, and best-effort faults/closes persistent authorization instead of guessing or duplicating work. Stop/recover rejects a validly rehashed audit whose activation-time header identity changed, distinguishes proven evidence mismatch from operational recovery failure, and completed package/receipt evidence must match the actual footer's full recorded state and close reason. A valid close-before-package crash window remains recoverable, status never reports its closed audit as effectively active, and an idempotent rerun reconciles an already-terminal exact global authorization and closed audit into the package receipt without inventing child-stop evidence
- `gptpro` foreground lifecycle now blocks `SIGINT`/`SIGTERM`/`SIGHUP` before the first durable activation write, hands that mask to the supervisor until its handlers are installed, and keeps stop signals blocked through authorization denial, exact-child termination, terminal evidence recording, and controller-lease release. A final exact-session `activating` check holds the cross-process runtime-state lock through Popen ownership, so a terminal denial committed first creates no Tunnel child. Transient denial writes are retried and re-read from durable state; persistent failure leaves explicit orphan recovery rather than false stop evidence. `mcp-stop` also validates the exact owner-only archived terminal session when a concurrent new activation replaces `active.json`, avoiding a false manual-review result after the old exact child was already proven stopped
- `gptpro` Web MCP lifecycle evidence now distinguishes terminal authorization denial, actual authorization status, and a verified package-scoped revocation receipt; emergency `faulted` denial is no longer reported as successful revocation, and a completed external revoke cannot be rewritten as a package-local activation failure by a late observer
- Failed activation now records a separate additive `mcp_activation_stopped` receipt only after the exact Tunnel child return code is observed, binding forced termination and final trace identity without fabricating the normal `mcp_stopped` path or an audit/footer. Missing or damaged package evidence leaves a receipt-free machine-global stop fact; restoring the exact package permits only a matching false-to-true receipt reconciliation. A terminal authorization cannot be archived for a new session while its exact controller lease is still live or while child-stop status remains unproven. Attended orphan-process confirmation is recorded separately and never presented as exact-child evidence
- The foreground supervisor waits for control-listener registration before starting the Tunnel child, linearizes child creation/remote-stop acknowledgement/final publication, restores the child's pre-gate signal mask through an isolated same-PID exec launcher, and emits the committed active event as one bounded nonblocking line. It preserves first terminal causes, reports listener/signal setup and restoration failures with stable codes, closes slow/in-flight control frames, and quarantine-claims then rechecks owner/device/inode before unlinking; a raced replacement is restored, while an identity-unverifiable post-bind socket is left closed for explicit `mcp-recover`
- The foreground Tunnel now enters a separate process session so terminal/process-group signals stop at the controller, which revokes authorization before terminating the exact Popen-owned child; PID/health/return-code and pinned same-PID exec evidence remain unchanged
- The supervisor now binds a random private staging Unix socket, proves that pathname reaches its exact listener with a bounded nonce exchange and same-process peer-PID checks before pinning it, publishes that inode to the well-known control path with an atomic no-clobber hard link, verifies both identities, and removes only the exact staging inode without adopting or deleting a raced replacement
- The Web MCP protocol keeps each tool-call JSON-RPC ID reserved until its success or error response completes the local write/flush attempt, so writer backpressure cannot admit a second repository-tool dispatch with the same ID; cancellation and broken-output paths still release the reservation in a final cleanup boundary
- `gptpro` request-correlation hardening: the private admin-log diagnostic is now gated to the exact official `0.0.12+881c9a8...` contract without narrowing ordinary Tunnel compatibility, verifies the Unix peer against the owned child PID, enforces a wall-clock snapshot deadline, requires contiguous exact event shapes and a closed receipt-bound final trace, treats terminal errors/late responses/zero-tool windows as inconclusive, and removes stable unkeyed join hashes from terminal output in favor of session-local group ordinals while documenting their pre-existing owner-only audit retention
- `gptpro` Web MCP shutdown now treats the pinned Tunnel's close-stdin-then-`SIGTERM` sequence as one attended parent-stop condition: the child signal handler records no I/O and the normal read loop must still observe EOF before it writes a `parent_shutdown` footer. Open traces remain open, protocol breaks now make request correlation explicitly `REQUEST_CORRELATION_PROTOCOL_BROKEN`, and terminal evidence distinguishes parent shutdown from an ordinary stdio EOF
- `gptpro` Web MCP diagnostics now separate protocol stream closure from controller-observed runtime stop and final stop-receipt binding through a stable `terminal_evidence` summary. A valid receipt-bound `closed: false` prefix is reported as `runtime_stopped_protocol_eof_unobserved` rather than implying a live authorization or fabricating a footer; documentation also names observed repeated calls as upper-layer duplicate dispatch and keeps every durably audited physical call and committed returned byte in the fail-closed budget
- `gptpro` schema-3 prompts now disclose the exact package-specific MCP hard limits and require an explicitly bounded first `gptpro_package_info` request plus explicit search bounds, preventing static schema defaults from consuming a narrow approved call budget while retaining fail-closed accounting for invalid or rejected attempts
- `gptpro` Web MCP legacy request compatibility now idempotently answers repeated same-version `initialize` requests only in an already-ready no-discovery lifecycle, accepts the MCP 2025-11-25 optional object-valued `_meta` and omitted `arguments` shapes for exact allowlisted `tools/call`, discards `_meta` before dispatch, and continues to reject different versions, discovery-path post-ready reinitialization, unknown keys, and task augmentation
- `gptpro` Web MCP request execution now recognizes the logged-in ChatGPT Tunnel sequence that omits `notifications/initialized`: only `initialize` plus one identical supported-version replay, followed by a structurally valid allowlisted `tools/call` with no preceding `server/discover`, can enter an explicitly traced request-scoped compatibility state. Standard discovery still requires the notification; mismatched versions, malformed/unknown calls, `tools/list`, and unrelated duplicate initialization remain denied
- `gptpro` Web MCP legacy handshake now tolerates the observed Tunnel startup-probe pattern by replaying exactly one identical supported-version `initialize` while initialization is acknowledged but not ready; the standard discovery lifecycle still rejects third, different-version, or post-ready duplicates and keeps tools locked until `notifications/initialized`
- `gptpro` Web MCP profile lifecycle now detects Homebrew/Python interpreter-path drift without resolving credentials and supports an explicitly confirmed, same-Tunnel atomic staged refresh behind a machine-global profile/controller flock and proven-safe terminal controller lease, rejecting missing/unsafe/live lease ambiguity, restoring failed replacements byte-for-byte, and reporting retained private-stage cleanup separately
- `gptpro` Web MCP legacy stdio handshake compatibility: ChatGPT's `server/discover` legacy fallback closes tool readiness and opens a fresh initialization lifecycle over the persistent Tunnel child; tools stay denied until a new `notifications/initialized`
- `gptpro` schema-3 보안 경계 강화: structure validator가 candidate Python을 실행하지 않고 canonical schema source hash와 static contract를 함께 검증하며, 참조된 Tunnel secret 환경 변수를 모든 Git child에 전달하지 않고, 새 handoff/archive를 각각 0700/0600으로 생성하고 Plugin starter prompt를 공식 배열·길이 규격으로 검증
- `gptpro` `auto`를 GitHub-first로 확장: 선택 파일과 HEAD 바이트 일치, github.com 원격 ref/PR head의 SHA 검증, immutable commit·경로 allowlist pinning, prompt-only 전송, 사람 소유 App 권한 checkpoint, 응답 attestation 검증 및 text fallback 사유 기록
- `gptpro`에 로그인·OAuth/app scope·권한·파일 선택·모델 확인·수동 전송·불확실한 제출·response export를 정상적인 attended human checkpoint로 다루는 read-only `human-handoff` workflow 추가
- `gptpro` 첫 사용 시 `.gptpro/handoffs`와 Git 제외 규칙을 preview 후 선택적으로 구성하는 멱등 `init` workflow 추가
- `gptpro` 기본 전달을 ZIP 업로드에서 `auto` 선택형 구조화 텍스트(`paste`/`text-file`)로 변경하고, 실제 전송 bytes/hash에 승인·receipt를 결속

### Removed
- Restart/new-task installation guidance from `gptpro` onboarding and Plugin installation docs; discovery troubleshooting now checks the installed path, package hash, and Plugin activation directly
- `gptpro`와 직접 관련 없는 이전 저장소 구성 제거
