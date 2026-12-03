---
name: stencil-mock-doc-no-mutationobserver-and-hydrated-class
description: "Stencil mock-doc has no MutationObserver, newSpecPage never adds the hydrated class, and removing an open popover containing an unregistered custom element hangs the spec runner. Register the component or stub the behaviour."
---

# Stencil mock-doc gaps: `MutationObserver`, `hydrated`, unregistered elements

Found while testing `bds-toolbar` and the emoji picker (EOA-21589). Three mock-doc limits:

1. **No `MutationObserver`.** A component that observes attributes must stub the observer in the spec. The real behaviour is only verifiable in a browser. See `stencil-parent-hydrated-after-child-visibility-hidden.md`.
2. **`newSpecPage` never adds the `hydrated` class.** To test hydration polling (`whenComponentReady`), add `hydrated` by hand and assert the bounded frame budget. See `stencil-componentonready-lazy-loader-only.md`.
3. **A hang on removal.** Removing an open popover that contains an unregistered custom element (`bds-emoji-picker`) while open hangs the spec runner. Register the component in the spec's `components` array.

Related: `stencil-mock-doc-no-capture-phase.md` (capture and `AbortSignal`, see below) and `stencil-mock-doc-no-activeelement-focus-tracking.md`.
