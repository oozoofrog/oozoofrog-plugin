---
title: "Mac Pilot 1.9.0 token cut: schema −57.6%, docs −34.5%, and 2 defects, caught in review, that could have misled agents"
lang: en
translationKey: mac-pilot-token-diet
status: draft
---

Mac Pilot 1.9.0 shrank what agents read in 4 places. Its GitHub release reports a 57.6% cut in the byte-pair encoding (BPE) tokens of the MCP tool schema, where a BPE token is the unit a model counts. Counting characters at two commits, the skill docs are 34.5% smaller in total and up to 86.5% smaller for the docs one task reads. This post gives the source and method for each figure, 2 defects that a pre-release review flagged, and what is still unmeasured.

## Each surface needs its own measurement

The release shrank the tool schema, the skill docs, tool output and browser screenshots, 4 surfaces in all.

| Surface | What changed | Before → after | Source |
|---|---|---|---|
| MCP tool schema | Compressed; 8 tools and every argument, enum and safety rule kept | 21,714 → 9,036 characters; −57.6% BPE tokens | GitHub release; method not recorded |
| All skill docs | One large file split by tool, the rest trimmed | 98,560 → 64,559 characters (−34.5%) | Counted at the two commits |
| Docs one task reads | Mac app task: `SKILL.md` plus 1 reference | 45,805 → 7,425 characters (−83.8%) | Counted at the two commits |
| Browser screenshots | Downscaled from 2× Retina to 1× CSS pixels | −75% vision tokens | GitHub release; `extension` and `devtools` engines |
| Tool output | Returns only what changed by default (desktop `act`, browser `page`, simulator `describe`) | No figure recorded | — |

The characters are those of `SKILL.md` and `references/*.md` in both packages, counted at the two commits inside a clone of `oozoofrog/mac-pilot`:

```sh
for c in 50341af 82b1779; do
  files=$(git ls-tree -r --name-only "$c" |
    grep -E '^(mac-computer-use|simulator-pilot)/skills/[^/]+/(SKILL\.md|references/.*\.md)$')
  printf '%s files, ' "$(echo "$files" | wc -l)"
  echo "$files" | while IFS= read -r f; do git show "$c:$f"; done | LC_ALL=en_US.UTF-8 wc -m
done
```

## Docs split by tool shrank more per task than docs that were only trimmed

The Mac docs had one 38,316-character file, `operations.md`, which is now split into per-tool files. `SKILL.md` tells an agent to read only the one reference that matches its task, so the docs a task reads fell by 75.9% to 86.5%. The simulator-pilot docs were trimmed but not split, and the docs a task reads fell by 39.4% to 47.7%.

| Docs a task reads | Before | After | Change |
|---|---|---|---|
| Mac browser | 45,805 chars | 6,172 chars | −86.5% |
| Mac apps | 45,805 chars | 7,425 chars | −83.8% |
| Mac simulator input | 45,805 chars | 11,047 chars | −75.9% |
| simulator-pilot drive | 12,278 chars | 6,417 chars | −47.7% |
| simulator-pilot test data | 11,351 chars | 6,884 chars | −39.4% |

The file count rose from 14 to 20, and the total fell by 34.5%. The total includes the new split files, so it does not show what one task reads.

The brief for the docs work set 2 targets: a cut of more than 65% per task, and a total of 38K characters or less. The per-task target is in tokens and the figures here are characters, so whether a task met it is not measured. In characters, the 3 Mac tasks fell by more than 65% and the 2 simulator-pilot tasks did not. The 38K target is in characters, and the total, 64,559 characters, is over it. The agent that did the docs work reported stopping because going further meant deleting safety rules and on-screen labels.

## A review flagged 2 defects that could have misled agents

To keep replies short, element numbers became stable IDs. While the same window stays in front, a number keeps pointing at the same element, so `act` can return only the changes. A reviewing agent read the code, ran only the distribution check script, and reported 2 P0, 4 P1 and 10 P2 findings on the pre-release diff. Here are 2 of them:

- **Overlay numbers (P0).** The boxes that `guides` draws were numbered by row position, but element numbers had become stable IDs. When an element is added to or removed from the window, the numbers drift apart. The review pointed out that an agent that sees box 12 in the image and presses element 12 hits a different target. In the released source, `guideBoxes` takes `Array(ids.prefix(windowCount))` as its numbers.
- **"No change." (P1).** Simulator `describe: true` could return "No change." 250 ms after an input. "No change." meant only that the accessibility tree read after the input matched the one before it. The review's point is that an agent can read this as a failed tap and repeat the input, for example by submitting a form twice. The text is now:

```text
No AX change yet (tree:"full" for full tree; wait or describe again before repeating input).
```

## What these figures do not show

- Characters were counted for the docs, not tokens. Characters and BPE tokens are not the same.
- The −57.6% for the schema is the GitHub release's figure. The tokenizer is not recorded.
- No record shows the same task run before and after with tokens compared. The GitHub release reports a cut of 58% to 77% per workflow, but no measurement behind it is in the repository, so the figures here are limited to the sizes of what is sent and read.
- The per-task figures count `SKILL.md` plus 1 reference. They leave out the setup reference that is read first when tools are missing, and no run confirmed that agents read only those files.
- The saving from changes-only output is not measured.
- The split docs (Mac) and the unsplit docs (simulator-pilot) differed in size and content, so the comparison is not a clean test of splitting.
- The defective state was never committed, so the evidence for it is the review report. The fixes were confirmed by reading the released source, not by running it. Of the 16 review findings, 2 were checked and 14 were not.

## What to reuse

1. Measure each surface separately. The schema, the docs a task loads and each tool reply are different surfaces, and one combined number hides which one moved.
2. For docs, measure what one task reads, not the total. The total fell by 34.5%, while the Mac tasks fell by up to 86.5%.
3. If you changed what a number or ID means to shorten output, check every place that uses it. Here that was the screenshot overlay and the "No change." text.
