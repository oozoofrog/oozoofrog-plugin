---
name: unslop
description: Lint and rewrite AI/agent slop in 23 locales (EN, KO, JA, ZH, European, Middle Eastern, South and Southeast Asian) while preserving facts: chatbot residue, sycophancy, self-explanatory meta-info, locale punctuation and vocabulary, and syntactic clusters. 문서·PR·답장의 AI 슬롭, 작성 안내·읽는 시간·진행 중계 라벨, 로캘 문장부호 검사와 교정에 사용한다. 한국어 개발 문서 작성은 korean-tech-writing, UI 문구는 korean-product-writing, 기술 블로그는 tech-blog-writing, SNS 홍보는 dev-sns-launch, 에이전트 규칙 감사는 agent-context-audit을 쓴다.
---

# Unslop

Audit, deterministically lint, and rewrite AI or agent slop across 23 locales (24 supported locale tags including `de-CH`) in three ordered tiers while keeping every fact, number, caveat, and intent intact.

## Workflow

1. Identify the target locale and medium (`general`, `docs`, `pr`, `blog`, `reply`, `commit`). Confirm `--expected-lang` when auditing replies or PRs against system-prompt language overrides.
2. Run the standard-library linter before editing prose:
   ```sh
   python3 -I -S -B <SKILL_DIR>/scripts/unslop_lint.py <file> --lang auto --medium <medium>
   ```
   Pass `--expected-lang <locale>` when checking for unwanted language overrides (such as a Korean reply to a Japanese prompt) and `--diff-chars <N>` when checking `pr` medium bloat. Omit `<file>` or pass `-` to read stdin.
3. Read [tiers-and-workflow.md](references/tiers-and-workflow.md) plus only the single regional reference matching the target locale in the routing table below.
4. Rewrite in strict tier order while keeping meaning, facts, verification levels, code spans, URLs, and caveats intact:
   - Tier 1 removes chatbot closers, sycophancy openers, self-explanatory meta-info (process/edit wrappers, unsolicited reading-time/audience/SEO banners, framing/pacing labels, and placeholders), emoji bullets, repeated bold-colon lead-ins, leaked agent trailers, leaked English PR headings, excess PR padding, and unwanted language switches.
   - Tier 2 fixes locale and medium orthotypography (such as `zh-TW` mainland tech terms, `fa` ZWNJ omissions, `fr` double-punctuation spacing, `de` spaced ` – `, `ar` Latin punctuation, and `pt-BR`/`pt-PT` consistency).
   - Tier 3 rewrites rhetorical and lexical clusters only when two or more syntactic families or three or more LexA markers co-occur in the same paragraph.
5. Re-run `unslop_lint.py` after editing to verify zero remaining errors, then report remaining warnings, preserved caveats, and judgment calls.

## Progressive references

Load only what the target locale needs:

| Scope | Reference |
| --- | --- |
| Core 3-tier rules, co-occurrence gates, false-positive guards | [tiers-and-workflow.md](references/tiers-and-workflow.md) |
| `ko`, `ja`, `zh-CN`, `zh-TW`, `vi`, `th`, `id` | [locales-cjk-and-se-asia.md](references/locales-cjk-and-se-asia.md) |
| `en`, `de`, `de-CH`, `fr`, `es`, `pt-BR`, `pt-PT`, `it`, `ru`, `pl`, `nl`, `sv` | [locales-europe.md](references/locales-europe.md) |
| `ar`, `fa`, `he`, `tr`, `hi` | [locales-mena-and-south-asia.md](references/locales-mena-and-south-asia.md) |

## Safety and scope boundaries

- Never flag or rewrite a paragraph solely for a single vocabulary word; wait for co-occurrence or structural/orthotypographic evidence so non-native formal writing and human academic or legal prose stay intact.
- Never alter numbers, benchmark conditions, citations, caveats, or verification states, and never mark unrun checks as passed.
- Keep required publication frontmatter or metadata explicitly requested by the user; strip only unrequested agent-generated self-explanatory scaffolding.
- Never apply English-only style rules (banning `-ing` clauses, requiring sentence case headings, forcing straight quotes, or requiring articles) to non-English text.
- Respect standalone sibling plugins: use `korean-tech-writing` to draft Korean specs/ADRs/READMEs, `korean-product-writing` for Korean product UI copy, `tech-blog-writing` for full release/engineering blog posts, `dev-sns-launch` for social launch campaigns/preflight, and `agent-context-audit` for repo instruction audits and A/B/C ablation.
