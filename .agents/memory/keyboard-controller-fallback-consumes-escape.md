---
name: keyboard-controller-fallback-consumes-escape
description: "bds-toolbar's KeyboardController fallback blurs the active element and consumes Escape. A host that needs Escape inside a toolbar must attach its own KeyboardController at capture phase."
---

# `bds-toolbar` consumes `Escape` through its fallback

`bds-toolbar`'s `KeyboardController` fallback blurs the active element and consumes `Escape`. A host component that needs `Escape` inside a toolbar (for example an editor with an open popover) never receives it when it listens in the bubble phase.

**Fix used by `bds-text-editor` (commit 10d2cc7f):** attach the host's own `KeyboardController` at **capture** phase, so the host sees `Escape` before the toolbar fallback does.

**Verify in a browser.** Mock-doc has no capture phase, so a spec cannot prove the ordering. See `stencil-mock-doc-no-capture-phase.md`.

**Related:** `bds-popover-escape-ordering-and-focus-neutral-dismissals.md` describes the popover's own Escape path.
