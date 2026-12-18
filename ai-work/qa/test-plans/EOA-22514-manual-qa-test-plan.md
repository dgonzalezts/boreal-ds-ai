---
source: https://telesign.atlassian.net/browse/EOA-22514
ticket: EOA-22514
summary: Manual QA
author: Gary Choque
assignee: Daniel Gonzalez
pulled: 2026-12-18
---

# QA Test Plan — EOA-18736 bds-list-group

**Component:** `bds-list-group`, `bds-list-group-item`
**Ticket:** EOA-18736 **Branch:** feature/EOA-18736*bds-list-group*Doc

---

## Overview

`bds-list-group` is a compound component that groups related list items under a labeled section. The parent component (`bds-list-group`) manages layout, state, and all keyboard orchestration through a `KeyboardController` instance; child components (`bds-list-group-item`) handle only their own drag handle events and report state back via the internal `bdsReorderGrab` event. The header area is conditionally rendered only when `label`, a counter, the add button, or the `options` slot is present — rendering no DOM overhead for minimal configurations. Each `bds-list-group-item` renders a leading drag handle (`show-reorder`), a flex content area (default slot), and a trailing actions area (`actions` slot). The parent implements a roving tabindex pattern: only one item (or its drag handle) holds `tabindex="0"` at any time, ensuring a single tab stop within the group. Drag-and-drop reorder triggers `dragstart`/`dragover`/`drop`/`dragend` listeners on the parent, while keyboard reorder uses a two-phase grab/move/drop interaction — Space/Enter grabs the focused item, ArrowUp/ArrowDown move it, Space/Enter drops it in place, and Escape cancels to restore the original DOM order. Item removal is intentionally manual: pressing Delete or Backspace emits `bdsRemove` with the item reference, and consumers call `removeItem()` to execute the removal. A visually hidden `aria-live="assertive"` region broadcasts each reorder action (grabbed, moved, dropped, cancelled) to assistive technology.

## Test Resources

| Resource               | Link                                                                                                                                |
| ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Figma design reference | [bds-list-group](https://www.figma.com/design/rtiE5zGA4aoOuxIQMgfD6h/-BOR--DSG-COMPONENTS-%E2%86%92-FORMS?node-id=1354-11191&m=dev) |
| Jira ticket            | EOA-18736                                                                                                                           |
| Storybook              | `http://localhost:6006/?path=/docs/forms-list-group--docs`                                                                          |

---

## In Scope

`bds-list-group` **props:** `label`, `info`, `disabled`, `counterLabel`, `maxItems`, `showAdd`, `addLabel`, `helperText`, `error`, `errorMessage`
`bds-list-group-item` **props:** `showReorder`, `disabled`, `value`
`bds-list-group` **slots:** default (item children), `options` (header actions)
`bds-list-group-item` **slots:** default (content), `actions` (trailing controls)
`bds-list-group` **events:** `bdsAdd` (void), `bdsReorder` (`{ order: string[] `}), `bdsRemove` (`{ item, value `})
`bds-list-group` **method:** `removeItem(item: string | HTMLBdsListGroupItemElement)`
**Keyboard navigation:**

- ArrowUp / ArrowDown — move focus between non-disabled items (roving tabindex)
- Home / End — jump to first / last item
- Delete / Backspace — emit `bdsRemove` for the focused item
- Space / Enter on drag handle — grab an item to begin keyboard reorder
- ArrowUp / ArrowDown while grabbed — move the grabbed item up or down
- Space / Enter while grabbed — drop the item at current position
- Escape while grabbed — cancel and restore original order
  **ARIA roles and attributes:** `role="group"`, `role="list"`, `role="listitem"`, `role="button"` (drag handle), `aria-labelledby`, `aria-describedby`, `aria-disabled`, `aria-grabbed`, `aria-pressed`, `aria-live="assertive"`, `aria-atomic`
  **Focus management:** roving tabindex, guard-key suppression inside slotted inputs/buttons
  **Visual states:** default, hover, focus-visible, error, disabled (group), disabled (item), dragging, grabbed
  **Multi-brand theme rendering:** Proximus, Telesign, Masiv, BICS

---

## Out of Scope

- Performance and load testing
- Automated e2e tests (manual execution only)
- Internal `KeyboardController` utility internals
- Internal `bdsReorderGrab` event (consumed only by the parent; not part of the public API)
- Consumer-side limit enforcement (`maxItems` is informational only — enforcing the add limit is the developer's responsibility)
- Form submission blocking (`error` is visual only)
- Screen reader announcements in NVDA / JAWS (axe DevTools only)

---

## Environment

- **Storybook:** run `pnpm dev:docs` from the repo root and open the `bds-list-group` stories
- **Browser:** Chrome (latest stable)
- **DevTools:** open for ARIA inspection and computed-style checks
- **Stories to use:** Default, WithLabel, WithAdd, WithReorder, WithError, Disabled, WithHelperText, WithOptionsSlot, WithItemActions, WithAvatarItems, WithStatusItems, WithBadgeItems, WithSelectItems, WithTagConditions, DisabledItem, MethodsAndEvents

---

## How Testing Will Be Done

Start Storybook (at the root of the monorepo):

```
pnpm dev:docs

```

Open `http://localhost:6006` → Forms → `List Group`
Execute test cases in order: Functional → Accessibility → Visual → Regression
ARIA inspection: DevTools → Elements → Accessibility tab (or axe DevTools extension)

---

## Risk Assessment

| Risk                                                                                                                                                                                  | Probability | Impact | Mitigation                                                                                                                   |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------- | ------ | ---------------------------------------------------------------------------------------------------------------------------- |
| Keyboard guard keys (`guardKeys` handler) may allow arrow/delete keys to leak into slotted `bds-select` or `bds-text-field` inputs, triggering unintended item navigation or deletion | M           | H      | Specifically test TC-FUNC-016 with `WithSelectItems` story; verify no list navigation fires when typing in a select dropdown |
| Roving tabindex (`_syncTabindex`) may lose the active tab stop after `removeItem()` is called, leaving no item with `tabindex="0"`                                                    | M           | H      | Verify focus target after removal in TC-FUNC-013; check tabindex on remaining items via DevTools                             |
| Escape-to-cancel reorder (`_release(true)`) may fail to restore exact DOM order when items have no `value` prop (falls back to index-based IDs)                                       | M           | M      | Test cancellation on `WithReorder` with items that have no `value`; verify DOM order matches pre-grab snapshot               |
| `bds-list-group--error` class is suppressed when `disabled` is `true` (effectiveError logic) — combined state produces no visual error feedback                                       | L           | M      | Test errordisabled combo in TC-FUNC-008; confirm no error styling or message is shown                                        |
| `bds-list-group-item--dragging` opacity-0.4 during drag may render items invisible over light backgrounds in certain brand themes                                                     | L           | M      | Confirm opacity and z-index on `WithReorder` story across all themes in TC-VIS-002                                           |
| `aria-live="assertive"` region announcements may be skipped by screen readers if re-rendered too quickly during consecutive keyboard moves                                            | M           | M      | Verify announcement text updates in TC-ACC-006 using axe DevTools and browser accessibility tree                             |

---

## Test Cases

### Functional

#### TC-FUNC-001: Default render — no header, three items

**Priority:** P0 **Story:** Default
**Steps:**

1. Open the Default story. Expected: three `bds-list-group-item` elements are visible with text "Alice Johnson", "Bob Martinez", "Carol Williams". ✅
1. Inspect the DOM. Expected: no `.bds-list-group__header` element is rendered (no label, counter, add button, or options slot). ✅
1. Inspect the items container. Expected: `role="list"` is present on `.bds-list-group__items`. ✅

---

#### TC-FUNC-002: `label` prop renders in header

**Priority:** P0 **Story:** WithLabel
**Steps:**

1. Open the WithLabel story (`label="Team members"`, `info="Members who can access this project."`). Expected: the label text "Team members" is visible in the header. ✅
1. Inspect the label element. Expected: it has an `id` matching the `aria-labelledby` on the host. ✅
1. Hover over the info icon next to the label. Expected: the tooltip "Members who can access this project." appears. ✅

---

#### TC-FUNC-003: `showAdd` displays add button and emits `bdsAdd`

**Priority:** P0 **Story:** WithAdd
**Steps:**

1. Open the WithAdd story (`show-add`, `add-label="Add member"`). Expected: a () button appears in the header actions area. ✅
1. Click the () button. Expected: the `bdsAdd` event fires (visible in Storybook Actions panel) and a new item "New member 4" is appended to the list. ✅
1. Click () four more times to reach `max-items="5"`. Expected: after the 5th item, clicks are ignored (enforced by story logic) and no new items are appended. 💡 Known behavior: `max-items` is informational only — consumer must enforce the limit
1. Inspect the add button `aria-label`. Expected: it matches `add-label="Add member"`. ✅

---

#### TC-FUNC-004: Counter display (`counterLabel` `maxItems`)

**Priority:** P1 **Story:** WithAdd
**Steps:**

1. Open the WithAdd story with `counter-label="Members"` and `max-items="5"`. Expected: the header shows counter text "Members (3/5)". ✅
1. Click () to add a new item. Expected: the counter updates to "Members (4/5)". ✅
1. Remove `counter-label` via Storybook controls (set to empty string). Expected: the counter element disappears entirely. ✅
1. Set `max-items="0"` via Storybook controls. Expected: the counter element is hidden. ✅

---

#### TC-FUNC-005: `disabled` hides add button and makes items non-focusable

**Priority:** P0 **Story:** Disabled
**Steps:**

1. Open the Disabled story (`disabled`, `label="Team members"`). Expected: the host has class `bds-list-group--disabled`. ✅
1. Expected: the add () button is not rendered in the DOM. ✅
1. Press Tab to attempt focus on any item. Expected: no item receives focus (all items have `tabindex="-1"`). ✅
1. Inspect the host ARIA attributes. Expected: `aria-disabled="true"` is present. ✅
1. Inspect the label. Expected: it renders with disabled styling (color matches `$boreal-text-disabled` token). ✅

---

#### TC-FUNC-006: Error state shows `errorMessage` and suppresses `helperText`

**Priority:** P0 **Story:** WithError
**Steps:**

1. Open the WithError story (`error`, `error-message="At least one item is required."`, `label="Team members"`). Expected: the host has class `bds-list-group--error`. ✅
1. Expected: the error message "At least one item is required." is rendered in the footer. ✅
1. Add `helper-text="Some helper"` via Storybook controls. Expected: the helper text is not shown — the error message takes precedence. ✅
1. Toggle `disabled` to `true`. Expected: error styling and message disappear (effectiveError = error && !disabled logic). 💡 Combined errordisabled state produces no visual error feedback — this is intentional per TSX logic

---

#### TC-FUNC-007: `helperText` renders below items without error

**Priority:** P1 **Story:** WithHelperText
**Steps:**

1. Open the WithHelperText story (`helper-text="Drag to reorder items."`). Expected: the helper text "Drag to reorder items." appears below the items. ✅
1. Inspect `aria-describedby` on the host. Expected: it references the helper text element ID. ✅

---

#### TC-FUNC-008: `options` slot renders in header actions area

**Priority:** P1 **Story:** WithOptionsSlot
**Steps:**

1. Open the WithOptionsSlot story. Expected: four icon buttons (Filter, Sort, Export, More options) appear in the header actions area. ✅
1. Toggle the options slot off via Storybook control (`slot="options"` → false) in the Default story controls. Expected: the slot container is not rendered. ✅
1. Add both `show-add` and options slot simultaneously. Expected: the add () button and the slotted buttons coexist in the header actions area. ✅

---

#### TC-FUNC-009: `actions` slot renders trailing controls per item

**Priority:** P1 **Story:** WithItemActions
**Steps:**

1. Open the WithItemActions story. Expected: each item shows "Edit" and "Delete" icon buttons on its trailing side (`.bds-list-group-item__actions`). ✅
1. Click the "Delete" button on the first item. Expected: the click event propagates normally to the consumer handler (Storybook log shows the event). ✅
1. Inspect an item with no `actions` slot. Expected: `.bds-list-group-item__actions` span is not rendered in the DOM (conditional on `hasActionsSlot`). ✅

---

#### TC-FUNC-010: `removeItem()` removes by value and by element reference

**Priority:** P0 **Story:** MethodsAndEvents
**Steps:**

1. Open the MethodsAndEvents story. Click the trash icon on item "Alice Johnson" (value `"item-1"`). Expected: the event log shows `removeItem("item-1") called` and "Alice Johnson" is removed from the list. ✅
1. Click the trash icon on "Bob Martinez" (value `"item-2"`). Expected: "Bob Martinez" is removed and the counter decrements. ✅
1. Call `removeItem("nonexistent")` via browser console. Expected: nothing happens (call is silently ignored). ✅
1. After removal, confirm remaining items still have correct roving tabindex. Expected: one item has `tabindex="0"`, others have `tabindex="-1"`. ✅

---

#### TC-FUNC-011: `bdsRemove` event emitted on Delete/Backspace

**Priority:** P0 **Story:** MethodsAndEvents
**Steps:**

1. Open the MethodsAndEvents story. Focus the first item ("Alice Johnson") using Tab or Arrow keys. Expected: the item (or its drag handle) has `tabindex="0"` and is visible as focused. ✅
1. Press Delete. Expected: `bdsRemove` fires with payload `{ value: "item-1", item: <HTMLBdsListGroupItemElement> `} logged in the events panel; the item is removed automatically by the story's `bdsRemove` handler calling `removeItem()`. ✅
1. Focus the next item and press Backspace. Expected: `bdsRemove` fires for that item. ✅
1. Focus a disabled item (use DisabledItem story). Press Delete. Expected: `bdsRemove` is NOT emitted for the disabled item. ✅

---

#### TC-FUNC-012: Drag-and-drop reorder

**Priority:** P0 **Story:** WithReorder
**Steps:**

1. Open the WithReorder story. Hover over the drag handle (six-dots icon) of "Alice Johnson". Expected: the cursor changes to `grab`. ✅
1. Mouse down on the drag handle to initiate drag. Expected: the item element gains `draggable="true"` attribute. 💡 The `bds-list-group-item--dragging` class (and `opacity: 0.4`) is applied on the `dragstart` event, not on `mousedown`.
1. Drag "Alice Johnson" over "Carol Williams" and drop. Expected: "Alice Johnson" appears after "Carol Williams" in the list; `bdsReorder` event fires with payload `{ order: ["item-2", "item-3", "item-1"] `}. ✅
1. After drop, the `--dragging` class is removed and the item's `draggable` attribute becomes `"false"` (it is not removed). Expected: item opacity returns to 1. ✅

---

#### TC-FUNC-013: Keyboard reorder — grab, move, drop

**Priority:** P0 **Story:** WithReorder
**Steps:**

1. Open the WithReorder story. Tab to focus the drag handle of "Alice Johnson". Expected: drag handle has `tabindex="0"` and shows focus ring. ✅
1. Press Space. Expected: item "Alice Johnson" is grabbed (`bds-list-group-item--grabbed` class applied, `aria-pressed="true"`, SR-only region updated to "Item picked up. Use the arrow keys to move it, Space to drop it or Escape to cancel."). ✅
1. Press ArrowDown. Expected: "Alice Johnson" moves down one position (before "Carol Williams"); SR-only region updates with "Position {N} / {total}" format (e.g. "Position 2 / 3"). ✅
1. Press Enter to drop. Expected: `bds-list-group-item--grabbed` class removed, `bdsReorder` event emitted with new order, SR-only region updated to "Item dropped". ✅
1. Verify focus returns to the drag handle of "Alice Johnson" after drop. Expected: drag handle retains focus. ✅

---

#### TC-FUNC-014: Keyboard reorder — Escape cancels and restores order

**Priority:** P0 **Story:** WithReorder
**Steps:**

1. Open the WithReorder story. Focus the drag handle of "Bob Martinez". Press Space to grab. Expected: item is grabbed. ✅
1. Press ArrowDown to move "Bob Martinez" to position 3. Expected: DOM order changes. ✅
1. Press Escape. Expected: DOM order is restored to its pre-grab state; `bdsReorder` is NOT emitted; SR-only region shows "Reorder cancelled"; focus returns to the drag handle. ✅

---

#### TC-FUNC-015: Arrow key navigation between items (roving tabindex)

**Priority:** P0 **Story:** Default
**Steps:**

1. Open the Default story. Tab into the first item. Expected: first item has `tabindex="0"` and receives focus. ✅
1. Press ArrowDown. Expected: focus moves to the second item; first item gets `tabindex="-1"`. ✅
1. Press ArrowDown again. Expected: focus moves to the third item. ✅
1. Press ArrowDown at the last item. Expected: focus does not wrap (wrap=false); stays on the last item. ✅
1. Press Home. Expected: focus jumps to the first item. ✅
1. Press End. Expected: focus jumps to the last item. ✅

---

#### TC-FUNC-016: Guard keys — slotted inputs do not trigger list navigation

**Priority:** P1 **Story:** WithSelectItems (readonly select), playground `#lg-rank` (editable text-field)
**Steps:**

1. Open the WithSelectItems story. Click inside a `bds-select` inside an item to focus it. Expected: the select input receives focus. 💡 The select's `<input>` is `readonly` (select-managed), so character deletion cannot be observed inside it; arrow navigation stays internal to the select.
1. Press ArrowDown inside the select. Expected: the select dropdown navigates internally; the list does NOT move focus to the next item. ✅
1. Press Delete inside the select input. Expected: `bdsRemove` is NOT emitted. 💡 Because the input is readonly, no character is deleted either; no list-level removal fires.
1. Press Backspace inside the select input. Expected: `bdsRemove` is NOT emitted. 💡 Same as above.
1. **Additional coverage** — verify guard keys against an editable slotted input using the component playground `#lg-rank` section (rank example with `bds-text-field`):

   1. Click inside the text field to focus it and type "abc".
   1. With the caret at position 0, press Delete. Expected: the first character is deleted (`abc` → `bc`), `bdsRemove` is NOT emitted.
   1. With the caret at the end, press Backspace. Expected: the last character is deleted (`bc` → `b`), `bdsRemove` is NOT emitted.
   1. Press ArrowDown. Expected: focus stays in the text field (arrow is consumed by the input); list navigation does not fire.

---

#### TC-FUNC-017: Disabled `bds-list-group-item` skipped during navigation

**Priority:** P1 **Story:** DisabledItem
**Steps:**

1. Open the DisabledItem story (item-1 and item-3 are enabled; item-2 "Bob Martinez (locked)" is disabled). Expected: disabled item has class `bds-list-group-item--disabled` and `aria-disabled="true"`. ✅
1. Tab into item-1 "Alice Johnson". Press ArrowDown. Expected: focus skips item-2 and lands on item-3 "Carol Williams" directly. ✅
1. Focus item-2 via click (should not be possible due to `pointer-events: none`). Expected: item-2 cannot be clicked or focused. ✅

---

#### TC-FUNC-018: `maxItems` is informational — does not prevent adding beyond limit

**Priority:** P1 **Story:** WithAdd
**Steps:**

1. Open the WithAdd story with `max-items="5"` and 3 items. Expected: counter shows "Members (3/5)". ✅
1. Click the add button beyond the max (5+ times). Expected: the story's consumer handler stops appending at 5; the component itself does not block. 💡 `maxItems` is display-only — the consumer must enforce the limit.
1. From the browser console, append items directly (bypassing the consumer handler):
   ```js
   const g = document.querySelector('bds-list-group');
   for (let i = 1; i <= 4; i++) {
     const item = document.createElement('bds-list-group-item');
     item.setAttribute('value', 'extra-' + i);
     item.textContent = 'Extra item ' + i;
     g.appendChild(item);
   }
   ```
   Expected: the counter continues to increment beyond the max (e.g. "Members (9/5)"); the add button stays rendered. ✅
1. Dispatch `bdsAdd` from the console. Expected: the event still fires (the component does not block consumer listeners), confirming the informational-only behavior. 💡 Note: the story's own `bdsAdd` handler still enforces the max, so `dispatchEvent(new CustomEvent('bdsAdd'))` will **not** add a new item by itself — it only triggers the consumer's limit check.

---

### Accessibility

#### TC-ACC-001: ARIA role chain — group → list → listitem

**Priority:** P0 **Story:** Default
**Steps:**

1. Open the Default story. Inspect the host element in DevTools Accessibility panel. Expected:

- Host element has `role="group"`
- `.bds-list-group__items` has `role="list"`
- Each `bds-list-group-item` host has `role="listitem"`

---

#### TC-ACC-002: `aria-labelledby` wires to label element

**Priority:** P0 **Story:** WithLabel
**Steps:**

1. Open the WithLabel story. Inspect the host `aria-labelledby` attribute. Expected:

- `aria-labelledby` value matches the `id` of the rendered label element ✅
- The accessible name of the group computed by DevTools is "Team members" ❌ — actually "Team members " (private-use glyph appended). Pre-existing shared `bds-typography` bug: the info icon has no `aria-hidden="true"` and its icon-font glyph is read as part of the label. Tracked at `ai-work/qa/bug-reports/2026-11-30-bds-typography-bug-001.md`; playground repro: `packages/boreal-web-components/src/index.html` → **Bug repro 2 — Label with info tooltip**.

1. Switch to Default story (no label). Expected:

- `aria-labelledby` attribute is absent on the host ✅

---

#### TC-ACC-003: `aria-describedby` wires to helper/error text

**Priority:** P0 **Story:** WithHelperText, WithError
**Steps:**

1. Open the WithHelperText story. Inspect host `aria-describedby`. Expected:

- `aria-describedby` references the helper text element ID
- The referenced element's text content is "Drag to reorder items."

1. Switch to WithError story. Expected:

- `aria-describedby` references the error message element
- The referenced element's text is "At least one item is required."

---

#### TC-ACC-004: `aria-disabled` on host and items

**Priority:** P0 **Story:** Disabled, DisabledItem
**Steps:**

1. Open the Disabled story. Inspect the host element. Expected:

- Host element has `aria-disabled="true"`
- All `bds-list-group-item` children do NOT have `aria-disabled` set by the group (items manage their own)

1. Open the DisabledItem story. Inspect item-2 ("Bob Martinez (locked)"). Expected:

- Item has `aria-disabled="true"`
- Items 1 and 3 do not have `aria-disabled`

---

#### TC-ACC-005: Drag handle ARIA (`role`, `aria-label`, `aria-pressed`, `aria-grabbed`)

**Priority:** P0 **Story:** WithReorder
**Steps:**

1. Open the WithReorder story. Inspect the drag handle span on item-1. Expected:

- `role="button"` is present
- `aria-label` is "Reorder item" (un-grabbed state)
- `aria-pressed="false"` is present
- Parent `bds-list-group-item` has `aria-grabbed="false"`

1. Press Space on the drag handle to grab the item. Expected:

- `aria-label` changes to "Drop item"
- `aria-pressed="true"` is set on the handle
- Parent `bds-list-group-item` has `aria-grabbed="true"`

1. Press Enter to drop. Expected:

- `aria-label` returns to "Reorder item"
- `aria-pressed="false"` is restored
- `aria-grabbed="false"` on the item

---

#### TC-ACC-006: SR-only live region announces reorder actions

**Priority:** P0 **Story:** WithReorder
**Steps:**

1. Open the WithReorder story. Inspect the DOM for `.bds-list-group__sr-only`. Expected:

- Element has `aria-live="assertive"` and `aria-atomic="true"` ✅
- Element is visually hidden (not visible on screen) ✅

1. Grab an item (Space on drag handle). Expected:

- The live region text updates to "Item picked up. Use the arrow keys to move it, Space to drop it or Escape to cancel."

1. Press ArrowDown to move. Expected:

- The live region text updates to "Position {N} / {total}" format (e.g. "Position 2 / 3")

1. Press Escape to cancel. Expected:

- The live region text updates to "Reorder cancelled" ✅

---

#### TC-ACC-007: Roving tabindex — single tab stop in the list

**Priority:** P0 **Story:** Default
**Steps:**

1. Open the Default story. Tab through the page to reach the list. Expected:

- A single Tab keypress focuses one item (the first non-disabled item)
- A second Tab press exits the list entirely

1. Navigate items with ArrowDown to item-2, then click elsewhere on the page. Tab back to the list. Expected:

- Focus returns to item-2 (last active item retained `tabindex="0"`)

1. Open DisabledItem story. Tab into the list. Expected:

- The disabled item (item-2) is entirely skipped by Tab

---

#### TC-ACC-008: axe DevTools accessibility scan

**Priority:** P0 **Story:** MethodsAndEvents
**Steps:**

1. Open the MethodsAndEvents story. Run the axe DevTools extension on the story canvas. Expected:

- Zero critical or serious violations reported ❌ — two issues:
  - **axe `aria-required-parent` (critical, 3 nodes)**: Stencil's slot polyfill overrides `bds-list-group-item.parentNode` to the host, while `parentElement` correctly points at `.bds-list-group__items[role=list]`. axe's composed-parent walk follows the patched `parentNode` and skips the list wrapper, reporting a false positive. Chromium's actual AX tree snapshot shows the correct `group → list → listitem` chain. Playground repro: `packages/boreal-web-components/src/index.html` → **Bug repro 3 — axe aria-required-parent**; validate with `npx @axe-core/cli http://localhost:3334/ --rules aria-required-parent`.
  - **Story-only `color-contrast` (serious, 1 node)**: the `MethodsAndEvents` story's own `.lg-panel-title` uses `#888` on `#fafafa` (contrast 3.39:1, expected ≥ 4.5:1). Not a component bug; fix belongs to the story's styling.
1. Open the WithReorder story. Grab an item and run axe while the item is in grabbed state. Expected:

- Zero critical or serious violations (dynamic `aria-grabbed`, `aria-pressed` states are valid) ❌ — axe still reports the `aria-required-parent` false positive (same Stencil/axe interaction as step 1). No serious violations specific to the component.

1. Open the WithError story and run axe. Expected:

- Zero critical or serious violations; `aria-describedby` references a valid element ❌ — `aria-describedby` does reference a valid element ✅, but axe still reports the `aria-required-parent` false positive (same Stencil/axe interaction as step 1). No serious violations specific to the component.

---

### Visual

#### TC-VIS-001: Focus-visible ring on items and drag handle

**Priority:** P1 **Story:** Default, WithReorder
**Steps:**

1. Open the Default story. Tab to focus the first item. Expected: the item shows a 2px focus outline using the `$boreal-stroke-focus` token (outline-offset: -2px). ✅
1. Open the WithReorder story. Tab to focus a drag handle. Expected: the drag handle shows a 2px focus outline using `$boreal-stroke-focus`. ✅
1. Click the item to focus it via mouse. Expected: no focus ring is visible (`:focus-visible` only). ✅

---

#### TC-VIS-002: Dragging and grabbed visual states

**Priority:** P1 **Story:** WithReorder
**Steps:**

1. Begin dragging an item. Expected: the item gets class `bds-list-group-item--dragging` and renders at `opacity: 0.4`. ✅
1. Grab an item via Space (keyboard). Expected: the item gets class `bds-list-group-item--grabbed` and shows a 2px `$boreal-stroke-focus` outline with `z-index: 1`. ✅
1. Drop the item (Enter). Expected: both `--dragging` and `--grabbed` classes are removed and the item returns to default appearance. ✅

---

#### TC-VIS-003: Disabled visual states

**Priority:** P1 **Story:** Disabled, DisabledItem
**Steps:**

1. Open the Disabled story. Expected: host has class `bds-list-group--disabled`; label text color matches `$boreal-text-disabled` token. ✅
1. Inspect an item in the disabled group. Expected: item text color matches `$boreal-text-disabled`; cursor is `not-allowed`; `pointer-events: none`. ❌ — cursor is `not-allowed` ✅ and `pointer-events` is `none` ✅, but item text color remains `$boreal-text-default` (not `$boreal-text-disabled`) because the group's disabled rule only sets cursor/pointer-events, not item color. The `$boreal-text-disabled` color is only applied when the item itself has the `disabled` attribute (via `bds-list-group-item--disabled`). Playground repro: `packages/boreal-web-components/src/index.html` → **Bug repro 1 — Disabled group, enabled items**.
1. Open the DisabledItem story. Expected: "Bob Martinez (locked)" item is styled with `$boreal-text-disabled` and disabled reorder handle matches `$boreal-icon-disabled`. ✅
1. Confirm enabled items (item-1, item-3) retain normal text color in the same group. ✅

---

#### TC-VIS-004: Error visual state

**Priority:** P1 **Story:** WithError
**Steps:**

1. Open the WithError story. Expected: host has class `bds-list-group--error`; the footer area renders in error styling (error color tokens applied). ✅
1. Inspect the error message text color. Expected: it matches the error color token from the design system. ✅
1. Toggle `disabled=true` while `error=true`. Expected: error class is removed and error message does not appear (effectiveError = `error && !disabled`). ✅

---

#### TC-VIS-005: Multi-brand theme rendering

**Priority:** P2 **Story:** WithItemActions
**Steps:**

1. Open the WithItemActions story. Using the Storybook theme switcher, switch to the **Proximus** theme. Expected: label, item text, and action buttons render correctly with Proximus brand tokens. ✅
1. Switch to **Connect** theme. Expected: same layout, Connect brand tokens applied (colors, typography). ✅
1. Switch to **Protect** theme. Expected: same layout, Protect brand tokens applied. ✅
1. Switch to **Engage** theme. Expected: same layout, Engage brand tokens applied with no visual regressions. ✅

💡 The Storybook theme switcher in `preview.ts` exposes four themes: `proximus`, `connect`, `protect`, `engage`. These map to the four Boreal theme files shipped by `@pxglobal/boreal-style-guidelines` (`theme-proximus.css`, `theme-connect.css`, `theme-protect.css`, `theme-engage.css`). There are no Telesign/Masiv/BICS theme entries in the Storybook toolbar.

---

## Known Design Gaps

| Gap                                                   | Details                                                                                                                                                                                                                                      |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `maxItems` does not enforce the limit                 | The MDX documentation includes a prominent warning callout, but `maxItems` only updates the counter display — it never hides the add button or rejects new items. Consumer must enforce the limit via the `bdsAdd` handler. See TC-FUNC-018. |
| `error` does not block form submission                | `error` is visual-only. The MDX notes this but there is no `invalid` or `required` ARIA attribute emitted. Consider `aria-invalid` on the host for screen reader feedback.                                                                   |
| `bds-list-group-item` props not in top-level ArgTypes | `showReorder`, `disabled`, and `value` on the item are not directly surfaced in the Storybook ArgTypes panel — they are proxied via story-level `slotReorder` boolean control. This makes it harder to discover item props in the Docs tab.  |
| No story for combined error rich content              | No story combines `error`/`errorMessage` with complex item content (avatars, selects, badges). Visual regression for error border on a rich list is untested in Storybook.                                                                   |
| `addLabel` defaults to empty string                   | When `addLabel` is not set, the add button falls back to an internal `ARIA_LABELS.Add` constant. The fallback value is not documented in the MDX or ArgTypes. Testers should verify the fallback renders a meaningful accessible label.      |
