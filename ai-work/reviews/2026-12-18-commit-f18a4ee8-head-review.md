# Boreal DS — Code Review Report

**Generated:** 2026-12-18T14:33:58  
**Base ref:** `release/current`  
**Repository:** `.`

## Affected Packages

- **boreal-docs (Storybook)** — checklist section(s): D
- **boreal-web-components (Stencil)** — checklist section(s): A

## Automated Findings

- 🟡 **[spec-missing-wait-for-changes]** DOM assertion follows a prop/attr assignment without `await page.waitForChanges()`. Stencil renders asynchronously. `packages/boreal-web-components/src/components/forms/bds-field-group/__test__/bds-field-group.validation.spec.ts:68`
- 🟡 **[import-order]** Internal alias import order violation: expected @/services → @/mixins → @/utils. `packages/boreal-web-components/src/components/forms/bds-field-group/bds-field-group.tsx:3`
- 🟡 **[import-order]** Internal alias import order violation: expected @/services → @/mixins → @/utils. `packages/boreal-web-components/src/components/forms/bds-field-group/bds-field-group.tsx:4`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-field-group/types/index.ts:1`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-field-group/types/index.ts:2`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-field-group/types/index.ts:3`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/bds-radio-group.tsx:90`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/bds-radio-group.tsx:154`
- 🟡 **[unstable-state-reference]** `return { ...sortedMods, ... }` with no preceding guard checking whether the new value actually differs from the existing 'sortedMods' — this always creates a new reference (and re-renders any @State() it's assigned to) even when nothing logically changed. Consider an early-return of the existing reference when unchanged (see bds-date-picker's selectDay() for the pattern). `packages/boreal-web-components/src/utils/a11y/keyboard/KeyboardController.ts:112`
- 🔵 **[missing-changeset]** No changeset or CHANGELOG entry detected for package-level changes.

## Review Checklist

### Universal

- ✅ Change has a clear purpose with minimal unrelated edits
- ✅ No `any` usage without justification
- ✅ Error paths and invalid inputs handled explicitly
- ✅ New logic is covered by tests
- ❌ Tests use `waitForChanges()` before DOM assertions
- ❌ Storybook/MDX/README updated when behavior or APIs change
- ✅ Public APIs, events, and props follow naming conventions
- ❌ Self-referencing `{ ...x, ... }` spreads guard against no-op reassignment (reference stability)
- ✅ Event handlers guard against redundant re-invocation of the same imperative action

### A — Stencil (boreal-web-components)

- ✅ Every @Prop() has `readonly` and an adjacent JSDoc block
- ❌ Native form attrs (`disabled`, `checked`, `value`) use `@State()` mirror, not `mutable: true`
- ✅ `validatePropValue` + `componentWillLoad()` + `@Watch()` for enum-like props
- ❌ Custom events use the `bds{Action}` prefix pattern (e.g. `bdsClose`, not `bdsBannerClose`)
- ✅ Event names do not reuse native DOM events
- ✅ @AttachInternals() is on the class body, not in a mixin
- ✅ `checkValidity()` and `reportValidity()` exposed via @Method()
- ✅ Only ElementInternals.setValidity() manages validity
- ✅ `formResetCallback` and `formStateRestoreCallback` call updateValidity()
- ✅ JSDoc changes preserve custom-elements.json generation accuracy
- ✅ Boolean @Prop() names use no `is`/`has`/`show` prefix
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

### Light DOM — Unscoped selector leak check (topic: `stencil-light-dom-unscoped-selector-leak.md`)

**No issues found.** Every selector in `bds-field-group.scss` is nested under the `.#{$prefix}` root block (`bds-field-group`). The `@mixin grouped-field` is a mixin definition (not a rendered selector) and is only consumed inside `.#{$prefix}__slot--field` via `@include`. No bare top-level selectors exist.

### Enum prop const-object pattern (topic: `component-enum-prop-const-object-pattern.md`)

**No issues found.** `variant` uses `FIELD_GROUP_VARIANTS` (a `const` object re-exported from `../../common`) with `validatePropValue` in `componentWillLoad()`. `startSize` and `endSize` are open unions (`FieldGroupSlotSize` accepts any CSS string) so `validatePropValue` would be inappropriate — the known constants (`auto`, `half`) have special handling in `resolveSlotSize()`, and arbitrary CSS widths are passed through as-is.

### Group labels with bds-typography (topic: `component-bds-typography-group-labels.md`)

**No issues found.** The shared label uses `<bds-typography variant="label" element="label" htmlFor required disabled tooltipText>`, matching the established pattern. The footer uses `renderFieldFooter()` from the shared `@/components/forms/common` module.

### Custom event naming (topic: MEMORY.md § "Custom event naming")

**No issues found.** The component has no `@Event()` of its own — it delegates events to slotted controls and exposes `checkValidity()`/`reportValidity()` via `@Method()`. This is correct for a composite component that is not itself a form control.

### Boolean prop naming (topic: MEMORY.md § "Boolean prop naming")

**No issues found.** All boolean props use plain adjectives: `required`, `disabled`, `error`. No `is`/`has`/`show` prefix.

### FACE disabled pattern

**Not applicable.** The component is not form-associated (`formAssociated` is not set). It is a composite container, not a form control. Each slotted control manages its own FACE lifecycle.

### Inline comment rule violation (Non-negotiable rule)

**Finding:** `bds-field-group.tsx:336` contains an inline comment `// Deferred: the overridden fields re-render first…`. The "No inline comments" rule allows only JSDoc on exported public API. This comment is on a private method and should be removed or converted to a JSDoc block if it documents non-obvious behavior.

### Dead code: `FIELD_GROUP_MAX_SLOTS`

**Finding:** `FIELD_GROUP_MAX_SLOTS = 3` is defined in `types/enum.ts:11` but never referenced in the component or anywhere else in the codebase. It is dead code and should be removed.

### Memory topic files consulted

- `component-bds-typography-group-labels.md`
- `component-enum-prop-const-object-pattern.md`
- `stencil-light-dom-unscoped-selector-leak.md`
- `mouseleave-relatedtarget-vs-target.md` (not applicable — no mouseleave handler)
- `typescript-popover-api-declare-global-redundant.md` (not applicable — no declare global)
- `stencil-prop-patterns.md` (not applicable — not FACE)
- `stencil-form-control-interfaces.md` (not applicable — not form-associated)
- `feedback_event_naming.md` (checked — no events emitted)
- `project_no_shadow_dom.md` (checked — no shadow: true)

---

## Consolidated Findings

### 🟡 Should Fix - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `bds-field-group.scss` | 105-106 | **`:has()` selector below browser support floor** — `:has(:focus-visible)` requires Chrome 105+, Firefox 121+, Safari 15.4+, but the documented floor is Chrome/Edge ≥ 79, Firefox ≥ 67, Safari ≥ 14. Unsupported browsers will not show the wrapper focus ring. The fallback is graceful (container and individual control focus rings still work), and other components (`bds-tree-menu`, `bds-tab`, `bds-card`) also use `:has()`. (frontend-subagent) | Either: (a) document as an accepted progressive enhancement pattern, (b) replace with a JS-based solution that adds a class to the wrapper when a child receives focus, or (c) update the browser support floor to match the actual usage. | The `:has(:focus-visible)` selectors for the side slot focus rings aren't supported in the documented browser floor — can you clarify whether this is an accepted progressive enhancement? |
| 2 | `bds-field-group.tsx` | 336 | **Inline comment violation** — `// Deferred: the overridden fields re-render first…` violates the "No inline comments" non-negotiable rule. Only JSDoc on exported public API is allowed. (automated, memory) | Remove the comment. If the rationale is important for maintainability, document it in the class-level JSDoc or create an ADR. | Line 336 has an inline comment that should be removed per the "No inline comments" rule. |
| 3 | `bds-field-group.tsx` | 3-4 | **Import order violation** — `@/utils` import (line 3) appears before `@/services` import (line 4). The rule specifies: framework → `@/services` → `@/mixins` → `@/utils` → local. (automated) | Reorder imports: move `import { Logger } from '@/services/logger';` before `import { createId, updateElementProp, validatePropValue } from '@/utils';` | The import order is off — `@/services` should come before `@/utils`. |

### 🟡 Should Fix - Testing

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `bds-field-group.tsx` | 118-119 | **`reportValidity()` has zero test coverage** — This is a public `@Method()` API, but no spec tests it. The `checkValidity()` method is tested (validation.spec.ts:48-69), but `reportValidity()` is not. (testing-subagent) | Add a test mirroring the `checkValidity` aggregation test: mock `reportValidity` on slotted controls and verify the group's `reportValidity()` aggregates results. | `reportValidity()` is a public API with no test coverage — can you add at least one test for it? |
| 2 | `bds-field-group.tsx` | 530 | **`customWidth` prop has zero test coverage** — The prop sets `--bds-field-group-width` on the host element, but no spec verifies this behavior. (testing-subagent) | Add a test that sets `custom-width="420px"` and asserts `element.style.getPropertyValue('--bds-field-group-width') === '420px'`. | The `customWidth` prop isn't tested — can you add coverage for the CSS custom property it sets? |
| 3 | `bds-field-group.tsx` | 540 | **`info` prop tooltip has zero test coverage** — The prop passes `tooltipText={this.info !== '' ? this.info : undefined}` to `<bds-typography>`, but no spec verifies the tooltip renders. (testing-subagent) | Add a test that sets `info="Tooltip text"` and asserts the label's `bds-typography` has `tooltip-text="Tooltip text"`. | The `info` prop (label tooltip) isn't tested — can you add coverage? |
| 4 | `bds-field-group.tsx` | 496 | **`disconnectedCallback` not tested** — The MutationObserver disconnect on teardown is not verified. (testing-subagent) | Add a test that removes the component from the DOM and verifies the observer is disconnected (or at least that no errors occur). | The MutationObserver cleanup in `disconnectedCallback` isn't tested. |

### 🟢 Nice to Have - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `types/index.ts` | 1-3 | **Wildcard barrel exports** — `export * from './enum'`, `export * from './IFieldGroup'`, `export * from './types'` hide module edges from the bundler and can prevent tree-shaking. (automated) | Use named re-exports: `export { FIELD_GROUP_SLOT_SIZES, ... } from './enum'`, `export { IFieldGroup } from './IFieldGroup'`, `export { FieldGroupVariant, FieldGroupSlotSize } from './types'`. | The barrel file uses `export *` — can you switch to named re-exports for better tree-shaking? |
| 2 | `bds-field-group.scss` | 107-110 | **Focus ring inconsistency** — Uses raw `outline: 2px solid $boreal-stroke-focus; outline-offset: -2px;` instead of the `bds-focus-ring` mixin from `_interactions.scss`. Other components (`bds-button`, `bds-checkbox`) use the mixin. (frontend-subagent) | Consider using `@include bds-focus-ring` for consistency, unless the raw outline is intentional for these specific elements. | The side slot focus ring uses raw `outline` instead of the `bds-focus-ring` mixin — is this intentional? |
| 3 | `types/enum.ts` | 11 | **Dead code: `FIELD_GROUP_MAX_SLOTS`** — The constant is exported but never imported or referenced anywhere in the codebase. (automated, testing-subagent) | Remove the constant or use it in validation (e.g., warn when >3 controls are slotted in the default slot). | `FIELD_GROUP_MAX_SLOTS` is exported but never used — can you remove it or put it to use? |

### ℹ️ Out of Scope

| File | Line(s) | Issue | Reason |
|------|---------|-------|--------|
| `bds-radio-group/bds-radio-group.tsx` | 90 | `@Prop({ mutable: true }) value` on native form attribute | Pre-existing issue on a different component; not introduced by this PR. |
| `bds-radio-group/bds-radio-group.tsx` | 154 | `@Event() valueChange` does not follow `bds{Action}` format | Pre-existing issue; `valueChange` is reserved for Vue `v-model` integration (exception per MEMORY.md). |
| `KeyboardController.ts` | 112 | Unstable state reference with spread operator | Pre-existing issue on a shared utility; not introduced by this PR. |

### ✅ Confirmed Correct

| Aspect | Assessment |
|--------|------------|
| Light DOM architecture | No `shadow: true`, no `::part()` or shadow assumptions. Uses direct tag selectors and BEM classes. |
| SCSS selector scoping | All selectors nested under `.#{$prefix}` root block. No top-level unscoped selectors that could leak globally. |
| Slot architecture | `slottedElements` getter correctly handles both pre-relocation (direct children) and post-relocation (inside `.${PREFIX}__container`) states. Works with Stencil's light-DOM slot polyfill timing. |
| State propagation (disabled/error/required) | WeakMap-based override pattern correctly stores original values, applies overrides while active, and restores them when deactivated. Handles rapid toggling, control addition, and control removal. |
| Focus management | `handleFocusOut` uses `event.relatedTarget` (not `event.target`), checks `this.el.contains(next)` for containment. Correct pattern per memory. |
| Reference-stable state updates | All `@State()` fields are primitives (boolean, string). No spread patterns that always create new references. |
| Boolean prop naming | `required`, `disabled`, `error` — no `is`/`has`/`show` prefixes. |
| Enum prop const-object pattern | `variant` uses `FIELD_GROUP_VARIANTS` const-object with `validatePropValue` in `componentWillLoad()`. `startSize`/`endSize` are open unions (accept any CSS string) so `validatePropValue` would be inappropriate. |
| Group labels with bds-typography | Shared label uses `<bds-typography variant="label" element="label" htmlFor required disabled tooltipText>`. Footer uses `renderFieldFooter()` from shared module. |
| Custom event naming | Component has no `@Event()` of its own — delegates to slotted controls. Correct for a composite component. |
| Token usage | All colors use `$boreal-*` tokens (resolve to `var(--boreal-*)`). No hardcoded colors, spacing, or radii. CSS custom properties for consumer overrides. |
| MutationObserver performance | `subtree: true` is necessary to watch slotted control changes. Callback optimized with fast paths for different mutation types. |
| Test coverage | 92.44% statements (passes ≥80% gate). 48 tests across 6 spec files. All assertions use specific matchers. All `jest.spyOn` properly restored. |
| Documentation completeness | All 11 props, 2 methods, 4 slots, 4 CSS custom properties documented. All TOC links match headings. All Canvas stories reference existing exports. |

---

## Test Suite Assessment

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Statements | 92.44% | ≥ 80% | ✅ Pass |
| Branches | 84.91% | — | ✅ |
| Functions | 90.9% | — | ✅ |
| Lines | 93.75% | — | ✅ |

**48 tests pass across 6 spec files.** Coverage exceeds the quality gate.

**Uncovered public API:**
- `reportValidity()` (lines 118-119) — public `@Method()` with zero coverage
- `customWidth` prop (line 530) — sets `--bds-field-group-width` CSS custom property
- `info` prop (line 540) — renders tooltip on label via `bds-typography`

**Uncovered lifecycle:**
- `disconnectedCallback` (line 496) — MutationObserver cleanup

**Automated finding refuted:**
- `spec-missing-wait-for-changes` at `bds-field-group.validation.spec.ts:68` — **false positive**. The test assigns a plain JS property on a mock (`end.checkValidity = jest.fn()...`), not a Stencil reactive `@Prop()` mutation. No Stencil state change is involved, so `waitForChanges()` would be a no-op.

---

## Overall Assessment

**Ready to merge with recommended improvements.** 10 actionable findings, no blocking issues.

### Blocking (must fix before merge)

None.

### Should Fix (quality)

- `:has()` selector below browser support floor (graceful degradation, precedented in other components — clarify as progressive enhancement or replace)
- Inline comment at `bds-field-group.tsx:336` (violates non-negotiable rule)
- Import order: `@/services` should come before `@/utils`
- `reportValidity()` public API has zero test coverage
- `customWidth` prop has zero test coverage
- `info` prop tooltip has zero test coverage
- `disconnectedCallback` lifecycle not tested

### Nice to Have

- `types/index.ts` wildcard barrel exports — switch to named re-exports for tree-shaking
- Side slot focus ring uses raw `outline` instead of `bds-focus-ring` mixin
- `FIELD_GROUP_MAX_SLOTS` dead code — remove or put to use

### Refuted Findings

- `spec-missing-wait-for-changes` at `bds-field-group.validation.spec.ts:68` — false positive; plain JS property assignment on a mock, not a Stencil reactive mutation

---

**Validated by:** frontend-subagent, testing-subagent, documentation-subagent

**Result: 25 passed · 4 failed (field-group specific)**

---

**Result: 25 passed · 5 failed**

_Generated by [review_report_generator.py](.claude/skills/code-reviewer/scripts/review_report_generator.py)_