# BUG: `bds-typography` info icon is exposed to assistive tech and appends a private-use glyph to the label's accessible name

**Severity:** Low
**Priority:** P3
**Type:** Accessibility
**Status:** Open
**Component(s):** `bds-typography` (consumed by `bds-textarea`, `bds-text-field` and every field using `renderFieldLabel` with `info`)
**Found during:** EOA-21149 manual QA of `bds-textarea` (TC-ACC-001)
**Introduced by:** Pre-existing in `bds-typography`; not introduced by the `bds-textarea` PR

---

## Environment

- **Framework:** Stencil Web Components (`@telesign/boreal-web-components`)
- **Browsers:** Chromium and Playwright WebKit (both reproduce)
- **OS:** macOS
- **URL:** `http://localhost:3333/` (`pnpm dev:components`)
- **Affected file:** `packages/boreal-web-components/src/components/titles-text/bds-typography/bds-typography.tsx` (info icon, `<i class="bds-typography__info-icon …" />`)

---

## Description

When a label has `tooltipText` (for example `<bds-textarea label="Delivery notes" info="…">`), `bds-typography` renders the info icon as an icon-font `<i>` with no `aria-hidden`. The icon font glyph (a private-use character, `U+E99C` in the observed build) is read as part of the label text, so the textarea's accessible name is "Delivery notes" followed by that glyph. The required indicator rendered just above it already uses `aria-hidden="true"`.

A second, related defect on the same element: the wrapper `<span class="bds-typography__info">` sets `aria-describedby={this.tooltipText}`. That attribute expects an element id, but receives the tooltip's text. It resolves to nothing. `bds-tooltip` already sets the correct `aria-describedby` on its trigger when it subscribes.

---

## Steps to Reproduce

Preconditions: run `pnpm dev:components` and open `http://localhost:3333/`.

1. Find a `bds-textarea` with an `info` attribute (for example "Delivery notes" in "Basic Rendering & Content").
2. Open DevTools, Accessibility tab, select the inner `<textarea>`, and read the computed **Name**.
3. Or run in the console:
   ```js
   const ta = document.querySelector('bds-textarea[info] textarea');
   const label = document.getElementById(ta.getAttribute('aria-labelledby'));
   [...label.textContent].map(c => c.charCodeAt(0).toString(16));
   ```
   and inspect `document.querySelector('.bds-typography__info').getAttribute('aria-describedby')`.

**Reproduction Rate:** Always (100%).

---

## Expected Behavior

- The accessible name is exactly the label text ("Delivery notes").
- The decorative icon is hidden from assistive technology (`aria-hidden="true"`).
- The `__info` span carries no `aria-describedby` with a non-id value.

---

## Actual Behavior

- The accessible name includes an icon-font private-use character.
- The icon has no `aria-hidden`.
- `.bds-typography__info` has `aria-describedby` set to the tooltip text.

---

## Impact

- **User Impact:** Screen-reader users hear a stray or unpronounceable character after every label that has an info tooltip.
- **Frequency:** Always, for every field with `info`.
- **Workaround:** None for consumers.

---

## Suggested Fix

In `bds-typography.tsx`:

```tsx
<span class="bds-typography__info">
  <i class={`bds-typography__info-icon ${ICONS.InfoCircle}`} aria-hidden="true" />
  <bds-tooltip>{this.tooltipText}</bds-tooltip>
</span>
```

Verified on a local, uncommitted change: the accessibility tree reports the exact name "Delivery notes" in Chromium and WebKit, and typography/tooltip/forms unit suites pass (2812 tests).

Tests still needed: assert `aria-hidden="true"` on `.bds-typography__info-icon` and no `aria-describedby` on `.bds-typography__info`.

---

## Additional Context

- Related: `2026-11-30-bds-tooltip-bug-001.md` (duplicate tooltip content id).
- Regression: No (pre-existing).
