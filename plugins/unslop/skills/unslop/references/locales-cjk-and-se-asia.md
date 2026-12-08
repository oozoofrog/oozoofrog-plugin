# CJK and Southeast Asian locales (`ko`, `ja`, `zh-CN`, `zh-TW`, `vi`, `th`, `id`)

## `ko` (Korean)

- **Corpus and AIDev signals.** Corpus LexA over-representation peaks on discourse connectors (`한편`, `또한`), injected third-person pronouns in a pro-drop language (`그는`, `그들은`), vague attribution (`전문가들은`), and calque linkers (`~를 통해`, `~에 있어서`). Agentic PR scans show **87.0%** English heading leakage (`## Summary`, `## Test plan`).
- **Orthotypography and register (`Tier 2`).** Keep one speech level per document (`합니다체` in technical docs/reports, `해요체` only in conversational product/community copy; never mix `합니다`, `해요`, `한다` inside adjacent paragraphs). Avoid decorative corner brackets `「」` in short replies, PRs, and docs (`T2_KO_CORNER_BRACKETS`). Avoid `>= 3` em-dashes in prose.
- **Syntactic/calque fixes (`Tier 3`).** Cut double passives (`~되어진다` -> `~된다`), drop ungrounded pronouns (`그들은` -> explicit noun or omitted subject), shorten preview ledes ("이번 글에서는 ~에 대해 살펴보겠습니다" -> lead with what changed or broke), and break `단순히 X가 아니라 Y` into one factual statement.
- **False-positive guard.** Korean government, legal, and corporate reports use `한편`, `또한`, and `~를 통해` normally; trigger `Tier 3` only when connectors, meta-previews, and translated passives cluster together.

## `ja` (Japanese)

- **Corpus and AIDev signals.** LexA news data shows sharp spikes in rare kanji conjunction `然し` (over hiragana `しかし`), `例えば`, `特に`, `一方`, and demonstrative `これ`. Agentic PR scans show **74.8%** English heading leakage, and `CLAUDE`/`Codex` responses sometimes leak `承知いたしました` into authored PR bodies.
- **Orthotypography (`Tier 2`).** Use full-width `！` / `？` when punctuation is needed in Japanese prose, or standard periods `。` in technical prose; never attach half-width ASCII `!` or `?` directly after Kana/Kanji (`T2_JA_HALFWIDTH_PUNCT`). Prefer `しかし` or plain structure over rare `然し` (`T2_JA_RARE_KANJI_CONJ`), and limit em-dashes.
- **Syntactic fixes (`Tier 3`).** Cut meta-previews (`本記事では〜について紹介します`, `本稿では〜`), hedged nominalizations (`〜と言えるでしょう`, `〜と考えられます`), rigid `第一に・第二に・最後に` padding, and mechanical English passive/translator pronouns (`それは〜を意味します`).
- **False-positive guard.** Closing rhetorical tags like `いかがでしたでしょうか` predate LLMs (SEO blog cliché), and uniform `です・ます` politeness is standard in documentation; do not treat polite forms alone as slop.

## `zh-CN` (Simplified Chinese)

- **Corpus signals.** High LexA ratios cluster on `此外`, `不仅…而且…`, `同时`, `值得注意`, `综上所述`, and mainland tech/enterprise buzzwords (`赋能`, `抓手`, `闭环`, `生态`, `痛点`).
- **Orthotypography (`Tier 2`).** Keep full-width CJK punctuation (`，`, `；`, `：`) rather than half-width ASCII `,` or `;` directly between Hanzi (`T2_ZH_HALFWIDTH_PUNCT`). Avoid em-dash runs in technical notes.
- **Syntactic fixes (`Tier 3`).** Trim overly defensive caveats when evidence is clear, cut meta-announcements (`本文将围绕…展开介绍`), drop boilerplate quality promises (`在保留原意的同时优化结构`), and replace abstract buzzwords (`赋能`/`抓手`/`闭环`) with concrete verbs and mechanisms.
- **False-positive guard.** `综上所述` and `赋能` appear heavily in human Chinese academic and corporate tech prose; edit only on cluster co-occurrence.

## `zh-TW` (Traditional Chinese)

- **Corpus and probe signals.** Unslop must guard two distinct failure modes: mainland Simplified-style technical calques (**支語** / lexical leakage into Traditional output) and ASCII half-width `,` leaking inside Traditional prose. Agentic `zh-TW` PRs also exhibit high emoji heading/bullet frequency (**32.2%**).
- **Mandatory Tier 2 mainland-to-Taiwan mapping (`T2_ZHTW_MAINLAND_TERM`).** Replace unintended mainland terms while respecting intentional quotes or cross-strait comparisons:

| Flagged term | Severity | Preferred `zh-TW` term |
| --- | --- | --- |
| `視頻` | error | `影片` |
| `軟件` | error | `軟體` |
| `網絡` | error | `網路` |
| `數據庫` | error | `資料庫` |
| `服務器` | error | `伺服器` |
| `內存` | error | `記憶體` |
| `默認` | error | `預設` |
| `反饋` | error | `回饋` |
| `打印` | error | `列印` |
| `質量` | warning | `品質` |
| `信息` | warning | `資訊` |
| `代碼` | warning | `程式碼` |
| `列表` | warning | `清單` |
| `接口` | warning | `介面` |

- **Orthotypography and Tier 3.** Replace ASCII commas `,` or `;` between Hanzi with full-width `，` / `；`. Cut `值得注意的是`, `不僅…而且…`, defensive repetition, and empty quality guarantees (`確保內容符合規範`).

## `vi`, `th`, `id` (Southeast Asian)

- **`vi` (Vietnamese).** Cut sycophancy (`"Câu hỏi tuyệt vời!"`), chatbot closers (`"Hy vọng điều này hữu ích!"`), calqued administrative Sino-Vietnamese chains (`đóng vai trò quan trọng`, `bức tranh toàn cảnh`, `không chỉ… mà còn…`, `tóm lại`). Reduce em-dash counts below 3. Note: Vietnamese lacked LexA corpus coverage; keep edits conservative on neutral formal prose.
- **`th` (Thai).** Cut robotic polite closers (`"คำถามที่ดีมากครับ/ค่ะ"`, `"กล่าวโดยสรุป"`) and schematic template frames (`"แม้จะมี... แต่ยังต้องเผชิญกับความท้าทาย..."` -> `T2_TH_SCHEMATIC_OUTLOOK`) or vague expert appeals (`ผู้เชี่ยวชาญโต้แย้ง`). Restore natural omission/register appropriate for developer/community replies instead of uniform broadcast-news style.
- **`id` (Indonesian).** Cut `"Pertanyaan yang bagus!"` / `"Semoga membantu!"`, `Bukan sekadar…, melainkan…`, `Dalam lanskap yang terus berkembang`, `menyelami`, and clustered `namun` / `selain` / `meskipun` transitions. In `reply` medium (`T2_ID_BAKU_REPLY`), relax rigid official *Bahasa Baku* openings (`Dengan demikian`, `Pada dasarnya`, `Kesimpulannya`) when a concise developer reply fits better. Keep formal Indonesian intact in policy/government prose unless clustered.
