# Manual QA Execution — EOA-22514 / EOA-18736 bds-list-group

**Test plan:** `ai-work/qa/test-plans/EOA-22514-manual-qa-test-plan.md`
**Executed:** 2026-12-18
**Branch / commit:** `feature/EOA-18736_bds-list-group_Doc` @ `aac15082`
**Browser:** Chromium (Playwright MCP), desktop viewport 1280×900
**Environment:**
- Components playground: `http://localhost:3334/` (`pnpm dev:components`, Stencil 4.45.2)
- Storybook: `http://localhost:6006/` (Storybook 10.6.7, `pnpm --filter @pxglobal/boreal-docs dev`)

## Result Summary

- **28 passed** (6 with test-plan / wording discrepancies noted below)
- **3 failed**:
  - `TC-ACC-002` — accessible name includes the decorative info-icon glyph (`"Team members "` instead of `"Team members"`). Pre-existing shared `bds-typography` bug tracked in `ai-work/qa/bug-reports/2026-11-30-bds-typography-bug-001.md`.
  - `TC-ACC-008` — axe-core reports critical `aria-required-parent` on all three scans (Stencil `parentNode` polyfill / axe interaction false positive; browser AX tree is correct) plus a serious color-contrast violation in the `MethodsAndEvents` story event-log panel.
  - `TC-VIS-003` — in the `Disabled` story the group-level disabled state does not apply `$boreal-text-disabled` to item text; item color remains `$boreal-text-default`.

## Per-Case Results

### Functional

| Case | Status | Actual / Evidence |
| --- | --- | --- |
| TC-FUNC-001 | ✅ Pass | `Default`: 3 items Alice Johnson / Bob Martinez / Carol Williams; no `.bds-list-group__header`; `.bds-list-group__items` has `role="list"`. |
| TC-FUNC-002 | ✅ Pass | `WithLabel`: "Team members" label visible; label id `bds-list-group-…-label` matches host `aria-labelledby`; hovering info icon renders tooltip "Members who can access this project." |
| TC-FUNC-003 | ✅ Pass | `WithAdd`: add button aria-label = "Add member"; 5 clicks produced 5 `bdsAdd` events and items stopped at 5 (`New member 4`, `New member 5` appended; later clicks ignored by story handler). |
| TC-FUNC-004 | ✅ Pass | `WithAdd`: counter `Members (3/5)` → `Members (4/5)` after add; setting `counterLabel=""` removes counter; setting `maxItems=0` hides counter. |
| TC-FUNC-005 | ✅ Pass | `Disabled`: host has `bds-list-group--disabled`, no add button rendered, all items `tabindex="-1"`, host `aria-disabled="true"`, label color matches resolved `--boreal-text-disabled` (`rgb(196, 199, 201)`); Tab from body does not enter any item. |
| TC-FUNC-006 | ✅ Pass | `WithError`: host has `--error`; error message rendered; adding `helperText="Some helper"` leaves helper hidden (error precedent); setting `disabled=true` removes `--error` class and error message (helper text then becomes visible). |
| TC-FUNC-007 | ✅ Pass | `WithHelperText`: helper text "Drag to reorder items." rendered in footer after items; `aria-describedby` id resolves to that element and matches its id. |
| TC-FUNC-008 | ✅ Pass | `WithOptionsSlot`: 4 options buttons (Filter, Sort, Export, More options) inside `.bds-list-group__header-actions`; adding `showAdd` coexists; Default story has no header, adding/removing `slot="options"` child toggles header render. |
| TC-FUNC-009 | ✅ Pass | `WithItemActions`: 3 items each have `.bds-list-group-item__actions` with Edit/Delete `bds-button`s; clicking Delete propagates to a document click handler (`target=I`, closest button `Delete`, closest item true); Default story items have no actions wrapper. Story itself does not log a click action (verified with native propagation listener). |
| TC-FUNC-010 | ✅ Pass | `MethodsAndEvents`: clicking Alice trash logs `removeItem("item-1") called`, removes item, counter `Members (2/8)`; Bob logs `removeItem("item-2") called`, counter `(1/8)`; `removeItem("nonexistent")` is a no-op; exactly one `tabindex="0"` remains on the next item's drag handle after each removal (`zeroCount=1`). |
| TC-FUNC-011 | ✅ Pass | `MethodsAndEvents`: first Tab goes to Add button, second Tab focuses item-1 handle (`tabindex=0`, focus-visible); Delete emits `bdsRemove` `{value:"item-1", item:HTMLBdsListGroupItemElement}` and removes item; Backspace on next item emits and removes; `DisabledItem` disabled item handle focused programmatically + Delete emits nothing. |
| TC-FUNC-012 | ✅ Pass with note | `WithReorder`: handle cursor `grab`; real drag shows `draggable="true"`, `bds-list-group-item--dragging`, computed opacity `0.4`; dragging item-1 onto item-3 yields order `["item-2","item-3","item-1"]` and `bdsReorder {order:["item-2","item-3","item-1"]}`; after drop `--dragging` removed, opacity 1, `draggable` property false. Note: post-drop attribute is literally `draggable="false"` rather than removed; `--dragging` class applies on `dragstart` (async), not synchronously on mousedown. |
| TC-FUNC-013 | ✅ Pass with wording discrepancy | `WithReorder`: Tab focuses item-1 handle (`tabindex=0`, focus-visible, 2px focus outline); Space adds `--grabbed`, `aria-pressed="true"`, live announcement **"Item picked up. Use the arrow keys to move it, Space to drop it or Escape to cancel."** (plan expected "Item grabbed"); ArrowDown gives `["item-2","item-1","item-3"]`, announcement **"Position 2 / 3"** (plan expected "Item moved 2 / 3"); Enter removes grabbed class, emits `bdsReorder`, announcement "Item dropped", focus returns to item-1 handle. |
| TC-FUNC-014 | ✅ Pass | `WithReorder`: Space on Bob handle grabs; ArrowDown gives `["item-1","item-3","item-2"]`; Escape restores `["item-1","item-2","item-3"]`, no `bdsReorder`, announcement "Reorder cancelled", focus returns to Bob handle. |
| TC-FUNC-015 | ✅ Pass | `Default`: focused first item; ArrowDown moves focus Alice→Bob→Carol and updates tabindexes `[0,-1,-1]→[-1,0,-1]→[-1,-1,0]`; ArrowDown on last stays Carol (no wrap); Home returns Alice; End returns Carol. |
| TC-FUNC-016 | ✅ Pass with note | `WithSelectItems`: clicking `bds-select` input focuses it; its `<input>` is `readonly` by select design, so character deletion cannot be observed there. ArrowDown moved focus to an internal `BDS-LIST-MENU-ITEM` inside the same select (did not move to another list item); Delete/Backspace emitted no `bdsRemove`. Verified character deletion on editable slotted `bds-text-field` in index.html `#lg-rank`: typing `abc`, Delete (selection 0) → `bc`, Backspace → `b`, zero `bdsRemove` events, ArrowDown focus stayed in the input. |
| TC-FUNC-017 | ✅ Pass | `DisabledItem`: item-2 has `bds-list-group-item--disabled` + `aria-disabled="true"`, items 1/3 do not; Tab enters item-1 handle, ArrowDown skips item-2 and lands on item-3 handle; item-2 `pointer-events: none`, mouse click at its center does not focus/activate it; item-2 handle `tabindex="-1"`. |
| TC-FUNC-018 | ✅ Pass with plan-step correction | `WithAdd`: counter starts `Members (3/5)`. Dispatching 4 console `bdsAdd` events only reaches `Members (5/5)` / 5 items because the story handler still enforces max — `dispatchEvent('bdsAdd')` does not bypass the consumer limit. Manually appending 4 items directly makes counter `Members (9/5)`, add button remains rendered, and `bdsAdd` still fires; component is informational only. Test case step should be rewritten. |

### Accessibility

| Case | Status | Actual / Evidence |
| --- | --- | --- |
| TC-ACC-001 | ✅ Pass | `Default`: host `role="group"`, `.bds-list-group__items` `role="list"`, all 3 items `role="listitem"` and contained in list. |
| TC-ACC-002 | ❌ Fail | `WithLabel`: `aria-labelledby` matches label id and label text is "Team members"; however Chromium AX tree reports group name `"Team members "` (private-use icon-font glyph appended) and exact match for `"Team members"` returns 0. `WithAdd` (label without `info`) is exact `"Team members"`. Same known pre-existing bug as `ai-work/qa/bug-reports/2026-11-30-bds-typography-bug-001.md`. Default story has no `aria-labelledby` (pass).
| TC-ACC-003 | ✅ Pass | `WithHelperText`: `aria-describedby` resolves to element with text "Drag to reorder items." and matching id; `WithError`: resolves to "At least one item is required." and matching id. |
| TC-ACC-004 | ✅ Pass | `Disabled`: host `aria-disabled="true"`, items have no `aria-disabled`; `DisabledItem`: item-2 `aria-disabled="true"`, items 1/3 absent. |
| TC-ACC-005 | ✅ Pass | `WithReorder`: handle `role="button"`, `aria-label="Reorder item"`, `aria-pressed="false"`, item `aria-grabbed="false"`; after Space: "Drop item", pressed true, grabbed true; after Enter: "Reorder item", pressed false, grabbed false. |
| TC-ACC-006 | ✅ Pass with wording discrepancy | `.bds-list-group__sr-only` exists with `aria-live="assertive"`, `aria-atomic="true"`, computed 1×1 px absolute, overflow hidden, clip `rect(0px, 0px, 0px, 0px)`. Announcements: grabbed → "Item picked up. Use the arrow keys to move it, Space to drop it or Escape to cancel." (plan: "Item grabbed"); moved → "Position 2 / 3" (plan: "Item moved 2 / 3"); cancelled → "Reorder cancelled". |
| TC-ACC-007 | ✅ Pass | `Default`: only one tab stop; Tab #1 focuses item-1, Tab #2 moves out of list (verified with appended `#after-list` button focused next); after ArrowDown to item-2, click elsewhere, Tab returns to item-2 (`tabindex="-1","0","-1"`); `DisabledItem`: Tab goes item-1 handle → out of list, item-2 handle `tabindex="-1"` and never focused. Note: Storybook story canvas has no other focusable element, so appended a button to verify Tab exit. |
| TC-ACC-008 | ❌ Fail | axe-core 4.11.1: `MethodsAndEvents`, `WithReorder` (grabbed), `WithError` all report **critical `aria-required-parent`** (3 nodes each: listitems say required parent `list` missing). Root cause investigated: Stencil's slot polyfill overrides `bds-list-group-item.parentNode` to the host (`BDS-LIST-GROUP`), while `parentElement` is `.bds-list-group__items[role=list]`; axe's composed-parent walk follows the patched `parentNode` and skips the list wrapper. Browser AX tree snapshot correctly shows `group → list → listitem` — this is an axe/Stencil tool false positive, but it fails the plan's zero-critical expectation. `MethodsAndEvents` additionally reports **serious `color-contrast`** on story-only `.lg-panel-title` "Events log" (`#888` on `#fafafa`, 3.39:1; expected 4.5:1). No serious violations on WithReorder/WithError. Recommendation: configure axe exclusion/document false positive for `aria-required-parent` (or avoid the slot-polyfill parentNode mismatch), and fix story panel color. |

### Visual

| Case | Status | Actual / Evidence |
| --- | --- | --- |
| TC-VIS-001 | ✅ Pass | `Default`: Tab focus shows `2px solid rgb(152, 180, 255)` outline (`= --boreal-stroke-focus`), `outline-offset: -2px`; `WithReorder`: handle focus shows `2px solid rgb(152, 180, 255)`; mouse click leaves `:focus-visible=false`, `outline-style: none`. |
| TC-VIS-002 | ✅ Pass | `WithReorder`: mid-drag item has `bds-list-group-item--dragging` and opacity `0.4`; Space grab adds `--grabbed`, 2px solid focus outline, offset `-2px`, `z-index: 1`; Enter removes both classes, opacity 1, outline none, z-index auto. |
| TC-VIS-003 | ❌ Fail (partial) | `Disabled`: host `--disabled`, label color matches `--boreal-text-disabled` (`rgb(196, 199, 201)`), item cursor `not-allowed`, pointer-events `none` — but item/content text color is `rgb(47, 52, 58)` (`--boreal-text-default`), not disabled token, because items have no `disabled` attr and group disabled SCSS does not style item color. `DisabledItem`: item-2 color `rgb(196, 199, 201)` matches `--boreal-text-disabled`; items 1/3 `rgb(47, 52, 58)` normal; handle color matches `--boreal-icon-disabled` (`rgb(196, 199, 201)`; note `--boreal-icon-default-light` resolves same value in Proximus theme). See `2026-12-18-bds-list-group-bug-001.md`. |
| TC-VIS-004 | ✅ Pass | `WithError`: host `--error`; item borders match `--boreal-stroke-danger-base` (`rgb(231, 76, 60)`); inner error message `<p>` color matches `--boreal-text-danger-base` (`rgb(231, 76, 60)`); setting `disabled=true` removes `--error` class and error message. |
| TC-VIS-005 | ✅ Pass with plan correction | Storybook theme global offers only `proximus`, `connect`, `protect`, `engage` (not Telesign/Masiv/BICS). All four render label, 3 items, 6 action buttons, same 700×196 layout; label color matches each theme's `--boreal-text-default-darker`, item color matches `--boreal-text-default`; no layout regressions. Plan theme names need updating. |

## Additional Index Page Verification

- `packages/boreal-web-components/src/index.html` (served at `http://localhost:3334/`): all 15 `bds-list-group` examples / 36 items hydrated; no console errors or warnings.
- `#lg-dynamic` Add/Remove example: 2 clicks added `item-2`, `item-3` (counter `Members (3/5)`); clicking Alice's Remove removed `alice` leaving `item-2`, `item-3`.
- `#lg-reorder` drag example: dragging `a` onto `c` produced order `["b","c","a"]` and log `bdsReorder → {"order":["b","c","a"]}`.
- `#lg-rank` editable text field: typing `abc`, Delete → `bc`, Backspace → `b`, zero `bdsRemove`; ArrowDown stayed in input.
- `#lg-inputs` select field is `readonly` (select-managed), matching the Storybook select behavior.
- Storybook docs overview (`forms-list-group--overview`) loads 16 story canvases with docs content; Storybook console shows only favicon 404 and CORS-blocked external icon-font stylesheet (`resources-borealds.s3...`), not component errors.

## Bug Repro Sections Added to `index.html`

Three bug repro sections have been appended to `packages/boreal-web-components/src/index.html` so that each identified issue can be manually validated after the fix lands in the code review process:

| Section | Issue | What to verify after fix |
| --- | --- | --- |
| **Bug repro 1 — Disabled group, enabled items** | `bds-list-group` `disabled` without per-item `disabled` — items remain in default text color (TC-VIS-003). | Item text renders in `$boreal-text-disabled` color, not `$boreal-text-default`. |
| **Bug repro 2 — Label with info tooltip** | `bds-typography` info icon exposes its private-use glyph to assistive tech, contaminating the label's accessible name with `""` (TC-ACC-002; pre-existing `2026-11-30-bds-typography-bug-001.md`). | Chromium's AX tree reports the group's name as exactly `"Team members"`; info icon carries `aria-hidden="true"`. |
| **Bug repro 3 — axe aria-required-parent** | axe-core reports critical `aria-required-parent` on every `bds-list-group-item` (parent `role="list"` is present on `.bds-list-group__items`, but Stencil's slot polyfill exposes `item.parentNode` as the host) (TC-ACC-008). | axe-core reports zero violations of this rule for `bds-list-group`; browser AX tree unchanged. |

The Storybook log-panel contrast issue (originally bug repro 4) was dropped — the panel is story-only documentation UI and does not belong to the component under review. The `MethodsAndEvents` story still carries a serious `color-contrast` axe violation, but fixing it is scoped to the Storybook docs, not `bds-list-group` itself.

## Findings / Bugs

1. **Disabled group item styling** (TC-VIS-003, playground **Bug repro 1**). Fix as part of code review.
2. **Accessible name includes info-icon glyph** (TC-ACC-002, playground **Bug repro 2**) — known pre-existing `bds-typography` bug tracked in `ai-work/qa/bug-reports/2026-11-30-bds-typography-bug-001.md`.
3. **axe `aria-required-parent` false positive** (TC-ACC-008, playground **Bug repro 3**) — Stencil slot polyfill patches `bds-list-group-item.parentNode` to host while actual `parentElement` is `.bds-list-group__items[role=list]`; Chromium AX tree is correct.
4. **Test plan wording/steps corrected** — announcement strings (TC-FUNC-013 / TC-ACC-006), drag attribute wording (TC-FUNC-012), readonly `WithSelectItems` input + editable `#lg-rank` coverage (TC-FUNC-016), invalid `dispatchEvent('bdsAdd')` step (TC-FUNC-018), theme names (TC-VIS-005).

## Artifacts

Screenshots under `ai-work/qa/visual-validation/EOA-22514/`:
- `index-page.png`, `storybook-docs.png`
- `vis-001-focus-item-default.png`, `vis-001-focus-handle-with-reorder.png`
- `vis-002-dragging.png`, `vis-002-grabbed.png`
- `vis-003-disabled-story.png`, `vis-003-disabled-item-story.png`
- `vis-004-error-story.png`
- `vis-005-with-item-actions-{proximus,connect,protect,engage}.png`
