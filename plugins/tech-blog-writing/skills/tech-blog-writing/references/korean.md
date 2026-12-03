# Korean pass

Run this pass after the facts are fixed. It changes wording only. It must not change a number, a claim's strength, an identifier or a limit. For sentence-level rules on developer documents (requirement strength, verification wording), see the `korean-tech-writing` skill. This file covers what a blog adds.

## Register

- Pick one register for the whole post and keep it: 합니다체 (default), 해요체, or 한다체. Copy the author's earlier posts when they exist. Check the whole post, including list items and the closing list: "~하세요" belongs to 해요체 and "~하십시오" is a command; in 합니다체 write "~해야 합니다" or a plain statement.
- Do not mix registers inside a paragraph. Quoted text may keep its own register.
- Address the reader directly only if the author's posts do. Otherwise write about the work.

## Lede and headings

- Start with the situation and the claim. Delete greetings ("안녕하세요, ~입니다") and openers that announce the post ("이번 글에서는 ~에 대해 알아보겠습니다").
- Write headings as statements: "스키마는 목표에 도달했고 문서는 못 미쳤습니다". Do not write headings as bare noun phrases such as "결과" or "마치며" when a conclusion fits.
- Keep heading register consistent with the body.

## Sentences

- One main point per sentence. Split a sentence that chains three or more clauses with -고, -며, -는데, -으나.
- Name the actor and use a concrete verb. Replace "진행했습니다", "수행했습니다", "이루어졌습니다" with the real action.
- Put the condition before the action it governs.
- Replace noun stacks joined by "의" with a clause. Replace "~적" adjectives with the fact they stand for.
- Vary sentence shape, not register. Five sentences in a row that end in "-했습니다" read as a log. Join some, or turn one into a condition clause.

## Translationese to remove

| Pattern | Rewrite |
|---|---|
| ~에 대해 알아보겠습니다 | Delete, or state the topic: "도구 스키마를 줄인 방법을 정리합니다" |
| ~를 통해 (as "by means of") | Use a verb: "리뷰에서 결함을 찾았습니다" |
| ~에 의해 / 되어진다 | Name the actor: "리뷰어가 찾았습니다" |
| ~하는 것이 중요합니다 | State the consequence: "측정하지 않으면 목표를 넘겼는지 알 수 없습니다" |
| ~라고 할 수 있습니다 | State it, or state the evidence |
| ~할 수 있게 되었습니다 | State the new behavior: "에이전트가 변경분만 받습니다" |
| ~를 진행/수행/실시합니다 | Use the plain verb: "배포합니다", "줄였습니다" |
| ~의 경우에 있어서 | "~에서", "~면" |
| 매우, 굉장히, 상당히 (as emphasis) | A number, or delete |
| 획기적, 압도적, 혁신적 | A number, or delete |

## Terms and foreign words

- Use one name for one thing across the post, including the table and the captions.
- Keep English for terms Korean developers use in English (MCP, schema, delta, diff, token). Do not invent a Korean word to avoid English. Write a Korean term when it is the norm (시뮬레이터, 토큰, 스키마).
- Gloss a term once at first use when the reader may not know it: "BPE 토큰(모델이 글자를 나누는 단위)". Do not gloss it again.
- Put identifiers, flags, file names and commands in code formatting: `tree: "full"`, `Accessibility.swift`.
- Product UI labels stay as the product spells them. If the label is Korean and the other-language post exists, see [bilingual.md](bilingual.md).

## Numbers and units

- Use Arabic digits with commas for thousands: 21,714자. Do not use 만 or 억 for evidence figures. They block the parity check and invite miscounts. Write counts from evidence as digits too ("2건", "4곳"), not "둘" or "네 곳".
- Attach the unit without a space only where Korean usage does (57.6%, 21,714자, 3초). Keep the same form throughout.
- Write ranges with "~": 41~86%. Write signed change with a real minus sign or a word: −30.8%, "30.8% 감소".
- Write "퍼센트" for relative change and "퍼센트포인트" for the gap between two percentages.
- Write dates as 2026-12-03 or 2026년 12월 3일 and keep one form.

## Honesty words

- A reported figure: "GitHub 릴리스에 따르면" or "변경 이력에 따르면". A measured one: "두 커밋에서 글자 수를 세면", then how you counted. Use "직접" only for what the author did. A subjectless past verb ("다시 셌습니다") reads as the author's action; for a count the drafting agent made, state the result ("두 커밋에서 센 값은 ~입니다") or use "~를 세면".
- A target: "목표는 ~였습니다". A result: "결과는 ~였습니다". Do not blend them.
- An unknown: "확인하지 못했습니다" with what was not checked.

## Read-aloud check

Read the post aloud. Fix each sentence where you run out of breath, where a Korean reader would ask "누가?", or where the sentence is an English sentence in Korean clothes.

## Before and after

Before: 이번 글에서는 Mac Pilot의 토큰 사용량 절감을 진행한 과정에 대해 알아보겠습니다. 스킬 문서의 경우에 있어서 목표에 미치지 못했다고 할 수 있습니다.

After: Mac Pilot 1.9.0은 GitHub 릴리스에 따르면 도구 스키마를 BPE 토큰 기준 57.6% 줄였습니다. 스킬 문서는 전체로 34.5% 줄었고, 작업 하나가 읽는 문서는 최대 86.5% 줄었습니다. 문서 작업 에이전트는 더 줄이려면 안전 규칙을 지워야 해서 멈췄다고 보고했습니다.
