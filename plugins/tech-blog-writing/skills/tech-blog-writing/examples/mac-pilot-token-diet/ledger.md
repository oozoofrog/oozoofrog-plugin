# Evidence ledger: Mac Pilot 1.9.0 token reduction

Source repository: `oozoofrog/mac-pilot` (public). Commits: `50341af` (1.8.0, before) and `82b1779` (1.9.0, after). Published text: the 1.9.0 GitHub release, `CHANGELOG.md`, the commit message. Session material: the briefs and final reports of the delegated agents that produced 1.9.0. These sessions were dispatched workers. Their first messages are briefs written by an orchestrating agent, so a target in a brief is an agent-derived sub-target, not necessarily the author's own goal. Level names are defined in [../../references/evidence.md](../../references/evidence.md). "Run by" says who produced a measured value.

| id | claim | value | source | level | status |
|---|---|---|---|---|---|
| F1 | Release | Mac Pilot 1.9.0 (mac-computer-use 1.40.0, simulator-pilot 1.11.0), 2026-12-03; commit title says "more than 50% token reduction" | commit message, CHANGELOG | reported | usable |
| F2 | Headline goal | More than 50% fewer tokens for identical operations | commit title; brief | reported | goal only, never a result |
| F3 | Tool schema size | 21,714 → 9,036 characters, −57.6% BPE tokens; 8 tools and every argument, enum and safety rule kept | GitHub release 1.9.0; the commit message gives −57.6%; `CHANGELOG.md` says "about 9K" and "−57% or more" | reported, method not recorded | usable as "per the GitHub release" |
| F3b | Other schema baseline | 22,498 characters in the planning brief | brief | session | dropped; the published value is used |
| F4 | Skill docs, total | 98,560 → 64,559 characters (−34.5%); 14 → 20 files (the snippet prints both). Corpus: `SKILL.md` and `references/*.md` of both packages, the same corpus the docs brief names | `git ls-tree` + `git show <commit>:<path>` + `wc -m` | measured (run by drafter) | usable; command shown in the post |
| F4b | Other corpus counts | 100.6K characters in the docs brief; 110,529 → 76,528 if `README.md`, `assets/` and `verify-prompts.md` are added | docs brief; same command with a wider filter | session; measured | dropped; the corpus above matches the planning figure of 98,560 |
| F5 | Docs, per task | Mac apps 45,805 → 7,425 (−83.8%); Mac browser 45,805 → 6,172 (−86.5%); Mac simulator input 45,805 → 11,047 (−75.9%); simulator-pilot drive 12,278 → 6,417 (−47.7%); simulator-pilot test data 11,351 → 6,884 (−39.4%) | `SKILL.md` plus one reference, at both commits; before: Mac `SKILL.md` 7,489 + `operations.md` 38,316 | measured (run by drafter) | usable; excludes the `setup.md` read |
| F5b | Routing rule | `SKILL.md` says "Read ONLY the one reference for your task (setup first if tools are missing)" | `SKILL.md` at `82b1779` | source | an instruction; no run shows that agents obey it |
| F6 | Docs targets | Per task: more than 65% fewer tokens. Total: 38K characters or less. The docs agent reported stopping before cutting safety rules and screen labels | docs brief and the docs agent's report | session (agent-written brief) | usable as "the brief set" and "the agent reported"; per-task attainment not measured (target in tokens, counts in characters) |
| F7 | Browser screenshots | CDP `extension` and `devtools` screenshots from 2× Retina to 1× CSS pixels; −75% vision tokens | GitHub release; `CHANGELOG.md` | reported; the image has 1/4 of the pixels | usable, engines named |
| F8 | Review result | 2 P0, 4 P1, 10 P2 findings on the pre-release diff; the reviewing agent read code and ran only `validate_distribution.py` | reviewer report | session | usable as "the review reported" |
| F9 | P0 overlay numbering | `guides` boxes were numbered by row position while element numbers had become stable IDs; the released source passes `numbers: Array(ids.prefix(windowCount))` | reviewer report; `Accessibility.swift`, `Guides.swift` at `82b1779` | session for the defect; source for the fix | usable; the defective state was never committed |
| F10 | P1 "No change." | `describe: true` could answer "No change." 250 ms after input; the released text is `No AX change yet (tree:"full" for full tree; wait or describe again before repeating input).` | reviewer report; `SimulatorAccessibility.swift`, `Simulator.swift` at `82b1779` | session for the defect; source for the fix | usable; the message means two serialized accessibility-tree line arrays compare equal (`SimulatorAccessibility.swift:186`), not that the screen is unchanged |
| F10b | A consequence | An agent may read "No change." as a failed tap and repeat the input, for example submitting a form twice | reviewer's reasoning | inference | worded as "can", labeled as the review's point |
| F11 | Other findings | The other 14 findings: status not checked | — | unknown | stated as a limit |
| F12 | Output deltas | `act`, `page` and `describe` return only changes by default; `tree: "full"` restores the full tree; the code returns the full tree on a window change or a large change | `CHANGELOG.md`; `Accessibility.swift` | source | "by default" |
| U1 | A before/after token measurement for the same workflow | The GitHub release says "−58% to −77% per end-to-end workflow". No method or measurement is in the repository or the session material | GitHub release | reported, unsupported | **author must confirm or supply**; the post does not repeat the figure as a result |
| U2 | Delta output savings | no figure recorded | — | unknown | stated as a limit |
| U3 | Tokenizer behind F3 | not recorded | — | unknown | stated as a limit |

## Voice and actors

- Counts and reads that the drafting agent ran (F4, F5, the fix checks) are written without "I". The author reruns them before publishing, or confirms them.
- The agents are named by role: "the agent that did the docs work", "the reviewing agent". A public reader needs to know they are agents.

## Left out on purpose

- The 1.8.0 code reduction (30,004 → 19,611 lines, −34.6%, against a goal of half). It is a second goal-versus-result story.
- How the work was divided across workers.
- The other 14 review findings.
- Paths, session and message identifiers.

## Derived numbers

- F4: (64,559 − 98,560) / 98,560 = −34.5%.
- F5: (7,425 − 45,805) / 45,805 = −83.8%. The same formula gives the other rows.
