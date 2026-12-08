# Core 3-tier rules, co-occurrence gates, and false-positive guards

Why three tiers exist: single-word blacklists falsely flag non-native formal prose (historical studies show 61.22% false positives on non-native TOEFL essays vs 5.19% on native essays), while purely stylistic rules leave intact agentic workflow failures such as leaked English PR headings and global system-prompt language overrides.

Unslop supports 23 locales across 24 canonical tags (adding the Swiss German spelling variant `de-CH` alongside `de`).

## Tier 1: Hard structural, interactional, and epistemic gates

Tier 1 patterns rarely belong in finished writing or PR descriptions. Remove or rewrite them unconditionally outside explicit quoted citations or code blocks:

1. **Chatbot and sycophancy residue (`T1_CHATBOT_RESIDUE`, `T1_SYCOPHANCY_OPENER`).** Cut praise openers (`"Great question!"`, `"You're absolutely right!"`, `"좋은 지적입니다!"`, `"素晴らしい質問ですね"`, `"这是一个很好的问题！"`, `"Hervorragende Frage!"`, `"Excellente question !"`) and closing fluff (`"I hope this helps!"`, `"Let me know if you need anything else!"`, `"도움이 되셨기를 바랍니다"`, `"N'hésitez pas si vous avez d'autres questions !"`). Note that `ВП:Конечно` documents identical conversational residue in Russian (`"Я надеюсь, это помогло Вам"`).
2. **Formatting tells (`T1_EMOJI_BULLET`, `T1_BOLD_COLON_BULLET`).** Replace leading decorative emoji on headings or bullet items with plain text. Break repeated `**Label:**` colon lead-ins inside bullet lists into plain prose or `**Lead-in.** Detail.` only when adding new concrete information, never restating the label.
3. **Agent trailers and bot headers (`T1_AGENT_TRAILER`).** Strip unsolicited `Co-Authored-By:` agent trailers, `Generated with Claude Code`, and inserted `Summary by CodeRabbit` / `Summary by Sourcery` boilerplate unless intentionally archiving raw PR metadata.
4. **PR English heading leakage (`T1_PR_ENGLISH_HEADING_LEAK`).** When `--medium pr` runs on a non-English PR, localize `## Summary`, `## Test plan`, `## Changes`, `## What changed`, `## Why`, `## Verification`, `## Background`, and `## Motivation` into the PR's target language. Keep code fences, paths, and quoted user issues (`>`, `<details>`) masked before judging PR language.
5. **PR diff-ratio bloat (`T1_PR_BLOAT`).** A 3-line patch does not need a 7-section report with comparison tables and checklists. With `--diff-chars N`, keep non-quoted PR prose proportional to the change (`<= max(600, diff_chars * 5)` target; `> max(1000, diff_chars * 8)` signals workslop bloat).
6. **Global-rule language override (`T1_LANGUAGE_OVERRIDE`).** When system or user instructions mandate one output language elsewhere, verify with `--expected-lang` that replies and explanations stay in the conversation's requested language instead of reverting to an agent's default prompt language.
7. **Self-explanatory meta-information (`T1_META_PREAMBLE_WRAPPER`, `T1_SELF_EXPLANATORY_META_BLOCK`, `T1_META_FRAMING_LABEL`, `T1_META_PLACEHOLDER`).** Agents routinely wrap generated articles and docs in commentary about the writing process or reader instructions. Remove unrequested meta-scaffolding unless the target CMS or user explicitly asked for it:
   - Deliverable wrappers and edit notes (`"Here is the revised version:"`, `"요청하신 톤에 맞춰 작성했습니다"`, `"수정 내역"`, `"ご要望に沿って作成しました"`, `"以下是根據您的要求修改後的版本"`, `"Hier ist die überarbeitete Fassung:"`, `"Voici la version révisée :"`).
   - Unsolicited editorial brief banners (`"Estimated reading time:"`, `"Target audience:"`, `"SEO keywords:"`, `"읽는 시간:"`, `"대상 독자:"`, `"작성 방법:"`, `"読了時間:"`, `"預計閱讀時間："`, `"Lesezeit:"`, `"Temps de lecture :"`). Keep required YAML frontmatter and normal technical keys (`Purpose:`, `Scope:`, `Status:`, `Version:`).
   - Self-explanatory framing and pacing labels (`"TL;DR"`, `"Key Takeaways"`, `"핵심 요약"`, `"이 글에서 다루는 내용"`, `"지금부터 차근차근 살펴보겠습니다"`, `"Let's break this down"`, `"この記事でわかること"`, `"核心要点"`). Warn on a single isolated summary label; strip repeated framing or transition narration (`>= 2` = error).
   - Leftover editorial placeholders and self-counted length tags (`"[Insert screenshot here]"`, `"[여기에 이미지 삽입]"`, `"[TODO: ...]"`, `"(approx. 400 words)"`, `"(약 3분 소요)"`).
8. **Epistemic integrity.** Never alter numbers, benchmark conditions, file paths, or uncertainty labels. Never turn an unrun test into a passing claim or replace concrete limits with subjective confidence ("much faster in feel").

## Tier 2: Locale by medium orthotypography and variety consistency

Punctuation norms invert across locales and media. Never enforce English typography outside English:

- **Quotes.** English `docs`, `pr`, and `commit` use straight ASCII quotes (`"` `'`); French standard typography uses guillemets (`« text »`), German uses `„text“` or matching pairs, Japanese uses `「」` naturally, whereas short Korean SNS replies ban decorative `「」`.
- **Dashes.** German, Polish, Dutch, Swedish, and Italian prefer spaced en-dash (` – `) rather than unspaced English em-dash (`—`), Russian prose spaces its em-dash (` — `), and English/Korean prose avoids stacked `—` (`>= 3`).
- **CJK punctuation and lexicon.** Japanese/Chinese prose avoids half-width ASCII `,`, `;`, `!`, `?` touching CJK characters; Traditional Chinese (`zh-TW`) keeps Taiwan technical vocabulary instead of mainland terms (`軟件` -> `軟體`, `服務器` -> `伺服器`).
- **Regional varieties.** Portuguese (`pt-BR` vs `pt-PT`) and German (`de` vs `de-CH` `ß`/`ss`) require **within-document consistency**. Do not mark a regional variety itself as AI slop; only flag mixed or drifted terms relative to the declared locale.
- **Script joiners and RTL punctuation.** Persian (`fa`) requires Zero-Width Non-Joiner (ZWNJ, `\u200C`) in `می‌` verbs and compounds (`بین‌المللی`). Arabic (`ar`) prose avoids Latin `,`, `?`, `;` adjacent to Arabic letters (`،`, `؟`, `؛` instead), separated cleanly from UI BiDi direction bugs.

## Tier 3: Co-occurrence and density-gated rewriting

Individual formal words appear in normal human essays, corporate reports, and academic papers. Trigger Tier 3 rewriting (`T3_SLOP_CLUSTER`) **only** when **2 or more distinct syntactic/lexical signal families** or **3 or more distinct LexA overused terms** co-occur in the same paragraph:

| Family | What it catches | Rewrite action |
| --- | --- | --- |
| `negative_contrast` | Mirrored contrast frames (`"Not just X, but Y"`, `"단순히 X가 아니라 Y"`, `"ne V pas..., mais..."`) | State the single claim directly. |
| `meta_preview_or_closer` | Empty announcement ledes (`"이 글에서는..."`, `"In diesem Beitrag..."`, `"本文将围绕..."`) and generic conclusions (`"결론적으로..."`, `"In conclusion"`) | Start with the concrete mechanism or decision; end with the next action or measured limit. |
| `calque_or_vague_attr` | Vague attributions (`"전문가들은..."`, `"experts believe"`), rule-of-three padding, translated tapestry/beacon/engine metaphors | Name the real source or data point, or delete. Keep one concrete image only when earned. |
| `lexa_cluster` | High density of corpus-measured LLM overused words (`additionally`/`emphasize` in EN, `한편`/`또한`/`그+는` in KO, `一方`/`然し` in JA, `值得注意的是`/`赋能` in ZH, `betonen`/`darüber hinaus` in DE, `captiver`/`En somme` in FR) | Cut filler connectors, drop redundant third-person pronouns in pro-drop languages (`KO`/`JA`/`ES`/`ZH`), use direct verbs. |

### False-positive guards by locale and register

- **TOEFL / ESL formal English and academic prose.** Never treat single `furthermore`, `crucial`, or `in addition` as slop without structural frames or sycophancy.
- **Japanese SEO legacy (`いかがでしたでしょうか`).** Pre-LLM Japanese web-article template, not uniquely an LLM marker; clean only when paired with `〜と言えるでしょう` / meta-preview padding.
- **Japanese and Korean polite forms (`です・ます`, `합니다체`/`해요체`).** Polite speech alone is normal; only fix accidental register mixing inside the same document.
- **French *dissertation* and Polish *rozprawka* connectors (`En somme`, `Podsumowując`).** Expected in structured school essays; flag only in blog/reply/technical prose when clustered with calques or `ne ... pas ..., mais`.
- **Arabic Modern Standard Arabic (`MSA`) and Indonesian *Bahasa Baku*.** Corpus/news registers share LexA verbs (`أَكَّد`, `شَدَّد`, `namun`, `selain`); inspect register mismatch against casual/dialogue requests rather than flagging formal prose indiscriminately.
- **Portuguese varieties (`pt-BR` vs `pt-PT`).** Per `pt.wiki` consensus, never cite valid Brazilian or European vocabulary differences alone as AI authorship proof.
