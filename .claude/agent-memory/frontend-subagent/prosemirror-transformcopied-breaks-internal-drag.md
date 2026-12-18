---
name: prosemirror-transformcopied-breaks-internal-drag
description: ProseMirror reuses the transformCopied slice as the dragged slice, so never rewrite nodes there; use a clipboardSerializer, and handleDrop for external drops
metadata:
  type: project
---

`dragstart` calls `serializeForClipboard`, whose returned `slice` (after `transformCopied`) becomes `view.dragging.slice` and is what the drop inserts. A `transformCopied` that turns chips into token text therefore corrupts an internal drag. Put clipboard-only rewriting in a `clipboardSerializer` (`new DOMSerializer({ ...nodes, field: node => ['span', token] }, marks)`; `DOMOutputSpec` here is `Element | {dom: Element} | array`, no string or Text), leave the slice alone.

`handleDrop(view, event, slice, moved)` runs for internal and external drops; `view.dragging !== null` tells them apart (return false for internal so PM moves the content). External drop: `view.posAtCoords({left: clientX, top: clientY})`, set the selection there, reuse the paste insertion.

Spec seams: mock-doc has no `document.implementation`, so `view.serializeForClipboard` throws unless a spec defines `document.implementation = { createHTMLDocument: () => document }` (delete it afterwards). The shared `stencil --watch` server can stay on an old chunk after a revert (it served a temporary mutation until the file content changed); verify in the built chunk, or use [[stencil-isolated-dev-build-for-stale-dev-server]] (also keep Playwright screenshots out of the repo root: run node with an absolute cwd).
