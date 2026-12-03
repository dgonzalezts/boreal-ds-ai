---
name: stencil-componentonready-lazy-loader-only
description: "componentOnReady() exists only in the lazy loader build, not in dist-custom-elements (React/Vue wrappers). Calling it there throws TypeError and void-ed promises hide the failure. Use a guarded whenComponentReady helper."
---

# `componentOnReady()` is missing in the `dist-custom-elements` build

`componentOnReady()` is a method the Stencil **lazy loader** build adds to each host element. The `dist-custom-elements` output, which the React and Vue wrappers consume, does not add it. A component that calls `el.componentOnReady()` therefore works in the browser demo and in unit specs but throws `TypeError: ... is not a function` inside a framework wrapper.

**Evidence (EOA-21589, commit 0bcc5779):** `bds-emoji-picker.setFocus()` awaited `componentOnReady()` six times. In the wrappers each call threw. `bds-text-editor` called `void element.setFocus()`, which swallowed the rejection, so focus never moved into the picker and `Esc` landed on the Emoji button.

**Why specs miss it:** `newSpecPage` provides the method, so every unit test passes.

**Fix:** use the guarded helper `whenComponentReady(el)` in `bds-emoji-picker/helpers/componentReady.ts`:

- If `typeof el.componentOnReady === 'function'`, await it.
- Otherwise poll `requestAnimationFrame` for the Stencil `hydrated` class, bounded at 60 frames, and resolve when the budget runs out.

**Avoid the trap:**

- Do not call a lazy-only API directly in component code. The same rule applies to any other method that exists only in the lazy build.
- Do not `void` an async call whose rejection would be dropped silently. Await it, or catch it and log through the component's logger.
- Test the guard by stubbing `componentOnReady` to `undefined` in a spec.

See the guideline section "Lazy-loader-only Stencil APIs" in `ai-docs/guidelines/stencil-best-practices.md`.
