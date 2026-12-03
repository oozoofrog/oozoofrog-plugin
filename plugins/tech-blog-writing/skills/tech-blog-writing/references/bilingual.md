# Korean and English together

Two posts that report the same work. Their facts match exactly. Their sentences do not need to.

## Method

1. Fix the ledger and the outline once (SKILL.md, step 4). Both posts use them.
2. Write the canonical version in full. Finish its language pass.
3. Write the second version from the ledger and the outline. Read the first version for content and order, not for sentences. A sentence-by-sentence translation carries its source's grammar: Korean gets 번역투, English gets long topic-first sentences and abstract nouns.
4. Run the second language's pass ([korean.md](korean.md) or [english.md](english.md)).
5. Run the parity check. Resolve each difference or record why it is intended.
6. Read both lede paragraphs side by side. They must make the same claim with the same strongest number.

If the user supplies only one language, do not write the other unless asked.

If a finished post exists and its sources are not given, rebuild the ledger from the post. Mark each figure "author-reported", ask the author to confirm the figures that matter, and rebuild the outline from the headings. Then write the second version as above.

One writer usually produces both versions in one context, and the section order must match. The independence is therefore in sentences, paragraph order inside a section, glosses and examples. Do not claim more than that.

## What must match

- Every number, unit, version, date and count. Use digits in both languages. Use one decimal and thousands format: 21,714 and 57.6%.
- Every identifier, flag, command, file name and code block, character for character.
- Every link target. Link anchors may differ because headings differ.
- Claim strength: a reported figure stays "reported", a miss stays a miss, an unknown stays unknown.
- Section order and the number of second-level headings, so readers can move between versions.
- The conclusion of each table and its values.

## What may differ

- Sentence boundaries, clause order and idioms.
- The title, the lede's first sentence and heading wording, if each stands alone in its language.
- Which term is glossed, and where.
- An example that suits one readership better, if the ledger supports both.
- Register and voice, each as the language's readers expect.

## Terms

Keep a short term table for the post, in the scratch ledger. Make it before you draft the second version. For each term choose one of: translate, keep English, or keep English with a gloss at first use.

| English | Korean | Note |
|---|---|---|
| tool schema | 도구 스키마 | MCP `tools/list` payload |
| delta | 델타(변경분) | gloss once in Korean |
| token | 토큰 | |
| review finding | 리뷰 지적 | |

Use each choice everywhere in that language, including captions and table cells.

## Product UI labels

When the product's labels are in one language, keep each label exactly as the product shows it in both posts. In the other language add a gloss on first use: in English, **시뮬레이터 실행** (Launch Simulator); in Korean, a label that is English stays English. Gloss a label once, then use the original label alone. Do not translate a label silently: the reader must be able to find it on screen.

## Front matter and links

- Use the same slug base for both versions (`mac-pilot-token-diet.ko`, `mac-pilot-token-diet.en`), the same publication date, and a field that links the counterparts (`translationKey`, `alternate`, or the platform's equivalent).
- Set `lang` on each. Write tags and description in the language of the post.
- If the platform has canonical URLs, mark the canonical version and link the other as an alternate.
- Follow the platform's own front matter when the author's blog has one. Do not add fields it does not use.

## Parity check

```sh
python3 -I -B <skill-dir>/scripts/check_parity.py <canonical.md> <second.md>
```

The script ignores front matter (YAML or TOML, with or without a BOM, found only on the first line), HTML comments in prose and the contents of code. A fenced block inside an HTML comment still counts as code. It compares:

- **numbers written in digits in prose**, as a set (commas removed, leading zeros dropped, list markers ignored)
- **numbers in each cell of each table row that has any**, row by row, inline code included; only rows that start with `|` count
- **fenced code blocks**, character for character, after removing list and blockquote indentation
- **inline code spans**, as a set
- **link targets**, as a set, without `#anchors`: inline links (one level of parentheses in the address), the reference links the text uses (resolved through their definitions; unused definitions and label names are ignored), autolinks and bare URLs
- **the count of `##` headings**, with up to 3 spaces of indentation

Exit code 0 means no difference. Exit code 1 prints each difference. Exit code 2 means a file could not be read.

A pass does not prove that the facts match. The script cannot see:

- which prose number goes with which claim: swapped values in a sentence pass, because prose numbers are a set
- number words ("two"), units (12 ms against 12 s), signs (−30.8% against +30.8%) and unit conversions
- claim strength: "reported" written as "measured", or a dropped limit that has no digit
- section order and wording
- a line that starts with `N. `, which Markdown reads as a list marker (a Korean date such as `2026. 12. 3.` at line start loses its first number)
- a post that starts with a `---` horizontal rule: the text up to the next `---` is read as front matter
- a table without leading pipes, a code span wrapped across two lines, a fence on the first line of a list item, and `<!-- -->` written inside an inline code span

Table cells are stricter than prose. A value that moves to another cell fails. If a language reorders the numbers inside one cell, the row fails too; fix the wording of that cell or record the reason.

A difference is a prompt to look, not proof of an error. Common intended differences: a gloss that adds a term in code formatting, a number that only one language needs for a local example. Record the reason. Then read the claims in both languages side by side.

## Failure patterns

- The Korean post is a faithful translation and reads as one. Rewrite from the outline.
- The English post keeps Korean topic-first order: "Regarding the schema, as for the result, …". Put the actor and the result first.
- One version has a limit that the other dropped. Restore it in both.
- One version updated a number after review and the other did not. Change the ledger first, then both posts, then rerun the check.
