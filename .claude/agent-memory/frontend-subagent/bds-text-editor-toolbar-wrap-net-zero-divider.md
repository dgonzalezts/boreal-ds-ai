---
name: bds-text-editor-toolbar-wrap-net-zero-divider
description: How the text-editor toolbar wraps between groups with flat dividers (net-zero margin trick) and how it was verified without a dev server
metadata:
  type: project
---

Flat sibling dividers in a wrapping flex row always join the previous group's line (greedy line breaking), so they end a row, never start one, if their footprint is net zero: column-gap = 2g + w, divider margin-inline = -(g + w). Then layout is independent of divider state and JS only has to set `data-row-edge` (visibility hidden) when `next.offsetTop >= previous.offsetTop + previous.offsetHeight`.

**Why:** display:none or a real footprint makes row breaks depend on the divider state (oscillation) and indents row-start groups by w + g.

**How to apply:** `helpers/toolbar-layout.ts` (ResizeObserver feature-detected, window `resize` fallback for Firefox 67/68). Slotted toolbar content needs a `__slot-group` wrapper div (the slot MutationObserver observes it, not the tools wrapper). Verification without a dev server: compile SCSS with sass (`@import` the three injectGlobalPaths files first), build a static HTML with the real class names, drive it with the package's `puppeteer` over `file://`.
