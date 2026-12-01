# BUG-001: `bds-calendar-grid` roving tab stop does not follow focus that is not a keyboard move or a parent re-render

**Severity:** Low
**Priority:** P3 (Low to Medium)
**Type:** Functional / Accessibility (keyboard focus management)
**Status:** Open
**Component:** `bds-calendar-grid` (inside `bds-date-picker`), and the shared `KeyboardController` grid navigation (`src/utils/a11y/keyboard`)
**Discovered during:** fixing the same defect in `bds-emoji-picker` (branch `feat/EOA-21589-bds-text-editor-v2`); browser repro run on 2026-12-01
**Catalog:** `ai-work/testing/failure-modes/bds-calendar-grid.md`, row FM-CG-22 (pending-decision)
**Affects:** `bds-date-picker` and any standalone use of `bds-calendar-grid`; the cause is library-wide, because `KeyboardController` never syncs the roving tab stop on `focusin`

---

## Environment

- **Component:** `packages/boreal-web-components/src/components/forms/bds-date-picker/bds-calendar-grid/bds-calendar-grid.tsx`
- **Shared utility:** `packages/boreal-web-components/src/utils/a11y/keyboard` (`KeyboardController`, `applyRovingTabindex`, `applyGridRovingTabindex`); it has no `focusin` handling
- **OS / browser:** macOS 26.7, Chromium 156 (Playwright). WebKit not run. Safari.app not tested.
- **Page:** the `boreal-web-components` dev server playground (`pnpm dev:components`, `http://localhost:3333/`)
- **Setup used:** `<bds-date-picker calendar-type="basic" min="2026-12-05" max="2026-12-25">` with a `bds-text-field` in `slot="field"`, opened by clicking its input (`basic` keeps the popover open). Today was 2026-12-01, so Dec 1 to 4 and Dec 26 to 31 are disabled, Nov 29 to 30 and the January days are grey filler cells. Clicks on disabled and filler cells used Playwright `force: true`, because those cells are `aria-disabled`.
- **Build:** branch `feat/EOA-21589-bds-text-editor-v2`; the calendar-grid and date-picker sources are unmodified on that branch (last changed 2026-11-24)

---

## Description

`bds-calendar-grid` keeps exactly one day cell with `tabindex="0"` (the roving tab stop) so that Tab enters and leaves the grid in one stop. The stop is moved only by keyboard navigation (`KeyboardController`) and by `markTabbableCell` and `focusCell` in `componentDidUpdate`. `handleDayFocusIn` only emits `bdsDayFocus`, and nothing in `src/utils/a11y/keyboard` listens to `focusin`.

In `bds-date-picker` the problem is mostly hidden: the picker builds a new `MonthGrid` object on every render, so `@Watch('grid')` fires, `componentDidUpdate` runs, and `focusCell` re-applies the roving stop to the cell that has focus. When a focus change does not cause a re-render of the grid, the stop stays on the previous cell while focus is on another one. After that, Tab and Shift+Tab re-enter the grid at the old cell, and clicking a disabled cell makes Tab jump back to the stale stop instead of leaving the grid.

---

## Steps to Reproduce

Use the setup above. Define in the console:

```js
const g = document.querySelector('bds-calendar-grid');
const stops = () => [...g.querySelectorAll('td[tabindex="0"]')];
```

On open, there is one stop on Dec 5 (the first enabled day) and focus is in the input.

**Case A: programmatic focus on an enabled day (single mode, no selection)**

1. Run `g.querySelector('td[aria-label*="20"]').focus()`
2. Compare `document.activeElement` with `stops()[0]`
3. Press Tab, then Shift+Tab

**Case B: mouse click on a disabled or filler day**

1. Click the disabled day Dec 1 (B1), or the grey filler day Nov 29 (B2)
2. Compare `document.activeElement` with `stops()[0]`
3. Press Tab, then Shift+Tab

**Case R3: range mode (attribute `range`)**

1. Select a range (click Dec 14, then Dec 19), then click the disabled day Dec 1
2. Compare `document.activeElement` with `stops()[0]`; press Shift+Tab

**Case C: quick-picker cells**

1. Click the header month/year label to open the month picker
2. Click the disabled month Jan (C1); compare `document.activeElement` with the picker's `td[tabindex="0"]`
3. Open the year view and click the disabled year 2020 (C4); press Tab, then Shift+Tab

---

## Expected Behavior

The single tab stop follows the cell that has focus, whichever way focus got there (keyboard, mouse click, programmatic `.focus()`). Tab and Shift+Tab re-entry then land on the last focused cell, and a click on a disabled cell does not leave Tab pointing at an unrelated cell. This is how `bds-emoji-picker` now behaves (an `onFocusin` handler sets `tabindex="0"` on the focused button and `-1` on the others).

## Actual Behavior

| Case | Stop (`tabindex="0"`) | `document.activeElement` | Observed |
| ---- | --------------------- | ------------------------ | -------- |
| A: `.focus()` on Dec 20 | Dec 5 | Dec 20 | Tab then Shift+Tab lands on Dec 5, not Dec 20 |
| B1: click disabled Dec 1 | Dec 5 | Dec 1 | Tab goes to Dec 5 (the stop) instead of leaving the grid; Shift+Tab from there goes to the header "choose month" button |
| B2: click filler Nov 29 | Dec 5 | Nov 29 | Same as B1 |
| R3: range, click disabled Dec 1 | Dec 19 | Dec 1 | Shift+Tab goes to the header button |
| C1: month picker, click disabled Jan | Dec | Jan | Tab goes to Dec; Shift+Tab goes to the "2026" header button; the view stays on months |
| C4: year view, click disabled 2020 | 2026 | 2020 | Tab then Shift+Tab ends on the Close button |

There is always exactly one stop. Not reproduced (masked, the stop follows the click): single mode (basic) click on an enabled day (Dec 17), and range mode clicks on enabled days (Dec 14, Dec 19), because the click changes state, the picker re-renders, and `componentDidUpdate` re-applies the stop.

Observation C0: while the month quick-picker is open there are 2 tab stops (the picker's Dec cell and the day-grid cell Dec 5 behind the overlay). Whether the hidden stop is reachable by Tab was not tested.

By code reading only (not reproduced in a browser): clicking an already selected enabled day with no state change leaves the stop where it was, and a standalone `bds-calendar-grid` with a stable `grid` reference moves the stop to the priority cell on a prop-only update such as `selectedDate`, while focus stays on the cell the user was on.

---

## Visual Evidence

- Console output and cell comparisons from the QA run on 2026-12-01 (scripts in the session scratchpad, `qa/t3.js`). No screenshots attached.
- Console errors: none (only the benign `[BorealDS Button] No accessible name found` warnings).

---

## Impact

- **User impact:** minor. Keyboard-only users are not blocked, because there is always one tab stop. The visible effects are: after clicking a disabled or filler day, Tab jumps back to the old stop instead of leaving the grid; after a programmatic `.focus()`, Shift+Tab returns to the old stop.
- **Frequency:** always, in the cases listed above.
- **Workaround:** none needed for keyboard navigation; arrow keys and Tab still work from the stop.

---

## Additional Context

- **Related, separate:** arrow keys pressed while a disabled or filler cell has focus are a no-op, because the controller treats it as non-cell focus (`isNonCellFocusWithinRoot`).
- **Same defect fixed in `bds-emoji-picker`:** `onFocusin` on the grid table sets the roving stop on the focused button. See catalog row FM-EP-27 in `ai-work/testing/failure-modes/bds-emoji-picker.md`.
- **Regression:** no. This is long-standing behaviour of the shared controller.
- **Suggested direction (not implemented):** sync the roving stop on `focusin`, either in `bds-calendar-grid` (set `tabindex="0"` on the focused enabled day or picker cell) or in the shared `KeyboardController` grid navigation. The controller change is library-wide, so it needs a decision and a check of every component that uses `setGridNavigation` (for example `bds-table` and the date picker's quick-picker). Do not change `applyRovingTabindex` to set attributes on focus without checking that it also calls `.focus()`.
- **Open questions:** behaviour in WebKit and Safari.app (Safari skips buttons on Tab by default, but calendar cells are `td` elements with `tabindex`); whether the two stops in C0 matter.
- **Figma design:** not applicable.
