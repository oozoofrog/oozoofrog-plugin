# English pass

Run this pass after the facts are fixed. It changes wording only. It must not change a number, a claim's strength, an identifier or a limit. Many readers read English as a second language, so choose plain words and short constructions.

## Sentences

- One main point per sentence. Typical length is under 25 words. This is a guide for finding problems, not a quota.
- Name the actor and use a concrete verb. "The review found a defect" beats "A defect was identified by the review process".
- Put the condition before the action it governs: "If the window changes, numbering restarts at 0."
- Use the active voice unless the actor is unknown or irrelevant.
- Use past tense for what happened and present tense for what is true now or what a tool does.
- Prefer a plain verb to a phrasal verb or an idiom: "stopped" not "called it quits", "removed" not "stripped out".
- Do not stack nouns more than three deep. "Tool schema size reduction goal" becomes "the goal of shrinking the tool schema".

## Words to cut or replace

| Pattern | Rewrite |
|---|---|
| In this post we will explore / delve into | Delete, or state the claim |
| It is worth noting that / Importantly | Delete; state the fact |
| Moreover, Furthermore, Additionally | A period and the next sentence |
| very, really, quite, extremely | A number, or delete |
| simply, just, easily (in steps) | Delete; it hides the cost of the step |
| leverage, utilize | use |
| robust, seamless, powerful, game-changing, blazing | The measured property |
| in order to | to |
| due to the fact that | because |
| a number of / a lot of | the count, or "several", "many" |
| up to N%, with nothing else | Give the range, or name the case that reached N |

## Claims and hedging

- State verified facts without hedges.
- State an unverified claim with what is missing: "We did not run a live end-to-end comparison."
- A reported figure: "According to the GitHub release" or "The changelog says". A measured one: "Counting characters at the two commits gives", then the method. Use "I" or "we" only for what the author did.
- A target: "The goal was". A result: "The result was". Do not blend them.
- Hedge once, where the doubt is. A post with "may", "might" and "could" in every sentence says nothing.

## Terms

- One name per thing across the whole post, including table cells and captions. Choose "tool schema" or "tool definitions" and keep it.
- Define a term once at first use. Spell out an acronym once: "byte-pair encoding (BPE) tokens".
- Put identifiers, flags, file names and commands in code formatting.
- Product UI labels that are not English: keep the label and add an English gloss on first use. See [bilingual.md](bilingual.md).

## Numbers and units

- Use digits for every count that comes from evidence, including one to nine ("2 defects", "4 places"). This keeps the parity check exact. Spell out a number only in a fixed phrase ("one of", "two-step") or for a generic quantity ("one task").
- Use commas in thousands (21,714) and a period for decimals (57.6%). Do not abbreviate to "21.7K" unless the source does; state the original value once.
- Write "percent change" for relative change and "percentage points" for the difference between percentages.
- Use ISO dates (2026-12-03).
- Use a real minus sign or the words "fell by": −30.8%.

## Titles, headings, ending

- Use sentence case. Make the title a claim or the reader's question, with the search noun in it.
- Write headings as statements.
- End on what the reader can reuse. Do not restate the lede.

## Read-aloud check

Read each paragraph aloud. Fix the sentence where the subject is far from the verb, the sentence that needs a second read, and any sentence that is a Korean sentence in English words (long topic-first sentences, "In case of", "regarding", abstract nouns in place of verbs).

## Before and after

Before: In this post, we will explore how the token consumption of the skill documentation was optimized, which was found to be a challenge.

After: According to the GitHub release, the MCP tool schema shrank by 57.6% in BPE tokens. The skill docs shrank by 34.5% in total and by up to 86.5% for the docs one task reads. The agent that did the docs work reported stopping because going further meant deleting safety rules.
