# Boreal DS — Code Review Report

**Generated:** 2026-12-18T09:57:11  
**Base ref:** `origin/release/current`  
**Repository:** `.`  
**Validated by:** Manual review (main agent). Specialist validation was attempted in parallel with `frontend-subagent`, `testing-subagent`, and `documentation-subagent`, but all three failed with `You have exceeded your monthly quota`; no subagent findings were produced.

## Affected Packages

- **boreal-docs (Storybook)** — checklist section(s): D
- **boreal-web-components (Stencil)** — checklist section(s): A

## Automated Findings

- 🔴 **[bool-prop-prefix]** @Prop() name starts with `showR` — boolean props must not carry an `is`/`has`/`show` prefix. Use a plain adjective matching native HTML style (e.g. `hasClear` → `clearable`, `isDisabled` → `disabled`). `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/bds-list-group-item.tsx:30`
- 🔴 **[bool-prop-prefix]** @Prop() name starts with `showA` — boolean props must not carry an `is`/`has`/`show` prefix. Use a plain adjective matching native HTML style (e.g. `hasClear` → `clearable`, `isDisabled` → `disabled`). `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx:60`
- 🔵 **[missing-changeset]** No changeset or CHANGELOG entry detected for package-level changes.

## Review Checklist

### Universal

- ✅ Change has a clear purpose with minimal unrelated edits
- ✅ No `any` usage without justification
- ✅ Error paths and invalid inputs handled explicitly
- ✅ New logic is covered by tests
- ✅ Tests use `waitForChanges()` before DOM assertions
- ❌ Storybook/MDX/README updated when behavior or APIs change
  - **Rule:** Docs updated — Storybook/MDX/README updates exist when behavior or APIs change, and changelog/release note impact is noted when the change is consumer-facing (`ai-docs/guidelines/code-review-checklist.md` §1 "Documentation and Developer Experience").
  - **Antipattern / source:** The failure comes from the automated `missing-changeset` signal (mapped by `RULE_TO_CHECKLIST` to `docs-updated`), not from a missing docs change. MDX (`bds-list-group.mdx`) and stories (`bds-list-group.stories.ts`) were added in this PR. This repo records release notes through `release-it` conventional-commit changelogs (`CONTRIBUTING.md:73`), not `.changeset` files, so the changeset signal is a false positive; genuine residual documentation gaps are listed in Consolidated Findings.
- ✅ Public APIs, events, and props follow naming conventions
- ✅ Self-referencing `{ ...x, ... }` spreads guard against no-op reassignment (reference stability)
- ✅ Event handlers guard against redundant re-invocation of the same imperative action

### A — Stencil (boreal-web-components)

- ✅ Every @Prop() has `readonly` and an adjacent JSDoc block
- ✅ Native form attrs (`disabled`, `checked`, `value`) use `@State()` mirror, not `mutable: true`
- ✅ `validatePropValue` + `componentWillLoad()` + `@Watch()` for enum-like props
- ✅ Custom events use the `bds{Action}` prefix pattern (e.g. `bdsClose`, not `bdsBannerClose`)
- ✅ Event names do not reuse native DOM events
- ✅ @AttachInternals() is on the class body, not in a mixin
- ✅ `checkValidity()` and `reportValidity()` exposed via @Method()
- ✅ Only ElementInternals.setValidity() manages validity
- ✅ `formResetCallback` and `formStateRestoreCallback` call updateValidity()
- ✅ JSDoc changes preserve custom-elements.json generation accuracy
- ❌ Boolean @Prop() names use no `is`/`has`/`show` prefix
  - **Rule:** Boolean prop naming — no `is`, `has`, or `show` prefix; use descriptive adjectives matching native HTML (`closable` not `showClose`; `header` not `hasHeader`; `error` not `isError`) (`ai-docs/guidelines/code-review-checklist.md` §2 A "Component and Prop Discipline").
  - **Antipattern:** "Boolean `@Prop()` name with `is`/`has`/`show` prefix: `@Prop() readonly isDisabled` should be `disabled`; `hasClear` should be `clearable`; `showClose` should be `closable`. Props must match native HTML attribute style — single adjectives without a verb prefix. Rule: `bool-prop-prefix`." (`common_antipatterns.md` §FACE). Affected automated findings: `showReorder` (`bds-list-group-item.tsx:30`) and `showAdd` (`bds-list-group.tsx:60`); see Blocking - Frontend.
- ✅ Props declared on component class, not inside mixin factory
- ✅ No no-op constructor in mixin factory (use ESLint override instead)
- ✅ ARIA attribute names passed to `setAttribute` are kebab-case
- ✅ No dead `declare global` Popover API blocks (redundant since TS 5.2)
- ✅ Interface files named `IComponent.ts`, not `IBdsComponent.ts`
- ✅ Getter accessors carry no redundant `get` prefix
- ✅ No unused `@State()`/non-`reflect` `@Prop()` fields

### D — Docs (Storybook)

- ✅ Component behavior changes reflected in stories and MDX
- ✅ Storybook aliasing intact for @telesign/boreal-web-components/css/*
- ✅ Uses `dotenv --` and `--storybook-build-dir`

## Memory-Guided Review

Checked `.agents/memory/MEMORY.md` and the relevant topic files for patterns the static script cannot detect.

### `mouseleave` handlers — No issues found

Neither component registers a `mouseleave` handler or implements floating stay-on-hover logic (`mouseleave-relatedtarget-vs-target.md`).

### Enum-like props — No issues found

Both components expose only boolean, string, and number props; there is no string-union/enum-like prop requiring the const-object + `validatePropValue` + `componentWillLoad()` + `@Watch()` pattern (`component-enum-prop-const-object-pattern.md`).

### FACE `disabled` — No issues found

Neither component is form-associated (`formAssociated` / `@AttachInternals()` absent), so no `isDisabled` state mirror or `formDisabledCallback` is needed (`stencil-best-practices.md` § FACE Components).

### Form controls — No issues found

`bds-list-group` is not an `IFormControl<T>` and does not claim FACE validity or form submission ownership (`stencil-best-practices.md` § `IFormControl<T>` Interface Layering).

### Light DOM / SCSS scoping — No issues found

No `shadow: true`, no `::part()`; every selector in both `bds-list-group.scss` and `bds-list-group-item.scss` is nested under its `bds-*` root block. Colors, spacing, and radii use `$boreal-*` tokens; only border/outline widths and `0.4` opacity are literals (`stencil-light-dom-unscoped-selector-leak.md`).

### Event naming semantics — No issues found

`bdsAdd`, `bdsReorder`, and `bdsRemove` follow `bds{Action}` with no component noun in the middle. `bdsReorderGrab` is a parent-child coordination event matching the existing `bds-tab` precedent (`@Event({ bubbles: true, composed: false }) bdsTabClick`); explicit `bubbles: true` is permitted for `@Listen()` coordination (`development-standards.md` § Event Options; ADR 0003). `composed: false` is redundant but harmless.

### Roving tabindex / disabled items — ISSUE FOUND

`_syncTabindex()` demotes from the full rendered item list (not the filtered navigation list), so initial disabled items and group-disabled state satisfy the one-tab-stop invariant from `roving-tabindex-demotes-only-provided-items.md`. However, a **runtime change** of an item's `disabled` prop never triggers `_syncTabindex()`: the parent only watches its own `disabled` (`bds-list-group.tsx:99-102`), the `MutationObserver` filters attributes to `['slot']` (`bds-list-group.tsx:182`), and `bds-list-group-item`'s `disabled` is `reflect: true` (`bds-list-group-item.tsx:33`). An item holding the active stop stays `tabindex="0"` after being disabled at runtime — a stale roving stop on a disabled item.

### Drag-and-drop child event churn — ISSUE FOUND

`bds-list-group-item` items contain nested interactive children (drag handle icon, slotted buttons, selects). During drag, `--dragging` (`bds-list-group-item.scss:57-59`) only changes opacity; no `pointer-events: none` is applied to descendants for the `dragstart`/`dragend` pair as prescribed by `native-drag-drop-child-element-event-churn.md`. This is the known Windows dragenter/dragleave churn and cursor-flicker class for nested children inside drag sources/targets.

### Slot content timing / late-arriving slots — ISSUE FOUND

Initial `hasSlotContent(el, 'actions')` detection is safe for named slots in `componentWillRender()` (`stencil-non-shadow-slot-relocation-timing.md`), and the parent's `options` slot is covered by the `MutationObserver` (`childList` + `slot` attribute). However, `bds-list-group-item` stores `hasActionsSlot` in a plain non-reactive field and never listens for `slotchange` (`bds-list-group-item.tsx:27,82-84,120-124`), unlike existing components (`bds-card`, `bds-button`, `bds-radio-group`, `bds-checkbox-group`). Actions content added or removed after the item has rendered cannot toggle the conditional `<slot name="actions">` wrapper (`stencil-conditional-slot-target-orphans-parent-content.md`).

### `KeyboardController` / Escape fallback — No issues found

While grabbed, `Escape` has an explicit binding (`bds-list-group.tsx:263`), so the controller's fallback blur does not intercept it; when not grabbed, the fallback blur is the library-wide default (`keyboard-controller-fallback-consumes-escape.md`). The handle calls `e.stopPropagation()` before emitting `bdsReorderGrab`, so the newly re-attached controller listener on the group does not receive the initial Space/Enter keydown during grab or drop (`KeyboardController` binding overwrite order verified in source and tests).

### Keyboard-triggered focus move / lazy child timing — No issues found

Keyboard reorder does not open related UI or move focus into newly-mounted UI synchronously (`keyboard-triggered-focus-move-double-activation.md`). Parent initial `_syncTabindex()` may run before lazy item internals render, but the subtree `MutationObserver` re-syncs once the child's handle DOM appears (`stencil-parent-componentdidrender-before-lazy-child-render.md`), and no work is mounted into child internals.

### Typography group labels / shared field helpers — No issues found

Group label and helper/error text render through the shared `renderFieldLabel` / `deriveFieldRenderState` / `renderFieldFooter` helpers, producing `bds-typography` label and helper variants; `aria-labelledby` matches the label id and `aria-describedby` matches the rendered helper/error element id (`component-bds-typography-group-labels.md`). `htmlFor: this._id` is passed but `bds-typography` only maps `htmlFor` when `element="label"`; the default label variant renders a `<p>`, so no dangling `for` attribute is emitted.

### Drag/drop test helper — No issues found

Specs use the shared `createDragEvent` / `createDragDataTransferMock` helpers from `@/utils` rather than hand-rolling `DragEvent` / `DataTransfer`, matching `stencil-mock-doc-no-dragevent-datatransfer.md`.

**Memory topic files consulted:**

- `.agents/memory/MEMORY.md`
- `.agents/memory/mouseleave-relatedtarget-vs-target.md`
- `.agents/memory/component-enum-prop-const-object-pattern.md`
- `.agents/memory/stencil-light-dom-unscoped-selector-leak.md`
- `.agents/memory/roving-tabindex-demotes-only-provided-items.md`
- `.agents/memory/native-drag-drop-child-element-event-churn.md`
- `.agents/memory/stencil-non-shadow-slot-relocation-timing.md`
- `.agents/memory/stencil-conditional-slot-target-orphans-parent-content.md`
- `.agents/memory/keyboard-controller-fallback-consumes-escape.md`
- `.agents/memory/keyboard-triggered-focus-move-double-activation.md`
- `.agents/memory/stencil-parent-componentdidrender-before-lazy-child-render.md`
- `.agents/memory/component-bds-typography-group-labels.md`
- `.agents/memory/stencil-mock-doc-no-dragevent-datatransfer.md`

---

## Consolidated Findings

### 🔴 Blocking - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/bds-list-group-item.tsx` | 30 | **Boolean prop uses a `show` prefix** — `showReorder` violates `bool-prop-prefix` (rule severity: error). (automated) | Rename to a plain descriptive boolean such as `reorder` (matches `bds-card-header` / `bds-tab` convention) and update docs, stories, examples, and tests. | This boolean prop uses a `show` prefix, which goes against our boolean prop naming convention — can it be renamed to a plain adjective? |
| 2 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx` | 60 | **Boolean prop uses a `show` prefix** — `showAdd` violates `bool-prop-prefix` (rule severity: error). (automated) | Rename to a plain descriptive boolean (e.g. `addable` or an adjective-style name agreed with API design) and update docs, stories, examples, and tests. | This boolean prop uses a `show` prefix, which goes against our boolean prop naming convention — can it be renamed to a plain adjective? |

### 🟡 Should Fix - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/bds-list-group-item.tsx` | 27, 82-84, 120-124 | **Actions slot detection is non-reactive and has no `slotchange` handling** — `hasActionsSlot` is a plain field computed only in `componentWillRender()`, so actions slot content added or removed after render does not toggle the conditional actions wrapper. Other components (`bds-card`, `bds-button`, `bds-radio-group`, `bds-checkbox-group`) listen for `slotchange`. (manual, memory) | Add a `slotchange` handler on the `actions` slot (writing to `@State()` with the required microtask deferral) or observe slot mutations, or document initial-only slot support. | If actions slot content is added or removed after the item has rendered, does the actions area update? |
| 2 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/bds-list-group-item.tsx` | 33, 46-55, 88-125 | **Disabled state leaves slotted interactive controls keyboard-reachable** — group and item disabled states rely on `pointer-events: none` (`bds-list-group.scss:82-85`, `bds-list-group-item.scss:46-55`) plus host `aria-disabled`; slotted buttons, inputs, and selects inside the item or `options` slot can still be focused and activated with the keyboard, contradicting the JSDoc "it cannot be focused". (manual) | Manage focusability of slotted interactive descendants when disabled (feature-detected, respecting the browser floor) or clearly document consumer responsibility; add tests for slotted controls in disabled state. | When the group or an item is disabled, slotted buttons and inputs inside it can still be reached and activated with the keyboard — is that intended? |
| 3 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/bds-list-group-item.tsx` | 57-71, 99-100 | **Nested drag-source children can trigger drag churn** — the drag source/target item contains nested interactive children and `--dragging` (`bds-list-group-item.scss:57-59`) does not apply `pointer-events: none` to descendants during drag; this is the Windows dragenter/dragleave cursor-flicker class documented in memory. (manual, memory) | Apply `pointer-events: none` (and optionally `user-select: none`) to all descendants while a drag is active, toggled strictly from the `dragstart`/`dragend` pair; add a `dragleave` `relatedTarget` containment guard if dragenter/leave handlers are added. | Dragging over nested buttons or selects inside a row can make the drag cursor flicker on Windows — should descendants ignore pointer events while dragging? |
| 4 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx` | 99-102, 182, 222-230 | **Runtime item `disabled` changes can leave a stale roving stop** — the parent only watches its own `disabled`, and the observer's `attributeFilter` is limited to `slot`, so an item that holds `tabindex="0"` keeps it after `disabled` is set at runtime; violates the one-tab-stop-and-never-on-disabled invariant. (manual, memory) | Re-sync tabindex when an item becomes disabled or enabled (e.g. observe item `disabled` attribute mutations, listen for a change signal from the item, or add watchers), and add a regression test. | When an item's `disabled` prop changes after render, can it remain a keyboard tab stop? |
| 5 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx` | 185-195 | **Keyboard listeners are only attached in `componentDidLoad()`** — `disconnectedCallback()` removes `guardKeys` and detaches `_keyboard`, but reconnecting/moving the element does not re-run `componentDidLoad()`, so keyboard navigation and reorder stop working after disconnect/reconnect; `_grabState` is also left set on disconnect. (manual) | Attach listeners/controller in `connectedCallback()` (or re-attach on reconnect) and clear `_grabState` in `disconnectedCallback()`; add a disconnect/reconnect test. | If the element is moved in the DOM or reconnected, does keyboard navigation still work afterwards? |

### 🟡 Should Fix - Documentation

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `apps/boreal-docs/src/stories/forms/bds-list-group/bds-list-group.mdx` | 249-251 | **`bds-list-group-item` props are not documented in the Properties table** — `<ArgTypes of={BdsListGroupStories} />` exposes only group props; `value`, `disabled`, and `show-reorder` are mentioned only in prose/controls (acknowledged as a known design gap in the test plan). (manual) | Add an item-level property reference table (or item ArgTypes section) covering `value`, `disabled`, and `show-reorder`, plus their defaults and behavior. | The Properties section covers only `bds-list-group` — can we also document `bds-list-group-item` props like `value`, `disabled` and `show-reorder`? |

### 🟡 Should Fix - Testing

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/__test__/bds-list-group-item.events.spec.ts` | 160-169 | **Disabled dragstart test does not assert the event was prevented** — the test constructs `event` but only checks the dragging class; it would pass even if `preventDefault()` were never called. (manual) | Assert `event.defaultPrevented === true` and verify the dragging class stays absent. | The disabled dragstart test does not assert that the event was actually prevented — can it verify `defaultPrevented`? |
| 2 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group-item/__test__/bds-list-group-item.slots.spec.ts` | 18-42 | **Item slot tests never assert the actions wrapper** — "should render named slot actions content when provided" only checks the slotted button exists in the DOM, not that `.bds-list-group-item__actions` is rendered/conditional. (manual) | Assert the wrapper exists when actions are present and is absent when removed, including after dynamic slot changes. | The slot tests only check the slotted elements exist in the DOM, not that the actions wrapper renders — can we assert the wrapper and its conditional removal? |
| 3 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.basics.spec.ts` | 111-117 | **`as any` private field access in test** — `(instance as any)._keyboard = ...` violates the no-`any` rule and couples the test to a private field; it also only covers `_keyboard.detach`, not observer/listener cleanup. (manual) | Test disconnect/reconnect through public DOM behavior or use a typed test double without `any`; cover observer disconnect and listener removal. | This test casts the instance to `any` to access a private field — can we avoid the `as any` and test the behavior through the public API? |
| 4 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.events.spec.ts` | 60-108 | **Upward drag-drop branch is untested** — drag/drop specs only move an item from before the target (`sourceIdx < targetIdx`); the `sourceIdx > targetIdx` path (`target.before(source)`) is never exercised. (manual) | Add a test dropping an item below onto an earlier item and assert the order and `bdsReorder` payload. | Drag/drop tests only cover moving an item down the list — can we also cover dropping an item onto an earlier item? |
| 5 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.keyboard.spec.ts` | 97-113 | **Guard-key tests only cover Delete inside a plain input** — no test verifies ArrowUp/ArrowDown/Home/End suppression inside slotted inputs or `bds-select` (`WithSelectItems` is the P1 risk case in the test plan). (manual) | Add tests dispatching arrow and delete keys on slotted input/select elements and asserting no list navigation, no `bdsRemove`, and internal key handling intact. | Guard-key behavior is only tested for Delete inside a plain input — can we also cover arrow navigation keys inside slotted selects and inputs? |
| 6 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.keyboard.spec.ts` | 116-157 | **Roving navigation behavior is untested** — tests cover initial tabindex, disabled skip, and Delete, but not ArrowUp/ArrowDown/Home/End focus movement or the no-wrap boundary (P0 TC-FUNC-015 / TC-ACC-007). (manual) | Add activated-key tests using a mocked active element/focus tracking to assert focus moves between items, Home/End jump, and ArrowDown on last item does not wrap. | Do we have coverage for Arrow/Home/End roving focus movement, not just the initial tabindex values? |
| 7 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.methods.spec.ts` | 13-89 | **`removeItem()` tests do not assert roving tabindex after removal** — only item count and counter text are checked; the P0 TC-FUNC-010 step 4 requirement that one remaining item keeps `tabindex="0"` is uncovered. (manual) | Add a test that removes the item holding `tabindex="0"` and asserts exactly one remaining item has `tabindex="0"` and others have `-1`. | After `removeItem()`, is there a test that one remaining item still has the roving tab stop? |
| 8 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/__test__/bds-list-group.slots.spec.ts` | 34-45 | **Options slot test does not verify header placement or conditional rendering** — it only checks the `slot="options"` button exists in the DOM, not that `.bds-list-group__header-buttons` renders or that header/options state toggles when slot content is added/removed. (manual) | Assert the header actions wrapper and conditional header behavior, including slot-content add/remove updates. | The options slot test only checks that the slotted element exists — can it assert the header actions wrapper and conditional rendering? |

### 🟢 Nice to Have - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.scss` | 64-71 | **Dead `&__more` SCSS block** — no render branch, story, or test uses `.bds-list-group__more`. (manual) | Remove the unused block. | There is a `.bds-list-group__more` style block that does not appear to be used — can it be removed? |
| 2 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx` | 118, 197, 210, 221 | **Inline implementation comments** — violates the repo rule "No inline comments"; these explain why rather than acting as section dividers. (manual) | Remove them or convert the important rationale to JSDoc on the relevant public API or internal documentation; note `development-standards.md` permits section comments in >150-line components. | There are several inline comments in the component implementation — can they be removed or moved into JSDoc? |
| 3 | `packages/boreal-web-components/src/components/forms/bds-list-group/bds-list-group/bds-list-group.tsx` | 182 | **Broad `MutationObserver` scope** — observing `childList` + `subtree: true` means any DOM mutation inside item content (e.g. opening a select menu, updating a badge) triggers `_syncItems()` and `_syncTabindex()`, rewriting tabindex attributes on all items. (manual) | Narrow the observer to direct item children and slot attributes, or coalesce/guard no-op syncs. | The MutationObserver watches every child mutation under the group — could item content changes trigger unnecessary tabindex re-syncs? |
| 4 | `packages/boreal-web-components/src/index.html` | 15-658 | **643 lines of playground demo added** — dev playground markup with hard-coded colors is unrelated to production component behavior and bloats the PR diff. (manual) | Trim to the minimal list-group playground or move demo markup to a less noisy location. | This adds about 650 lines of playground markup to `src/index.html` — is all of it needed in this PR? |
| 5 | `packages/boreal-web-components/src/utils/constants/common/Aria.ts` | 18 | **Unused new constant `ARIA_LABELS.MoreOptions`** — added by this PR but never referenced anywhere in the repo. (manual) | Remove it or use it where intended. | The new `MoreOptions` ARIA label does not appear to be used anywhere — can it be removed? |
| 6 | `packages/boreal-web-components/src/utils/constants/common/Icons.ts` | 52 | **Unused new constant `ICONS.ThreeDotsVertical`** — added by this PR and not referenced from component source (stories use raw CSS class strings). (manual) | Remove it or use it where intended. | The new `ThreeDotsVertical` icon constant does not appear to be used anywhere — can it be removed? |

### 🟢 Nice to Have - Documentation

| # | File | Line(s) | Issue | Fix | PR comment |
| --- | --- | --- | --- | --- | --- |
| 1 | `apps/boreal-docs/src/stories/forms/bds-list-group/bds-list-group.mdx` | 180-190, 249-251 | **Behavior gaps not documented** — docs do not state that `error` styling/message is suppressed when `disabled` is true, nor that `add-label` falls back to an internal "Add" label when empty (both noted as known gaps in the test plan). (manual) | Add short notes to the States/Properties sections (or a Known behavior callout) covering the combined error+disabled state and the default accessible label. | The docs do not mention that `error` is suppressed when `disabled` is true or what label the add button uses by default — can we document both? |

### ℹ️ Out of Scope

| # | File | Line(s) | Issue |
| --- | --- | --- | --- |
| 1 | `packages/boreal-web-components/src/components/navigation/bds-breadcrumb/bds-breadcrumb-item/bds-breadcrumb-item.tsx` | 44 | Pre-existing `showCollapse` boolean prop also uses a `show` prefix; unrelated component not modified by this PR. |
| 2 | `packages/boreal-web-components/src/utils/dom/elements.ts` | 11-14 | Pre-existing `hasSlotContent(el, slotName)` named-slot lookup uses a broad `querySelector` and can match nested `[slot]` descendants rather than only authored direct children (noted in memory); utility unchanged by this PR. |

### ✅ Confirmed Correct

| Aspect | Assessment |
| --- | --- |
| Component API naming (events/method) | `bdsAdd`, `bdsReorder`, `bdsRemove`, and `removeItem()` follow conventions; no native DOM event collisions. |
| Light DOM and SCSS scoping | No shadow DOM or `::part()`; both component stylesheets nest all selectors under their root blocks and use `$boreal-*` tokens for colors, spacing, and radii. |
| ARIA wiring | `role="group"` → `role="list"` → `role="listitem"`; `aria-labelledby` matches label id; `aria-describedby` matches rendered helper/error id; `aria-disabled` on host/item; live region has `aria-live="assertive"` and `aria-atomic="true"`. |
| Keyboard reorder flow | Space/Enter grab and drop, ArrowUp/ArrowDown move, Escape cancel/restore; `_release` restores via snapshot neighbors and emits `bdsReorder` only when order changed; `stopPropagation()` prevents double-handling. |
| Guard keys | ArrowUp/ArrowDown/Home/End/Delete/Backspace inside slotted content are stopped with `stopImmediatePropagation()` before the controller listener; Delete/Backspace in a plain input verified by test. |
| Initial roving tabindex | Exactly one tab stop; reorderable items use the drag handle, non-reorderable use the item host; disabled items and disabled group are skipped and all targets demoted to `-1`. |
| Drag-and-drop index math | Both `sourceIdx < targetIdx` (`target.after(source)`) and `sourceIdx > targetIdx` (`target.before(source)`) compute the emitted `order` correctly; drop on self ignored. |
| `removeItem()` behavior | Removes by value string, by element reference, ignores nonexistent/foreign elements, and updates count/counter. |
| Test and lint baseline | Full `boreal-web-components` spec suite passed (435 suites, 7096 tests) and ESLint on `bds-list-group` exited 0. |

---

## Core Utility Regression Analysis

The PR adds entries to shared constants `Aria.ts` and `Icons.ts`; no other shared utility files were modified.

| Change | Used by Component? | Used by Others? | Regression Risk |
| --- | --- | --- | --- |
| `ARIA_LABELS.Add` (`Aria.ts:17`) | ✅ Yes (`bds-list-group` add button fallback) | ❌ No | ✅ Safe (additive) |
| `ARIA_LABELS.ItemGrabbed`, `ItemDropped`, `ItemMoved`, `ReorderItem`, `DropItem`, `ReorderCancelled` (`Aria.ts:19-24`) | ✅ Yes (`bds-list-group` / `bds-list-group-item`) | ❌ No | ✅ Safe (additive) |
| `ARIA_LABELS.MoreOptions` (`Aria.ts:18`) | ❌ No | ❌ No | ⚠️ Unused (dead code) |
| `ICONS.Plus`, `ICONS.SixDots` (`Icons.ts:50-51`) | ✅ Yes (`bds-list-group` / `bds-list-group-item`) | ❌ No | ✅ Safe (additive) |
| `ICONS.ThreeDotsVertical` (`Icons.ts:52`) | ❌ No | ❌ No | ⚠️ Unused (dead code) |

**Recommendations:** remove the two unused constants (or consume them where intended); the rest are additive and backward-compatible. No utility unit tests exist for `Aria.ts`/`Icons.ts`, which is acceptable for constant maps (existing pattern).

## Test Suite Assessment

- **Specialist testing validation:** not completed — `testing-subagent` failed with monthly quota exceeded.
- **Automated run (main agent):** full `boreal-web-components` spec suite executed, including all list-group specs: **435 suites passed, 7096 tests passed** (70.48s). ESLint on `src/components/forms/bds-list-group` passed (exit 0).
- **Coverage/mutation score:** not measured in this pass (testing-subagent quota failure).
- **Coverage gaps:** no roving Arrow/Home/End behavior tests, no guard-key coverage for arrows inside slotted selects, no tabindex assertion after `removeItem()`, upward drag-drop branch untested, weak disabled dragstart assertion, weak slot wrapper assertions, and `as any` private access in a test — see Should Fix - Testing.

---

## Overall Assessment

**Not ready to merge.** 23 actionable findings.

### Blocking (must fix before merge)

1. `bds-list-group-item.tsx:30` — `showReorder` boolean prop uses a `show` prefix (`bool-prop-prefix` error).
2. `bds-list-group.tsx:60` — `showAdd` boolean prop uses a `show` prefix (`bool-prop-prefix` error).

### Should Fix (quality)

- **Frontend:** actions slot has no `slotchange`/reactive detection; disabled state leaves slotted controls keyboard-reachable; nested drag children lack drag-time `pointer-events: none`; runtime item `disabled` changes leave a stale roving tab stop; keyboard listeners are not reattached after disconnect/reconnect.
- **Documentation:** `bds-list-group-item` props (`value`, `disabled`, `show-reorder`) are not in the Properties table.
- **Testing:** weak disabled dragstart assertion; slot wrapper assertions missing; `as any` private access; upward drag-drop branch untested; guard-key arrows untested; roving navigation untested; post-`removeItem` tabindex untested; options slot placement/conditionals untested.

### Nice to Have

- **Frontend:** dead `__more` SCSS block; inline comments; broad subtree `MutationObserver`; 643-line playground diff in `src/index.html`; unused `ARIA_LABELS.MoreOptions` and `ICONS.ThreeDotsVertical`.
- **Documentation:** combined error+disabled suppression and empty `addLabel` fallback undocumented.

### Refuted Findings

- **`missing-changeset` (automated, blue) and the resulting Universal checklist ❌ "Storybook/MDX/README updated"** — this repo does not use `.changeset` files; `CONTRIBUTING.md:73` records changes through the release-it CHANGELOG flow. MDX and stories were added in this PR, so the automated failure is a false positive for docs presence; genuine doc gaps are listed separately.
- **`@Event({ bubbles: true, composed: false }) bdsReorderGrab`** — not a violation; `development-standards.md` § Event Options explicitly permits `bubbles: true` for parent `@Listen()` coordination, and `bds-tab` uses the identical pattern. `composed: false` is redundant but harmless.
- **KeyboardController re-attach race during Space/Enter grab or drop** — refuted on inspection: `handleReorderKeyDown()` calls `e.stopPropagation()` before emitting `bdsReorderGrab`, so the initial keydown never reaches the group's newly attached controller listener; `KeyboardController.set()` overwrites linear-navigation bindings for ArrowUp/ArrowDown while grabbed, so move handlers take precedence (verified in source and passing reorder tests).
- **`aria-labelledby` / `aria-describedby` target IDs** — verified correct: label id is `${_id}-label` on `bds-typography`, footer content id is `${_id}-helper`, matching `deriveFieldRenderState`.

---

**Result: 28 passed · 2 failed**

_Generated by [review_report_generator.py](.claude/skills/code-reviewer/scripts/review_report_generator.py)_