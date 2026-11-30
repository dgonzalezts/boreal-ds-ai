# BUG: form-field focus ring shows on mouse focus, not only keyboard focus (`--focused` modifier)

**Severity:** Low
**Priority:** P3
**Type:** UI / Accessibility
**Status:** Open (needs design decision)
**Component(s):** shared `form-field-shell` mixin (`bds-textarea`, `bds-text-field`, `bds-number-field`, `bds-tag-field`, `bds-color-picker`)
**Found during:** EOA-21149 manual QA of `bds-textarea` (TC-ACC-005)
**Introduced by:** Pre-existing in the shared form-field styles; not introduced by the `bds-textarea` PR

---

## Environment

- **Framework:** Stencil Web Components (`@telesign/boreal-web-components`)
- **Browsers:** Chromium and Playwright WebKit (both reproduce)
- **OS:** macOS
- **URL:** `http://localhost:3333/` (`pnpm dev:components`)
- **Affected file:** `packages/boreal-web-components/src/components/forms/_shared/_form-field-shell.scss` (`&--focused .__container { border-color; @include bds-focus-ring; }`)

---

## Description

The focus ring (blue border plus a 3px box-shadow) is driven by the component's `focused` state, which is set on any `focus` event. It therefore appears for mouse clicks as well as keyboard navigation. Other shared styles in the same package use `:focus-visible` for the ring (for example `_form-field-elements.scss` line 91). This is likely intentional for text inputs, so it needs a design decision before any change.

---

## Steps to Reproduce

Preconditions: run `pnpm dev:components` and open `http://localhost:3333/`.

1. In "Accessibility & Keyboard", click inside the **Keyboard navigation** textarea with the mouse.
2. Observe the blue border and shadow after a short transition.
3. Click elsewhere, then press Tab until the same field is focused.
4. Compare the two.

**Reproduction Rate:** Always (100%).

---

## Expected Behavior

To be confirmed by design. If keyboard-only: the ring shows for `:focus-visible` only, and mouse focus shows no ring (or a reduced one).

---

## Actual Behavior

Mouse focus and keyboard focus look identical, ring included.

---

## Impact

- **User Impact:** Cosmetic; no loss of functionality.
- **Frequency:** Always.
- **Workaround:** None needed.

---

## Suggested Fix (if design confirms)

- **Option A (CSS only):** keep the border colour on `--focused`, and show the shadow only for `.__control:focus-visible` (for example `&:has(.#{$prefix}__control:focus-visible) .#{$prefix}__container { @include bds-focus-ring; }`).
- **Option B (state):** set `focused` only when `textarea.matches(':focus-visible')`.

The shared mixin serves five components, so any change must be checked against all of them. Not implemented.

---

## Additional Context

- Regression: No (pre-existing).
