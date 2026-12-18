---
name: bds-text-editor-alignment-shortcuts-qa-notes
description: Harness notes for QA of bds-text-editor alignment and mark keyboard shortcuts (T31) — which playground editor has mark tools, focus pitfalls, and synthetic lowercase-key technique
metadata:
  type: project
---

Mark shortcuts (Mod-b/i/u/Shift-x/e) are only bound when the mark tool is in the editor's `toolbar` attribute. Section `#s10-1` (`#t10-1`) has `alignleft..alignjustify,hr` only, so pressing Meta+B/I/U/Shift+X/E there is a no-op. For mark regressions use `#t8-1` (marks plus code, no alignment) or `#t11-1` (bold/italic/underline/strikethrough plus alignment, no code).

**Why:** the T31 scenario step asks to check B/I/U/X in `#s10-1`, but that toolbar has no mark buttons, so the check cannot pass there.

**How to apply:** when the scenario step mixes alignment and mark shortcuts, split it across `#t10-1` (alignment) and `#t8-1` (marks). Report the split instead of marking the mark check as failed.

Harness notes:
- Light DOM. Toolbar buttons are plain `button` elements inside `#t10-1`, with `aria-keyshortcuts` as `Meta+Shift+L` etc. Query with `el.querySelectorAll('button')`. Do not walk shadow roots.
- Clicking a point after `scrollIntoView` can land on a toolbar button and not the paragraph. Recompute coordinates in the same eval, then confirm `document.activeElement` is `bds-text-editor-*-editable` before pressing keys.
- A `contenteditable=true` selector returns null when the editor is disabled or read-only, so the eval throws. That is harness noise, not an app error.
- Synthetic lowercase Shift+Meta `e` (Caps Lock case) via `dispatchEvent(new KeyboardEvent('keydown', {key:'e', keyCode:69, shiftKey, metaKey}))` centres the block in Chromium, WebKit and Firefox. It does not toggle code in the marks editor.

Related: [[bds-text-editor-value-menu-qa-harness-notes]], [[text-editor-toolbar-divider-syntax]].
