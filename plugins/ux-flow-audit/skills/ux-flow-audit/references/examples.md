# Worked example and counterexamples

These are synthetic product examples showing the 5-gate contract, evidence tiers, partial agreement handling, and common failure modes.

## Worked example: Project Inbox & Filter Flow

### Phase 1 (Read-only walkthrough and theme extraction)

**Flows walked (Gate 1 & Gate 2):**
1. `Inbox -> filter by status -> open item -> edit -> return to Inbox` (`observed-live`, browser driver)
2. `Inbox -> archive item -> undo` (`observed-live`, browser driver)
3. `Inbox -> billing export -> download CSV` (`unreached` — staging account lacks billing permission)

**Extracted problem themes (Gate 3):**

| ID | User-felt problem | Flow & step | Evidence | Harm | Candidate direction |
| --- | --- | --- | --- | --- | --- |
| `T1` | Returning from an edited item resets active status filters and scroll position, forcing the user to rebuild the same filter every time. | Flow 1, step 4 -> 5 | `observed-live` (`capture/02-after-back.png`, `src/pages/Inbox.tsx:88`) | High (repeated context loss) | Preserve filter query params and scroll position across item detail navigation. |
| `T2` | Archiving an item removes the row silently with no confirmation or undo affordance, so an accidental click feels irreversible. | Flow 2, step 2 | `observed-live` (`capture/04-archive.png`, `src/components/RowActions.tsx:41`) | Critical (recoverable data loss risk) | Show an inline status toast naming the archived item with a working Undo control. |
| `T3` | Empty search results show the same "No items yet" banner as a brand-new empty inbox, making users think data disappeared. | Flow 1, step 2 (no matches) | `code-inferred` (no zero-match fixture loaded; `src/pages/Inbox.tsx:142`) | Medium (misleading state) | Distinguish empty inbox from zero filter matches and expose a Clear Filters button. |

- **Unreached flows:** Flow 3 (`billing export`) was not entered because the staging account lacks billing permissions.
- **Agreement prompt (Gate 4 — HARD STOP, zero product files edited):** Ask the user to mark each theme `approve`, `re-scope`, `defer`, or `reject`.

### User decision

> `T1`: approve. `T2`: re-scope (use a confirmation dialog for bulk archive, toast + Undo for single-row archive). `T3`: reject (intentionally deferring empty-state redesign to next quarter).

### Phase 2 (Agreed-only implementation and same-flow re-verification)

**Theme-to-change trace (Gate 5):**
- `T1`: Updated URL query sync and scroll restoration in `src/pages/Inbox.tsx` and `src/pages/ItemDetail.tsx`.
- `T2`: Added single-row archive undo toast and bulk-archive confirmation dialog in `src/components/RowActions.tsx` and `src/state/inboxStore.ts`.
- `T3`: Untouched (rejected by user).

**Before -> After verification:**

| Theme | Flow re-walked | Before | After | Status |
| --- | --- | --- | --- | --- |
| `T1` | Flow 1 (filter -> open -> edit -> back) | Filters cleared, list jumped to top (`capture/02-after-back.png`) | `?status=needs-review` and row offset preserved (`capture/05-after-back-fixed.png`) | `verified-live` + `verified-test` (`InboxFilter.test.tsx`) |
| `T2` (single) | Flow 2 (archive -> click Undo) | Row vanished silently (`capture/04-archive.png`) | Toast showed item title + Undo restored row and persisted after reload (`capture/06-undo-restored.png`) | `verified-live` + `verified-test` (`ArchiveUndo.test.tsx`) |
| `T2` (bulk) | Multi-select -> Bulk Archive | Immediate archive | Confirmation dialog named count and allowed cancel/confirm (`BulkArchive.test.tsx`) | `verified-test` (`live` multi-select drag `not measured`) |

## Counterexamples (what fails this skill)

1. **Premature edits before Gate 4:** Editing `RowActions.tsx` during the audit pass because "the missing Undo button is obviously a bug" breaks the agreement contract. Present the theme first; edit only after the user agrees.
2. **Implementation-jargon themes:** Reporting *"T1: Inbox component should migrate from local `useState` to URL search params via Zustand"* instead of describing the user-felt filter loss turns UX review into an unapproved refactor spec.
3. **Armchair or screenshot-only claims:** Labeling a source-only guess as `observed-live`, or claiming `T2` Undo works because a toast appeared in a screenshot without clicking Undo and confirming the row actually returns after reload.
4. **Drive-by edits on rejected/deferred themes:** Cleaning up `T3` "while already inside `Inbox.tsx`" violates explicit user scope. Leave `defer` and `reject` themes untouched.
