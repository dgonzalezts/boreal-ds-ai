---
name: keyboardcontroller-attach-to-grid-not-host-with-nested-input
description: KeyboardController preventDefaults every registered key at its root, so a composite with a text input must attach setGridNavigation to the grid element (re-attach per render), not the host
metadata:
  type: project
---

`KeyboardController` registers arrows/Home/End with `preventDefault: true` on whatever element it is attached to, and `isNonCellFocusWithinRoot` only no-ops the move, not the preventDefault. Attached to a host that contains a `bds-search-bar` input, it would eat caret movement in the input.

**How to apply:** in `bds-emoji-picker` the controller is attached to the `role="grid"` element (ref) and re-attached in `componentDidRender` (new buttons need a fresh `initGridRovingTabindex`), detached when the grid is gone or on disconnect. Omitting `onActivate` registers no Enter/Space binding, so the native button click is the single activation path.
