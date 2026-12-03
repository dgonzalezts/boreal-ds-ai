---
name: stencil-parent-hydrated-after-child-visibility-hidden
description: "A Stencil parent's hydrated class lands after its children's componentDidLoad, and unhydrated hosts are visibility:hidden, inherited by descendants. One-shot init in a child's componentDidLoad drops every item. Re-sync with a MutationObserver."
---

# Parent `hydrated` lands after children load, and `visibility:hidden` is inherited

**Mechanism.** A Stencil host is `visibility: hidden` until it gets the `hydrated` class. The parent's class lands after its children's `componentDidLoad`. A child that reads `getComputedStyle(el).visibility` in `componentDidLoad` therefore sees the inherited `hidden` from an ancestor that is not hydrated yet.

**Symptom (EOA-21589, commit 2cf1506d).** `bds-toolbar` resolved its items once in `componentDidLoad`. Its filter dropped any item with a `visibility: hidden` ancestor. Inside `bds-text-editor`, `bds-card-header`, `bds-collapse-header` and `bds-dialog` no item got a roving `tabindex`, so every tool was a Tab stop.

**Fix shape:**

- Treat `visibility: hidden` as hiding only when it is set inside the toolbar itself.
- Add a `MutationObserver` that re-syncs on `disabled`, `hidden`, `aria-hidden`, `style` and `class`.
- Never observe `tabindex`, because the roving logic writes it.
- Never call `focus()` from the observer.

**Lesson:** one-shot initialisation in a child's `componentDidLoad` misses dynamic content and inherited hidden state. Mock-doc cannot model this and has no `MutationObserver`; see `stencil-mock-doc-no-mutationobserver-and-hydrated-class.md`.

Related: `roving-tabindex-demotes-only-provided-items.md` covers the same invariant (exactly one tabbable stop) for grids.
