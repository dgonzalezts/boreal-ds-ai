# BUG-001: [Form fields] Nested `slot="helper-text"` renders an empty helper and a dangling `aria-describedby`

**Severity:** Low
**Priority:** P3
**Type:** Functional (accessibility)
**Status:** Open (deferred out of EOA-21591)
**Reporter:** Code review of `refactor/EOA-21591_helper-slot`
**Reported Date:** 2026-11-30

---

## Environment

| Property          | Value                                                        |
| ----------------- | ------------------------------------------------------------ |
| **OS**            | macOS                                                        |
| **Browser**       | Chromium (Playwright MCP)                                    |
| **Device**        | Desktop                                                      |
| **Build/Version** | Branch `refactor/EOA-21591_helper-slot`, commit `642b1634`   |
| **Environment**   | Dev (`pnpm dev:components`, Stencil 4.45.2)                  |
| **URL**           | `http://localhost:3333/` (section "Repro: disabled colour (slot vs prop) and nested slot") |

---

## Description

`hasSlotContent(el, slotName)` in `packages/boreal-web-components/src/utils/dom/elements.ts` uses `el.querySelector('[slot="<name>"]')`, which matches descendants at any depth. Slots only receive direct children, so a nested `[slot="helper-text"]` sets `hasHelperSlot` to true while nothing is slotted. The field renders an empty helper element and `aria-describedby` points at it.

**Affected:** `bds-text-field`, `bds-textarea`, `bds-tag-field`, `bds-number-field`, `bds-color-picker`, `bds-radio-group`, `bds-checkbox-group` (helper-text slot). `bds-tree-menu-item` (`children` slot) shares the util and the same false positive. The util behaviour predates EOA-21591. That PR makes it reachable from seven more components.

---

## Steps to Reproduce

**Preconditions:**

- Dev server running (`pnpm dev:components`).

**Steps:**

1. Render:
   ```html
   <bds-text-field label="Nested">
     <div><span slot="helper-text">Nested, should NOT count</span></div>
   </bds-text-field>
   ```
2. Inspect the rendered field in DevTools.
3. Read `aria-describedby` on the inner `<input>` and look up the element it references.

**Reproduction Rate:** Always

---

## Expected Behavior

- No helper element is rendered.
- `aria-describedby` is absent.

## Actual Behavior

- An empty `.bds-text-field__helper` element is rendered (`helperHasText=false`).
- `aria-describedby` points at it (`bds-text-field-<id>-helper`), so assistive tech announces an empty description.

---

## Visual Evidence

- Console output from the DOM inspection script (Playwright `evaluate`): `nested: __helper present=true helperHasText=false aria-describedby=bds-text-field-1i0otubtj-helper`.
- No screenshots were taken.

---

## Impact

- **User Impact:** Only affects incorrect markup (nested slot content). No effect on validation, values or events. Minor accessibility defect.
- **Frequency:** Only when authors nest the slotted element.
- **Workaround:** Make the slotted element a direct child. The `@slot helper-text` JSDoc will state this (see PR review comment).
- **Regression:** No. The util is unchanged by EOA-21591.

---

## Root Cause

Direct-child checks are not safe after Stencil's light-DOM slot relocation, because slotted nodes move out of the host's direct children. This is why the original code used a recursive `querySelector`. Trying `el.children` and `:scope >` broke 9 `bds-tree-menu` suites (38 tests). The cause was not investigated.

## Options Evaluated

| Option | Result |
| ------ | ------ |
| A. `querySelectorAll` filtered to nodes whose `parentElement === host` or whose Stencil `s-ol` original-location marker has the host as parent | Passed the browser repro and 388 spec suites (5,069 tests). Relies on the Stencil-internal `s-ol` property (medium risk). Prototyped and then deferred. |
| B. Snapshot direct children in `componentWillLoad` and track via a `childList` observer with a `WeakSet` | More robust against relocation. Touches 7 components. |
| C. Check the rendered helper in `componentDidRender` | Not viable. Circular, and adds extra renders. |
| D. CSS `:empty` | Not viable. Does not fix `aria-describedby`, and `:empty` does not match an element containing a slot. |
| E. Document as unsupported | Interim measure only. |

Prototype for option A:

```ts
type RelocatedNode = Element & { 's-ol'?: Node };

function isDirectSlotChild(host: HTMLElement, node: Element): boolean {
  if (node.parentElement === host) return true;
  const originalLocation = (node as RelocatedNode)['s-ol'];
  return originalLocation !== undefined && originalLocation.parentNode === host;
}
```

---

## Acceptance Criteria

- A nested `[slot="helper-text"]` renders no helper element and no `aria-describedby`.
- Direct-child slots still work, including content added or removed after mount and after an error swap.
- `bds-tree-menu-item` specs pass unchanged.
- New unit spec at `src/utils/dom/__test__/elements.spec.ts` covers: direct child, nested child, relocated node with `s-ol` pointing at the host, relocated node pointing at another host, default-slot cases, and a native `append()` of late content.
- Update `.agents/memory/stencil-non-shadow-slot-relocation-timing.md`, which says named-slot `querySelector` is unaffected by relocation.

---

## Additional Context

- **Related PR:** EOA-21591 (`refactor/EOA-21591_helper-slot`).
- **Related finding:** the slot footer shows danger-coloured text for disabled fields in an error state (`renderFieldParts.tsx`). Fixed separately in the same branch.
- **Repro:** temporary sections in `packages/boreal-web-components/src/index.html` on the branch. Must not be merged.
- **Review report:** `ai-work/reviews/2026-11-30-commit-642b1634-head-review.md`.
