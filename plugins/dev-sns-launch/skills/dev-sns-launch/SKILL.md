---
name: dev-sns-launch
description: Plan, draft, lint, and verify developer SNS launches and community participation across X, Reddit, Product Hunt, and replies with deterministic preflight/copy/telemetry guardrails. For Hacker News (Show HN) and GeekNews (Show GN), supply facts and checks only; the owner writes the text. 개발 도구·앱·오픈소스 SNS 홍보(X, Reddit, Product Hunt, 댓글 응대)와 쿨다운·9:1 비율·AI 슬롭·사실 검증에 사용한다. Show HN·GeekNews는 사실 자료와 검사만 제공한다. 장문 기술 블로그는 tech-blog-writing, 앱스토어 심사는 app-store-release를 쓴다.
---

# Developer SNS Launch & Community Participation

Turn real engineering work into platform-native developer posts and helpful community replies without spam, cooldown blocks, or unverified claims. Keep all personal handles, paths, own-asset lists, and the JSONL campaign ledger in a local profile (`~/.config/dev-sns-launch/profile.json` or `--profile`, modeled on [profile.example.json](examples/profile.example.json)), never inside the skill.

## Workflow

1. **Preflight gate:** Run `python3 -B <SKILL_DIR>/scripts/sns_guard.py preflight` against the local profile and JSONL ledger before drafting. Stop on any hard block or CAPTCHA/challenge page.
2. **Fact-binding:** Read `.agents/product-marketing.md` (if present) and verify live version, price, URL, and measured benchmarks from the repository or store. Record them in `facts` with `verified_at` before drafting; never claim unmeasured features.
3. **Platform-native judgment:** Load [channels.md](references/channels.md) for the target channel and [launch-and-video.md](references/launch-and-video.md) only for Product Hunt or demo/changelog clips. Lead with the concrete engineering problem, trade-offs, and honest limits—never verbatim cross-post.
4. **Human-only text:** On Hacker News and GeekNews, never write, edit, translate, or submit a title, post, or comment. Give the owner verified facts, links, and lint results; the owner writes and submits the text. `check` rejects an `hn` or `geeknews` draft, or a `reply` whose `site` is one of them, unless it has `"authored_by": "human"`. Every `reply` draft names its `site` with one of the names that `check` lists. Set that value only for text the owner wrote, and never for text an agent wrote or edited.
5. **Lint & approval gate:** Run `python3 -B <SKILL_DIR>/scripts/sns_guard.py check <draft.json>` before showing the draft. Present an approval card with preflight status, verified facts, and the exact draft. Never publish, edit, or delete without draft-specific owner approval verified via `--require-approval`.
6. **Post-publish visibility & 48h telemetry:** Within 2–5 minutes of publishing, verify live visibility logged out (HN API `dead` field or `old.reddit` HTML) and run `python3 -B <SKILL_DIR>/scripts/sns_guard.py postcheck <payload.json>`, then append the result with `sns_guard.py record --platform <x|threads|linkedin|…> --kind <promo|help|comment|post> --status <visible|removed|dead|pending>` (locked JSONL append). An unreadable profile or ledger fails closed; a `removed` help entry or activity under 10 minutes blocks the next `help` preflight.

## Judgment Principles

- **Story over broadcast:** Every post must earn a developer's dwell time or DM-forward—state what broke, what you built, where a baseline still wins, and how you tested it.
- **Contribute first:** On Reddit, HN, Stack Overflow, and Swift Forums, treat communities as technical conversations, not link-drop channels. When a question lacks local reproduction or SDK evidence, mark it `needs reproduction` instead of guessing.
- **Browser & session hygiene:** When multiple agents share Chrome, act only inside a dedicated window/profile after verifying the signed-in handle; never touch unrelated tabs or attempt to bypass a CAPTCHA.
- **Korean & English craft:** Apply `korean-tech-writing` / `korean-product-writing` standards for Korean drafts and concise first-hand engineering prose for English drafts. For multilingual slop or orthotypography checks, also apply `unslop` when installed. Keep short owner replies natural and conversational.
