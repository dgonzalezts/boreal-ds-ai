# Boreal DS — Code Review Report

**Generated:** 2026-11-30T16:50:05  
**Base ref:** `origin/release/current`  
**Repository:** `.`

## Affected Packages

- **boreal-docs (Storybook)** — checklist section(s): D
- **boreal-web-components (Stencil)** — checklist section(s): A

## Automated Findings

- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-checkbox/bds-checkbox-group/bds-checkbox-group.tsx:88`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-checkbox/bds-checkbox-group/bds-checkbox-group.tsx:151`
- 🟡 **[unstable-state-reference]** 'value' is reassigned via `{ ...this.value, ... }` with no preceding guard checking whether the new value actually differs — this creates a new reference (and a re-render) even when nothing logically changed. `packages/boreal-web-components/src/components/forms/bds-checkbox/bds-checkbox-group/bds-checkbox-group.tsx:285`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-color-picker/bds-color-picker/bds-color-picker.tsx:112`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-color-picker/bds-color-picker/bds-color-picker.tsx:152`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-number-field/bds-number-field.tsx:96`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-number-field/bds-number-field.tsx:168`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/bds-radio-group.tsx:90`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-radio/bds-radio-group/bds-radio-group.tsx:154`
- 🔴 **[prop-missing-jsdoc]** @Prop() declaration is missing a JSDoc block directly above it. `packages/boreal-web-components/src/components/forms/bds-tag-field/bds-tag-field.tsx:143`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-tag-field/bds-tag-field.tsx:102`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-tag-field/bds-tag-field.tsx:167`
- 🔴 **[face-native-constraint-on-input]** Inner <input> carries native constraint attribute `required`. Ownership of validity must stay with `ElementInternals.setValidity()`. `packages/boreal-web-components/src/components/forms/bds-tag-field/bds-tag-field.tsx`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-text-field/bds-text-field.tsx:68`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-text-field/bds-text-field.tsx:179`
- 🔴 **[face-native-constraint-on-input]** Inner <input> carries native constraint attribute `required`. Ownership of validity must stay with `ElementInternals.setValidity()`. `packages/boreal-web-components/src/components/forms/bds-text-field/bds-text-field.tsx`
- 🟡 **[prop-mutable-form-attr]** Native form attribute prop should not use `mutable: true`. Use a `@State() private is<Prop>` mirror instead and write to it in `formDisabledCallback` / `@Watch`. See coding_standards.md. `packages/boreal-web-components/src/components/forms/bds-textarea/bds-textarea.tsx:71`
- 🔴 **[event-name-format]** @Event() name 'valueChange' does not follow the `bds{Action}` format. Custom events must start with `bds` followed by an uppercase letter (e.g. `bdsClose`, `bdsChange`). `packages/boreal-web-components/src/components/forms/bds-textarea/bds-textarea.tsx:128`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-textarea/types/index.ts:1`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-textarea/types/index.ts:2`
- 🟡 **[barrel-wildcard-export]** `export * from '...'` hides module edges from the bundler and can prevent tree-shaking. Use named re-exports: `export { X } from './X'`. `packages/boreal-web-components/src/components/forms/bds-textarea/types/index.ts:3`
- 🔵 **[missing-changeset]** No changeset or CHANGELOG entry detected for package-level changes.

## Review Checklist

### Universal

- ✅ Change has a clear purpose with minimal unrelated edits
- ✅ No `any` usage without justification
- ✅ Error paths and invalid inputs handled explicitly
- ✅ New logic is covered by tests
- ✅ Tests use `waitForChanges()` before DOM assertions
- ❌ Storybook/MDX/README updated when behavior or APIs change
- ✅ Public APIs, events, and props follow naming conventions
- ❌ Self-referencing `{ ...x, ... }` spreads guard against no-op reassignment (reference stability)
- ✅ Event handlers guard against redundant re-invocation of the same imperative action

### A — Stencil (boreal-web-components)

- ❌ Every @Prop() has `readonly` and an adjacent JSDoc block
- ❌ Native form attrs (`disabled`, `checked`, `value`) use `@State()` mirror, not `mutable: true`
- ✅ `validatePropValue` + `componentWillLoad()` + `@Watch()` for enum-like props
- ❌ Custom events use the `bds{Action}` prefix pattern (e.g. `bdsClose`, not `bdsBannerClose`)
- ✅ Event names do not reuse native DOM events
- ✅ @AttachInternals() is on the class body, not in a mixin
- ✅ `checkValidity()` and `reportValidity()` exposed via @Method()
- ❌ Only ElementInternals.setValidity() manages validity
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

- **`valueChange` event / `bds{Action}` hits:** pre-existing public API, not introduced by this diff. No new event names added.
- **Light DOM:** no `shadow: true` or `::part()` added. The duplicate `<slot name="helper-text">` is a light-DOM relocation risk (see Blocking 1).
- **`mutable: true` form attrs:** pre-existing, not touched.
- **Enum props / FACE disabled / `IFormControl`:** no changes in this diff.

Memory topic files consulted: none beyond the checklist (not re-read this session).

---

## Consolidated Findings

**Validated by:** frontend-subagent, testing-subagent, documentation-subagent. Base: `origin/release/current`.

### 🔴 Blocking - Frontend

> **Update:** item 1 was reproduced in a browser (Playwright, dev server) and **refuted**: slotted content lands inside `__helper`, is hidden on error, and `aria-describedby` targets it correctly in text-field, textarea, tag-field and number-field. The top-level slot is at most dead code (Nice to Have). Blocking count is now 2.

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 (REFUTED) | `bds-text-field.tsx`, `bds-textarea.tsx`, `bds-tag-field.tsx`, `bds-number-field.tsx` (and `renderFieldParts.tsx`) | text-field:564, textarea:420, tag-field:572, number-field:640; renderFieldParts:134 | **Duplicate `<slot name="helper-text">`**: each component renders a top-level slot and `renderFieldFooter` renders another inside `__helper`. Light-DOM slot relocation likely picks the first, so content ends up outside the `hidden` helper element and outside the `aria-describedby` target. Regression for text-field. Needs browser verification. (frontend-subagent, manual grep confirmed)| Keep a single slot (inside the footer) or render the top-level one conditionally | Helper slot content may be relocated outside the helper element, so it might not hide on error or be announced. Can you check in the browser? |
| 2 | `bds-radio-group.tsx` | 381 | **Leftover `console.log('this.internals', ...)`** in `render()`. (documentation-subagent, manual confirmed) | Remove | There is a debug console.log left in render. |
| 3 | `src/index.html` | whole file (+617) | **Dev playground committed**: gallery bar, theme switcher, event log, debug textarea ("should NOT be visible"). (documentation-subagent) | Revert to base | index.html contains what looks like local playground content. Is it meant to be committed? |

### 🟡 Should Fix - Frontend

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `renderFieldParts.tsx` | ~99, 115, 140 | Return types changed `JSX.Element` to `JSX.IntrinsicElements` (a tag-to-props map, wrong type). (frontend-subagent, manual) | Revert to `JSX.Element` | The return type looks changed by mistake. |
| 2 | `renderFieldParts.tsx` | slot branch of `renderFieldFooter` | `error={props.error}` drops `&& !props.disabled`; disabled fields show danger text only in slot mode. (frontend-subagent, testing-subagent) | Align with non-slot branch | Disabled fields may show error colour in slot mode only. |
| 3 | `bds-text-field.tsx`, `bds-color-picker.tsx` | text-field:42 | `@slot helper-text` JSDoc copy-pasted from textarea and inconsistent across components; omits error-hides-slot and precedence over `helperText`. (frontend-subagent) | Unify wording | The slot JSDoc mentions the textarea footer. Can it be made accurate and consistent? |
| 4 | shared `hasSlotContent` | n/a | `querySelector` plus `subtree` matches nested descendants. (frontend-subagent) | Check direct children only | Nested slotted elements may be counted as helper content. |

### 🟡 Should Fix - Documentation

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `bds-checkbox-group`, `bds-radio-group` docs | n/a | Slot implemented on groups but no group MDX or story updated; docs only on leaf components. (documentation-subagent) | Document on group pages; verify examples put slot content on the group | Group slot has no docs on the group pages. |
| 2 | `bds-textarea` | n/a | New component without stories or MDX. (documentation-subagent) | Add docs or note as intentional | Textarea has no docs yet. Is that intended for this PR? |
| 3 | `bds-tag-field.stories.ts` | n/a | `WithHelperText` renamed `WithHelper`; changes story ID and Chromatic baseline, text less useful. (documentation-subagent) | Keep name | Story rename changes the story ID. |
| 4 | Multiple stories | n/a | Generic helper copy ill-suited to number-field and color-picker examples. (documentation-subagent) | Use relevant copy | Example helper copy does not fit these fields. |

### 🟡 Should Fix - Testing

| # | File | Line(s) | Issue | Fix | PR comment |
|---|------|---------|-------|-----|------------|
| 1 | `forms/common/renderFieldParts.tsx` | 73-145 | No direct spec for `deriveFieldRenderState` or `renderFieldFooter` (describedById four cases, errorContent precedence, slot with showFooter false, hidden helper). (testing-subagent) | Add `renderFieldParts.spec.tsx` | The shared helper has no direct unit tests. |
| 2 | `bds-radio-group.form.spec.ts` | 14 removed | Removed test is justified, but the inverse (invalid event without error-message now sets error and aria-invalid) is unasserted. (testing-subagent) | Add inverse test | Is the new invalid behaviour without error-message covered? |
| 3 | validation specs | n/a | No disabled-state assertion for the slot path; `waitForChanges` not fully audited. (testing-subagent) | Add fieldset-disabled test | Disabled behaviour in slot mode is not tested. |

### 🟢 Nice to Have

| # | Scope | File | Issue | Fix | PR comment |
|---|-------|------|-------|-----|------------|
| 1 | Frontend | `_form-field-shell.scss` | `padding-left: 0` on the plain variant looks unrelated; radio/checkbox groups now include `form-field-shell` as well as `selectable-group`. | Confirm intent | Is the plain-variant padding change intended? |
| 2 | Frontend | tag-field, color-picker | `errorMessage` now ignored unless `error` is set (behaviour change). | Note in changelog | Behaviour change for errorMessage without error. |
| 3 | Frontend | `renderFieldParts.tsx` | Empty slot leaves `aria-describedby` pointing at an empty element. | Only reference when content exists | aria-describedby may target an empty element. |
| 4 | Documentation | MDX | Add aria-describedby note; drop constant "Blocks submit" column; remove unrelated tag-field example attributes. | n/a | Minor docs cleanup. |
| 5 | Testing | specs | Per-component coverage of slot plus counter and slot with neither error nor helper. | Add cases | Some slot edge cases may be untested. |

### ℹ️ Out of Scope

| Aspect | Assessment |
|--------|------------|
| `valueChange` event naming, `mutable: true` form props, textarea barrel `export *`, tag-field `required` and missing JSDoc at :143 | Pre-existing or not introduced by this diff (automated hits refuted by frontend-subagent) |
| Missing changeset | Process item for the author |

### ✅ Confirmed Correct

| Aspect | Assessment |
|--------|------------|
| Slot name `helper-text` | Consistent across code and docs |
| Error-over-helper precedence docs | Match `renderFieldFooter` behaviour |
| Error message strings in number-field and tag-field docs | Match implementation |
| Story `slotHelperText` argTypes wiring | Consistent |
| Element ids (`helper`, `error`, `counter`) | Distinct, no duplicates |
| Unit tests | 57 suites, 926 tests passing |

## Test Suite Assessment

All specs for the seven affected components pass. Gaps: no spec for the shared footer helper, inverse radio-group invalid case, disabled slot case.

---

## Overall Assessment

**Not ready to merge.** 2 blocking (item 1 refuted in browser), 11 should-fix, 5 nice-to-have findings.

### Blocking (must fix before merge)
1. ~~Duplicate `helper-text` slot~~ refuted in browser
2. `console.log` in `bds-radio-group.tsx:381`
3. Dev playground committed in `index.html`

### Refuted Findings
`face-native-constraint-on-input` (`required`) and `prop-missing-jsdoc` tag-field:143: pre-existing.

---

**Result: 24 passed · 6 failed**

_Generated by [review_report_generator.py](.claude/skills/code-reviewer/scripts/review_report_generator.py)_