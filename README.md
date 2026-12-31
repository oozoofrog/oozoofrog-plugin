# oozoofrog-plugin

Codex and Claude Code Plugins for code navigation, product design, writing, and other focused workflows. Choose the Plugins that fit your work and install them individually.

English | [한국어](README.ko.md)

## Install

Register the remote marketplace, then install a Plugin. This example selects Swift Intelligence; the catalog below lists the other selectors.

```sh
codex plugin marketplace add oozoofrog/oozoofrog-plugin --ref main
codex plugin add swift-intelligence@oozoofrog-plugin
codex plugin list --json
```

For another Plugin, replace `swift-intelligence` with its name: the selector is `<plugin>@oozoofrog-plugin`, where `<plugin>` is the name you choose. To refresh an already registered Git marketplace before installing, run `codex plugin marketplace upgrade oozoofrog-plugin`.

### Claude Code

The same Plugins are available from the Claude Code marketplace in this repository, using the same `<plugin>@oozoofrog-plugin` selectors.

```sh
claude plugin marketplace add oozoofrog/oozoofrog-plugin
claude plugin install swift-intelligence@oozoofrog-plugin
claude plugin list
```

To refresh an already registered marketplace, run `claude plugin marketplace update oozoofrog-plugin`. In Claude Code, skills load by their descriptions or as `/<plugin>:<skill>`; the `$<skill>` examples below are Codex syntax. See [Claude Code](docs/plugin-installation.md#claude-code) for MCP differences.

These commands fetch the published remote marketplace, not unpublished changes in this checkout. The catalog below describes the **local checkout**, so a listed Plugin or change may not yet be published remotely. For local checkout registration, platform requirements, existing installations, and standalone options, see [Plugin installation](docs/plugin-installation.md).

A local package, remote publication, installation and enablement, skill exposure in a new chat, and verified behavior are separate states. Check each state relevant to your task; repository tests alone do not establish installation or runtime behavior.

`auto-flow` and `guided-execution` are retired; use [graph-flow](https://github.com/oozoofrog/graph-flow) for multi-step planning, delegation, and verified execution. Remove existing installations through your host's Plugin removal feature; in Codex, this also clears settings and caches. Removing marketplace entries does not uninstall existing copies; see [retirement guidance](docs/plugin-installation.md#retired-plugins).

## Choose a Plugin

Each selector ends in `@oozoofrog-plugin`. Links open the skill or its detailed documentation in this checkout.

| Plugin selector | Use it for |
| --- | --- |
| `swift-intelligence@oozoofrog-plugin` | [Semantic Swift navigation](plugins/swift-intelligence/skills/swift-intelligence/SKILL.md) using SourceKit. macOS, Xcode with Command Line Tools, and Python 3 are required; the Plugin includes MCP configuration. |
| `local-ai-studio@oozoofrog-plugin` | [Requested local AI Studio or on-device model work](plugins/local-ai-studio/skills/local-ai-studio/SKILL.md), including separate Whisper transcription and timestamp estimates on Apple Silicon. See [model setup](#local-ai-studio). |
| `korean-product-writing@oozoofrog-plugin` | [Write or edit Korean product copy and guidance](plugins/korean-product-writing/skills/korean-product-writing/SKILL.md), preserving facts and conditions; excludes literary creation and legal contract texts. |
| `interface-first-design@oozoofrog-plugin` | [Design or review product screens and interactions](plugins/interface-first-design/skills/interface-first-design/SKILL.md); see [scope](#interface-first-design). |
| `refactor@oozoofrog-plugin` | [Refactor code while preserving behavior](plugins/refactor/skills/refactor/SKILL.md), or integrate SwiftLint into project builds; see [Refactor](#refactor). |
| `decisions@oozoofrog-plugin` | [Get typed judgments with probabilities](plugins/decisions/skills/decisions/SKILL.md) from OpenAI Decisions or TypeSafe Jev, and save their API keys in the macOS Keychain; see [scope and prerequisites](#decisions). |
| `handoff@oozoofrog-plugin` | [Keep work state in a project-local handoff document](plugins/handoff/skills/handoff/SKILL.md) so a new Claude Code session continues after `/clear` without relying on compaction; see [Handoff](#handoff). |
| `model-fit-review@oozoofrog-plugin` | [Review your own past sessions to learn which Claude model and effort fit a task](plugins/model-fit-review/skills/model-fit-review/SKILL.md), with case cards, two practice rounds and optional blind replays; see [Model Fit Review](#model-fit-review). |
| `apple-app-design-audit@oozoofrog-plugin` | [Audit and improve a native Apple app's design](plugins/apple-app-design-audit/skills/apple-app-design-audit/SKILL.md) against the HIG and Liquid Glass by running the app; see [Apple App Design Audit](#apple-app-design-audit). |
| `review-moment@oozoofrog-plugin` | [Choose and implement an app-specific StoreKit review request](plugins/review-moment/skills/review-moment/SKILL.md) for iOS or macOS. |
| `wild-reading-coach-builder@oozoofrog-plugin` | [Build a personal reading coach](plugins/wild-reading-coach-builder/skills/wild-reading-coach-builder/SKILL.md) from a book or supplied excerpts. Each edition has a reading index, source references, and a private reading record. On request, the coach writes a local experiment page that shows the reader's prediction beside the result they report. |
| `fstack@oozoofrog-plugin` | [Run engineering playbooks with scoped evidence and verification](plugins/fstack/skills/fstack/SKILL.md); see [fstack](#fstack). |
| `project-wiki@oozoofrog-plugin` | [Keep a per-project Obsidian wiki of episodes, lessons and knowledge](plugins/project-wiki/skills/project-wiki/SKILL.md) that the owner and the agent improve together; see [Project Wiki](#project-wiki). |
| `korean-tech-writing@oozoofrog-plugin` | [Korean developer documents](plugins/korean-tech-writing/skills/korean-tech-writing/SKILL.md) and [PR suggestion reviews](plugins/korean-tech-writing/skills/pr-suggest/SKILL.md): Use when writing or editing Korean developer documents (specs, ADRs, READMEs, runbooks, API references, agent rule files such as CLAUDE.md, AGENTS.md and SKILL.md, code comments, commit messages, PR descriptions and review comments) so that requirement strength follows RFC 2119 and RFC 8174, sentences follow ASD-STE100 clarity principles, and facts and verification levels stay exact. 한국어 개발 문서를 쓰거나 다듬을 때 사용한다. UI 문구는 korean-product-writing을 쓰고, 문학 창작과 법률 계약 원문은 제외한다. The Plugin also includes pr-suggest, which posts an improvement to someone else's pull request as one COMMENT review of GitHub suggestions after checking that they reproduce the edit. 남의 PR에 개선안을 suggestion 묶음 리뷰로 올릴 때도 쓴다. See [installation](docs/plugin-installation.md#korean-tech-writing). |
| `tech-blog-writing@oozoofrog-plugin` | [Technical blog posts in Korean and English](plugins/tech-blog-writing/skills/tech-blog-writing/SKILL.md): Write or edit a technical blog post in Korean, English or both from real engineering work (a release, debugging session, design decision, measurement, agent session logs, commits or a changelog), with one claim, every number traced to evidence, stated limits, and native text in each language. 릴리스·디버깅·설계 결정·측정·세션 기록·커밋으로 한국어·영어 기술 블로그 글을 쓰거나 다듬을 때 사용한다. 개발 문서와 README는 korean-tech-writing, 제품 UI 문구는 korean-product-writing을 쓰고, 문학 창작·광고 문구·법률 문서는 제외한다. See [Tech Blog Writing](#tech-blog-writing). |
| `agent-context-audit@oozoofrog-plugin` | [Audit what agents load](plugins/agent-context-audit/skills/agent-context-audit/SKILL.md): replace enforceable prose with lints and tests, and measure and cut the token cost of skills, MCP schemas and CLI output; see [Agent Context Audit](#agent-context-audit). |
| `dev-sns-launch@oozoofrog-plugin` | [Plan, draft, lint, and verify developer SNS launches and community participation across X, Reddit, Product Hunt, and replies; facts and checks only for Show HN and GeekNews](plugins/dev-sns-launch/skills/dev-sns-launch/SKILL.md); see [Dev SNS Launch](#dev-sns-launch). |
| `unslop@oozoofrog-plugin` | [Audit, lint, and rewrite multilingual AI/agent slop across 23 locales using 3 ordered tiers](plugins/unslop/skills/unslop/SKILL.md); see [Unslop](#unslop). |
| `ux-flow-audit@oozoofrog-plugin` | [Walk existing user flows, extract user-felt UX friction themes, pause for explicit user agreement, then implement and re-verify agreed changes](plugins/ux-flow-audit/skills/ux-flow-audit/SKILL.md); see [UX Flow Audit](#ux-flow-audit). |

## Examples

After installing the relevant Plugin, ask for a task within its scope. For example:

```text
Use $swift-intelligence to find the implementations and references of this Swift protocol.
Use $local-ai-studio with my existing local Whisper model to transcribe this recording and report timestamp estimates and their review status.
Use $interface-first-design to review this product screen's actions, states, and recovery paths.
Use $apple-app-design-audit to audit this Mac app's design against the HIG and Liquid Glass, with captures.
$fstack 이 변경이 다른 기능에 영향을 주는지 확인해줘.
```

These are requests, not examples of verified results.

## Handoff

지금 작업 상태를 프로젝트 안의 `_context/handoff/<브랜치>.md`에 인계 문서로 남겨, /clear나 새 세션에서 압축 없이 이어가게 한다. "/handoff", "인계 문서 써줘", "세션 넘기기", "/clear 전에 정리", "여기까지 저장"처럼 사용자가 인계를 요청할 때 사용한다. 작업이 끝나 인계가 필요 없어지면 status를 done으로 바꾼다. 코드 커밋이나 PR 설명 작성에는 쓰지 않는다.

The Plugin writes `_context/handoff/<branch>.md` inside the project (ignored by Git by default) and, in Claude Code, registers three hooks: SessionStart injects the handoff after `/clear` and a pointer with the path and goal on a fresh start, and adds nothing on resume, fork or in T3 Code delegated threads; PreCompact and PostCompact keep compaction summaries in `_context/sessions/`. No hook interrupts a session to ask for a handoff; you decide when to write one. Stale context is not injected: a handoff older than 14 days, more than 30 commits behind, on diverged history, or written before a compaction is reduced to a pointer. Finished, detached, and deleted-branch handoffs move to `_context/sessions/`, and old summaries and archives expire. Python 3 and Git are required; there is no MCP server. In Codex only the skill is available. See [installation](docs/plugin-installation.md#handoff).

## Model Fit Review

Review your own past Claude Code sessions to learn which Claude model (Haiku, Sonnet, Opus or Fable) and effort fit which task: case cards from real episodes, predict-then-reveal practice rounds, and optional blind replays judged by another vendor. A learning loop, not a cost audit. "모델 적합성 검토", "어떤 모델이 맞았는지 세션 검토", "모델 선택 감각 연습", "지난 세션으로 모델 고르기 연습"에 사용한다. 지금 할 작업 하나의 모델을 고르는 요청에는 쓰지 않는다.

The skill reads Claude Code session logs (`~/.claude/projects/*/*.jsonl`) and, when present, a read-only snapshot of a T3 Code state DB, which adds which messages a person typed, run completion times and the runs other agents started. The logs record model, token use and, on most entries, effort. Bundled standard-library Python scripts take a UTC date range, count only human messages, keep injected prompts (delegation results, relayed messages, notices) as agent-initiated runs, merge each run's messages into one distinct run, take the reaction to a result only when no later run completed first, separate it from messages sent while the run was going, exclude session commands, and group runs into episodes. Classifier labels are used as data only after the main agent's hand labels agree at 85 % or more. Counterfactual replays (gate G1) and any change to CLAUDE.md, memory, settings or hooks (gate G2) wait for approval. Classifier subagents receive message text only after you consent (gate C0), with model names masked. You choose where the review files and the DB snapshot go; nothing is written to a fixed disk, and the scripts refuse a directory inside a git work tree unless git ignores it. Choosing subagent models is Claude Code–only; in Codex the scripts, cards, practice rounds and guide work without calibrated Haiku labels. See [installation](docs/plugin-installation.md#model-fit-review).

## Agent Context Audit

Audit what agents load. Prose audit: move enforceable rules in AGENTS.md, CLAUDE.md, GEMINI.md, skills and agent rules into lints, types or tests, then test the remaining text with a blinded A/B/C ablation. Token audit: measure and cut the context cost of skills, MCP schemas, CLI JSON and screenshots while keeping every rule. "에이전트 문서 감사", "AGENTS.md 정리", "규칙을 린트/테스트로 치환", "컨텍스트 애블레이션", "토큰 진단", "스킬 다이어트", "MCP 토큰 절감", "플러그인 닥터"에 사용한다. 제품 코드 리팩토링에는 쓰지 않는다.

The skills-only Plugin works across Claude and Gemini repositories. It bundles three deterministic standard-library Python helpers: `scripts/token_scan.py` (skill and reference load, token-waste smells in source, live stdio MCP `tools/list` schemas, before/after snapshots), `scripts/inventory.py` (measuring `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `CONTEXT.md`, Cursor/agent rules, skills, and architecture/spec Markdown docs) and `scripts/ablation_kit.py` (squashed base repos, transcript leak auditing, code-prioritized blinded diff packets, and pre-registered prune-rule scorecards)—plus [ablation-protocol.md](plugins/agent-context-audit/skills/agent-context-audit/references/ablation-protocol.md) and routing evals (`evals/`). See [installation](docs/plugin-installation.md#agent-context-audit).

## Dev SNS Launch

Plan, draft, lint, and verify developer SNS launches and community participation across X, Reddit, Product Hunt, and replies with deterministic preflight/copy/telemetry guardrails. For Hacker News (Show HN) and GeekNews (Show GN), supply facts and checks only; the owner writes the text. 개발 도구·앱·오픈소스 SNS 홍보(X, Reddit, Product Hunt, 댓글 응대)와 쿨다운·9:1 비율·AI 슬롭·사실 검증에 사용한다. Show HN·GeekNews는 사실 자료와 검사만 제공한다. 장문 기술 블로그는 tech-blog-writing, 앱스토어 심사는 app-store-release를 쓴다.

The skills-only Plugin separates personal handles, asset lists, subreddit snapshots, and the JSONL campaign ledger into a local profile (`~/.config/dev-sns-launch/profile.json`, see [profile.example.json](plugins/dev-sns-launch/skills/dev-sns-launch/examples/profile.example.json)). Its standard-library Python linter (`scripts/sns_guard.py`) deterministically enforces preflight gates (GeekNews Show GN 7-day cooldown, X 4-hour spacing, HN low-karma risk, Reddit 9:1 visible ratio and subreddit warmup/day-of-week rules, signed-in handle match), a human-text gate that rejects Hacker News and GeekNews drafts and replies not marked `"authored_by": "human"` (it reads the mark and cannot detect who wrote the text), copy and tone rules (X weighted 280-char and thread numbering, Show HN formatdoc, Korean/English AI-slop, non-promo self-promotion and vote-solicitation red-lines, fact-binding version/price checks, explicit draft-ID approval), and post-publish checks (CAPTCHA hard stop, `[dead]`/`[removed]` visibility, X 48h spam-reply expansion). See [installation](docs/plugin-installation.md#dev-sns-launch).

## Unslop

Lint and rewrite AI/agent slop in 23 locales (EN, KO, JA, ZH, European, Middle Eastern, South and Southeast Asian) while preserving facts: chatbot residue, sycophancy, self-explanatory meta-info, locale punctuation and vocabulary, and syntactic clusters. 문서·PR·답장의 AI 슬롭, 작성 안내·읽는 시간·진행 중계 라벨, 로캘 문장부호 검사와 교정에 사용한다. 한국어 개발 문서 작성은 korean-tech-writing, UI 문구는 korean-product-writing, 기술 블로그는 tech-blog-writing, SNS 홍보는 dev-sns-launch, 에이전트 규칙 감사는 agent-context-audit을 쓴다.

The skills-only Plugin works across Claude Code, Codex, Cursor, and skills-directory hosts with progressive locale profiles (`references/`) and a standard-library Python 3 linter (`scripts/unslop_lint.py`). Tier 1 strips chatbot residue, sycophancy openers, self-explanatory meta-information (process/edit wrappers, unsolicited reading-time/audience/SEO banners, framing/pacing labels, and editorial placeholders), emoji/bold-colon bullets, leaked agent trailers, English PR headings in non-English PRs, diff-ratio bloat, and unwanted prompt language overrides; Tier 2 enforces locale-by-medium orthotypography (`zh-TW` mainland tech terms, `fa` ZWNJ omissions, `fr` double-punctuation spacing, `de`/`de-CH` spaced en-dashes and `ß`, `ar` Latin punctuation, and `pt-BR`/`pt-PT` variety consistency); Tier 3 gates syntactic and LexA lexical clusters on co-occurrence so single formal words do not trigger non-native false positives. See [installation](docs/plugin-installation.md#unslop).

## UX Flow Audit

Walk a product's existing user flows, group the friction users feel into evidence-backed problem themes, stop for the user to approve, re-scope, defer or reject each theme, then change only approved ones and re-verify the same flows. "기존 동선 UX 점검", "사용자 관점 문제 추출", "UX 문제 동의 후 개선", "유저 플로우 마찰 분석"에 쓴다. HIG·Liquid Glass 점검은 apple-app-design-audit, 단일 화면 설계는 interface-first-design, 한국어 문구는 korean-product-writing, 디자인 시스템은 design-workbench, 코드 검토·리팩토링은 fstack·refactor를 쓴다.

The skills-only Plugin enforces a strict two-phase, five-gate loop across Web, native desktop/mobile, and CLI surfaces: lock existing flow scope, walk live flows via available drivers (`verify-<app>`, browser/simulator/desktop automation, or PTY) before reading source causes, cluster user-felt friction into 3–6 ranked themes with `observed-live` / `code-inferred` / `unreached` evidence tiers, stop at a hard user agreement gate (`approve` / `re-scope` / `defer` / `reject`) with zero edits before consent, and implement only approved themes with same-flow `Before -> After` re-verification. See [examples](plugins/ux-flow-audit/skills/ux-flow-audit/references/examples.md) and [installation](docs/plugin-installation.md#ux-flow-audit).

## Local AI Studio

The skills-only Plugin uses Local AI Studio or selected on-device tools on Apple Silicon. For a requested task, it prepares only missing prerequisites and model groups needed for that task. A general media request alone does not start a large installation. The Plugin does not bundle models or runtimes. Qwen Image setup requires explicit acceptance of the applicable license; check the selected model's terms and any commercial licensing before use. See [setup and license conditions](plugins/local-ai-studio/skills/local-ai-studio/references/setup.md) and [CLI workflows](plugins/local-ai-studio/skills/local-ai-studio/references/cli-workflows.md).

Local Whisper uses a separate `whisper-cli` workflow and can reuse verified weights. It does not imply native app integration. Timestamps, including experimental DTW points, are estimates and do not verify sung boundaries or authorize subtitle replacement. See the [Whisper workflow and limits](plugins/local-ai-studio/skills/local-ai-studio/references/whisper.md).

## fstack

[Command names and upgrade table](plugins/fstack/commands.ko.md)

Use fstack for development requests in plain Korean or English: explain code, refine an idea, compare designs, assess measurements, review changes, implement or verify a fix. 개발 저장소에서 코드 설명, 요청문 다듬기, 사용법 안내, 변경 검토와 구현 검증에 사용한다. “둘 중 뭐가 나아요?”, “이걸로 빨라졌다고 할 수 있어요?”처럼 짧은 구현 비교나 측정 질문도 포함한다.

Install `fstack@oozoofrog-plugin` alone. Describe the outcome, for example “이 변경이 다른 기능에 영향을 주는지 확인해줘.” The [entry point](plugins/fstack/skills/fstack/SKILL.md) selects the bundled procedures. You can still request a particular method. See the [package guide](plugins/fstack/README.md) for host-specific invocation and the [fresh-session evaluation](docs/validation/fstack-korean-entry.md) for known routing limits.

## Apple App Design Audit

Use when auditing or improving a native SwiftUI or AppKit app's design for macOS, iOS, or iPadOS against Apple's Human Interface Guidelines and Liquid Glass: toolbars, sidebars, search, empty and error states, Settings, Dark Mode, contrast, text size, destructive actions. 맥앱·iOS 앱의 HIG·Liquid Glass 기준 네이티브 디자인 점검·개선 요청에 사용한다. Not for web UI, cross-platform frameworks, App Store screenshots, copy-only edits, or multi-flow UX friction discovery (use ux-flow-audit). The skills-only Plugin contains instructions only and bundles no Apple documents; it reads them from the installed Xcode. Xcode and a way to run and capture the app are required. See the [skill](plugins/apple-app-design-audit/skills/apple-app-design-audit/SKILL.md) and [validation scope](docs/validation/apple-app-design-audit.md).

## Interface First Design

Use when designing, implementing, or reviewing product UI, especially when explanatory prose substitutes for clear structure, visible controls, or state feedback. Applies to product screens and interactions, not agent communication, technical documentation, or multi-step existing-flow UX discovery gated on user theme agreement (use ux-flow-audit). See the [skill](plugins/interface-first-design/skills/interface-first-design/SKILL.md) and [validation scope](docs/validation/interface-first-design.md).

## Refactor

Use when a user requests behavior-preserving code refactoring, SRP cleanup, clearer responsibilities or dependencies, reducing code smells under repository lint rules, or integrating SwiftLint into project builds. Not for unrelated features, behavior fixes, or formatting alone. Swift work, including analysis-only requests, requires SwiftLint diagnostics using the repository's configuration; valid diagnostics can be reused when inputs, configuration, and tool version match. If diagnostics are unavailable, report the blocker and leave the Swift work incomplete. See [Swift guidance](plugins/refactor/skills/refactor/references/swift.md), [build integration](plugins/refactor/skills/refactor/references/swiftlint-build.md), and [validation](docs/validation/refactor.md).

## Decisions

Ask a decision API for classifications, yes/no probabilities, or rubric scores over text, JSON, or images with the openai-decisions command (OpenAI Decisions) or the jev-client command (TypeSafe Jev, System One), and save their API keys in the macOS Keychain. Use for explicit OpenAI Decisions, Jev or TypeSafe requests, or bounded semantic judgments that benefit from measured probabilities; not for general chat or free-form extraction.

The skills-only Plugin covers two commands that share one request, exit-code and `--summary` contract. `openai-decisions` (Python 3, bundled) wraps the official OpenAI CLI. `jev-client` (Swift) calls TypeSafe Jev and stores the keys for both. [tools/jev-client/Scripts/install.sh](tools/jev-client/Scripts/install.sh) installs both into `~/.local/bin`. Plugin installation does not register tools, provision credentials, or enable API billing. See [OpenAI requests](plugins/decisions/skills/decisions/references/openai.md), [Jev requests and keys](plugins/decisions/skills/decisions/references/jev.md) and [installation](docs/plugin-installation.md#decisions).

## Project Wiki

Keep a local Obsidian wiki per project in `_context/wiki`: record each finished request as an episode with owner-side and agent-side retrospectives, turn repeated corrections into lessons, seed it from past transcripts, handoff notes, memory and git, run retros, and lint it. Use for "프로젝트 위키", "위키 만들어줘", "위키에 남겨줘", "이거 교훈으로 남겨줘", "교훈 정리", "위키 회고", "위키 검사", "지시를 어떻게 했어야 했나", or lessons learned from agent work. Not for session handoff (use handoff), API docs, or unrelated vaults.

The skill creates the vault in `_context/wiki` (git-ignored with the rest of `_context/`) with templates, Obsidian Bases dashboards and a usage page, and never overwrites a bundled file you edited. After each request the agent writes an episode note with an owner-side and an agent-side retrospective, or asks in one line whether to; no hook writes to the wiki. The agent records lesson applications and counters; you decide status changes (candidate, adopted, encoded, retired) in a retro or in fstack capture-lessons. `wiki_sources.py` finds earlier Claude Code transcripts (including git and T3 worktrees and former project paths), Codex sessions, handoff notes, agent memory and git history, prints only your own prompts, and keeps a watermark per source so a later seed reads only new material. `wiki_lint.py` checks the frontmatter schema, broken and alias-only links, embedded Bases views, Bases YAML, lesson counters, evidence paths and personal data. `wiki_guides.py` rebuilds the lists in the two guide notes from the adopted and encoded lessons. A retro proposes status changes, one list per kind, and lists the lessons that a new decision by you contradicts. Python 3 is required; Obsidian is needed only to view the vault. Bundled templates are Korean. See [installation](docs/plugin-installation.md#project-wiki).

## Tech Blog Writing

Write a technical blog post in Korean, English or both from release notes, commits, measurements or agent session logs. The skill builds an evidence ledger first, so each figure has a source and a verification level. It then writes one claim with a turning point and a limits section, and runs one language pass per language. For two languages it writes the second post from the ledger and outline, not sentence by sentence from the first. `check_parity.py` (Python 3, standard library) compares the digits in prose, the numbers in each table row, fenced code blocks, inline code, link targets and the `##` heading count of the two files; it cannot tell which number belongs to which claim, so you still read both posts. The package includes a worked example from the public Mac Pilot 1.9.0 release: the ledger and a Korean and an English draft that pass the check. The skill does not publish, commit or push, and keeps local paths, account names and private session text out of a post. See [installation](docs/plugin-installation.md#tech-blog-writing) and the [worked example](plugins/tech-blog-writing/skills/tech-blog-writing/references/example.md).

## More documentation

- [Installation and Plugin-specific requirements](docs/plugin-installation.md)
- [Release procedure](docs/plugin-release.md) and [changelog](CHANGELOG.md)
- [Historical validation](docs/gptplease-transport-validation.md) for removed GPT Please functionality; it is not a current Plugin.

Plugin-specific references and validation records describe their own scope and limits. Historical records do not establish current availability or behavior.

## External Mac automation project

Mac desktop and iOS Simulator automation live in the independent [Mac Pilot repository](https://github.com/oozoofrog/mac-pilot), with their own marketplace and releases.
