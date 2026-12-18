---
name: toolbar-hidden-row-edge-divider-scroll-overflow
description: Why the bds-text-editor toolbar overflowed by 1px at 300px (hidden row-edge divider box) and the footprint-preserving asymmetric-margin fix (EOA-22749 T44)
metadata:
  type: project
---

A flush-full row in the wrapping toolbar leaves its `data-row-edge` divider (visibility hidden, margins -(g+w) both sides) at `contentRight + g .. contentRight + g + w`. Toolbar `padding-inline` equals `g`, so the hidden box ends `w` (1px) past the border box and adds to `scrollWidth` (toolbar and container). Hidden-but-laid-out boxes still count as scrollable overflow.

Fix: `[data-row-edge]` gets `margin-inline: (overlap - g) (overlap + g)`. Same margin sum so line breaking and the other rows are unchanged, and the box moves to `[prev.right, prev.right + w]`. No `overflow` clip, because that would clip focus rings. Introduced by 3612e321 (same branch).

**Why:** `scrollWidth - clientWidth` was 1 at 300/320/360 px (all browsers), and 0.34 px sub-pixel at 480 px that rounds to 0.

**How to apply:** any hidden/zero-footprint item that keeps a box must not poke past the padding edge; shift it with asymmetric margins that keep the sum. Measure with an isolated `stencil build --dev` plus Playwright over a static harness page ([[stencil-isolated-dev-build-for-stale-dev-server]]).
