---
name: bds-text-editor-pure-format-and-tool-specs
description: How the pure tool/format specs of bds-text-editor are built (vnode inspection, host doubles, table helpers) and the whatsapp round-trip behaviours they pin or leave open
metadata:
  type: reference
---

Pure specs live in `tools/__test__/` and `formats/__test__/` (registry, toolbar-state, marks, text, whatsapp, index). No `newSpecPage`; ~1,400 tests run in about 1.5 s.

- **Inspect a tool's `render()` without mounting:** the returned vnode exposes `$tag$`, `$attrs$`, `$children$`, `$text$`, `$key$` in the Stencil jest env (`aria-pressed`, `aria-keyshortcuts`, `onBdsClick`, hover/focus handlers). Platform branches follow `jest.spyOn(navigator, 'platform', 'get')`.
- **Tooltip handlers without a registered `bds-button`:** a plain `document.createElement('div')` host satisfies `instanceof HTMLElement` (custom-element tags do not); append a `bds-tooltip` element and `Object.assign` jest mocks for `anchorTo` / `showTooltip` / `hideTooltip`.
- **Drive the toggle command through `render().$attrs$.onBdsClick`** with a `runCommand` that calls `command(state, tr => next = next.apply(tr))`; no keymap or view needed. The `markToggle` meta and the announcer plugin (`appendTransaction`) are then testable with a bare `EditorState` that carries `tool.plugins(...)`.
- **Build docs with `mark.create().addToSet(set)`**, not `schema.text(t, [bold, code])`: only `addToSet` honours `excludes`. `Fragment.fromArray` merges adjacent same-mark text nodes, so `['a'], [' ']` is one node.
- **Prettier explodes nested tuple tables** (one element per line), so patch table rows with exact multi-line strings, never single-line regexes.
- **whatsapp behaviours verified by probe (2026-12-10):** emoji and any astral character count as punctuation (boundary) because the class includes `\uD800-\uDFFF`; `$`, `£`, `¥` are boundaries but `€` is a word character (`*a*€` stays literal); a field chip is a word character at both boundaries; adjacent same-marker pairs merge (`*a**b*` to `*ab*`); `*a `b` c*` re-serialises as `*a* `b` *c*`.
- **Open findings (not pinned, need a ruling):** (1) `~_a_ b~` serialises to `_~a~_~ b~`, whose `~ b~` has an opener followed by a space and reads back as literal text (strike lost); (2) a bold word directly before a chip (`*a*{{1}}`) reloads as literal text, and `*a*{{1}}*b*` reloads as one bold span with literal inner asterisks; (3) `serialize(parse(x))` is not a fixed point for about 0.01% of marker-dense inputs (31 of 335,923 strings over `* _ ~ \` a space` up to length 7, e.g. `~*~~a*~` -> `~*a*~` -> `*~a~*`); it always settles on the second pass.
- **Source mutation by script is blocked by the auto-mode classifier** even with a byte-exact `git checkout` restore; leave mutation probing to the Stryker task.
