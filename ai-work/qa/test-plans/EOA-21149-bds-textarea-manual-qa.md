# Test Plan: bds-textarea Component

Source: https://telesign.atlassian.net/browse/EOA-21149 ("4 - Manual QA", parent EOA-21591)

## Context

`bds-textarea` is a form-associated (FACE) multiline text input component built on top of the shared BDS form-field architecture.

The component shares validation, labeling, helper/error rendering, accessibility semantics, and form participation behavior with other Boreal form controls through the common helpers:

- `deriveFieldRenderState`
- `renderFieldLabel`
- `renderFieldFooter`
- `useFormField`

Unlike `bds-text-field`, the textarea is intentionally simpler:

- No suffix slot
- No clear button UI
- No password mode
- No selectable/composite-field behavior
- No special action area

The component currently focuses on multiline text entry, validation, helper content, counters, form participation, and accessibility.

There is currently **no finalized Figma design** for `bds-textarea`. Implementation was based on the established behavior and interaction patterns of `bds-text-field`, reusing the same validation and form architecture where applicable while omitting unsupported functionality.

References:

- Shared form architecture documentation
- TextField validation behavior reference
- Shared helpers:
  - `deriveFieldRenderState`
  - `renderFieldFooter`
  - `renderFieldLabel`

Component source:

- `packages/boreal-web-components/src/components/forms/bds-textarea/bds-textarea.tsx`

---

## Scope

**In scope:**

- Rendering
- Labels
- Sublabels
- Info tooltip
- Prefix slot
- Helper text
- Helper slot
- Error states
- Validation behavior
- Validation timing modes
- Character counters
- Disabled state
- Read-only state
- Form participation (FACE)
- Form reset behavior
- Form restore behavior
- `clear()` method
- Accessibility
- Shared footer precedence behavior
- React/Vue wrapper parity
- Chromium/WebKit manual validation

**Out of scope:**

- Visual pixel-perfect validation against Figma (no finalized textarea design exists)
- Suffix slot behavior
- Clear button UI
- Password behaviors
- Composite field integrations
- Text-field specific functionality
- Browser-native spellcheck behavior
- Browser-native autofill implementation details

---

## Environment

Run the local playground:

```
fnm use && pnpm dev:components
```

Open:

```
packages/boreal-web-components/src/index.html
```

Browsers:

- Chrome (primary)
- Safari/WebKit

DevTools:

- Accessibility tree
- Element inspection
- Event log
- FormData inspection

---

## Entry Criteria

- Component renders without console errors
- Playground loads successfully
- Event log operational
- Form examples operational

---

## Exit Criteria

- All P0 test cases pass
- Accessibility review completed
- Validation precedence verified
- No unresolved P0 defects

---

## Risk Assessment

| Risk | Probability | Impact | Mitigation |
| --- | --- | --- | --- |
| Validation precedence diverges from shared form controls | M | H | Dedicated footer precedence tests |
| Helper slot is not restored after errors clear | M | H | TC-FUNC-012 |
| Validation timing regressions (`blur`, `input`, `change`, `submit`) | M | H | TC-FUNC-008 through TC-FUNC-011 |
| FACE integration breaks after shared form utility changes | L | H | TC-FUNC-013 |
| Character counter renders incorrectly with footer states | M | M | TC-FUNC-014 |
| Readonly and disabled behaviors diverge | M | M | TC-FUNC-005 |

---

## Test Cases

### Functional

### TC-FUNC-001: Default rendering (P0)

Preconditions:

```html
<bds-textarea></bds-textarea>
```

Verify:

- Component renders
- Native textarea exists
- No helper is shown
- No error is shown
- No accessibility violations

---

### TC-FUNC-002: Label, helper and info (P1)

Preconditions:

```html
<bds-textarea
  label="Comments"
  helper-text="Describe the issue."
  info="Visible to reviewers"
></bds-textarea>
```

Verify:

- Label renders correctly
- Helper text renders
- Info icon renders
- Tooltip opens correctly

---

### TC-FUNC-003: Prefix slot (P2)

Preconditions:

```html
<bds-textarea>
  <i slot="prefix"></i>
</bds-textarea>
```

Note: the prefix element must contain visible content (text or an icon class); an empty `<i slot="prefix">` is invisible.

Verify:

- Prefix content renders
- Layout remains stable

---

### TC-FUNC-004: Read-only state (P0)

Preconditions:

```html
<bds-textarea
  readonly
  value="Readonly content"
></bds-textarea>
```

Verify:

- Value can be selected
- Value cannot be edited
- Component remains focusable
- Value participates in form submission

---

### TC-FUNC-005: Disabled state (P0)

Preconditions:

```html
<bds-textarea disabled></bds-textarea>
```

Verify:

- Editing is blocked
- Focus is blocked
- Validation is not triggerable
- Disabled styles render

---

### TC-FUNC-006: clear() API (P1)

Preconditions:

```html
<bds-textarea
  value="Example"
></bds-textarea>
```

Steps:

1. Invoke `clear()`

Expected:

- Value becomes empty
- `bdsClear` emitted once
- Focus moves to textarea

---

### TC-FUNC-007: Required validation (P0)

Preconditions:

```html
<bds-textarea required></bds-textarea>
```

Steps:

1. Focus textarea
2. Blur without entering data

Expected:

- Validation activates
- Error presentation shown
- Validation message rendered

---

### TC-FUNC-008: validation-timing="blur" (P0)

Preconditions:

```html
<bds-textarea
  required
  validation-timing="blur"
></bds-textarea>
```

Expected:

- Validation appears on blur only

---

### TC-FUNC-009: validation-timing="input" (P0)

Preconditions:

```html
<bds-textarea
  required
  validation-timing="input"
></bds-textarea>
```

Expected:

- Validation updates during typing

---

### TC-FUNC-010: validation-timing="change" (P1)

Preconditions:

```html
<bds-textarea
  required
  validation-timing="change"
></bds-textarea>
```

Expected:

- Validation updates on change events

---

### TC-FUNC-011: validation-timing="submit" (P1)

Preconditions:

```html
<bds-textarea
  required
  validation-timing="submit"
></bds-textarea>
```

Expected:

- Validation only appears after submit/reportValidity

Note: `requestSubmit()` on an invalid form is blocked by the browser (no `submit` event); use `reportValidity()` or a native submit.

---

### TC-FUNC-012: Helper slot restoration (P0)

Preconditions:

```html
<bds-textarea error-message="Error">
  <span slot="helper-text">
    Helper slot content
  </span>
</bds-textarea>
```

Note: `error-message` alone does not show an error. Set `error=true` (or fail a validation) to trigger it.

Steps:

1. Trigger error (`error=true`, or fail required validation)
2. Observe helper slot hidden
3. Clear error

Expected:

- Helper slot hidden while error visible
- Helper slot remains in DOM
- Helper slot reappears after error clears

---

### TC-FUNC-013: FACE integration (P0)

Preconditions:

```html
<form>
  <bds-textarea
    name="message"
  ></bds-textarea>
</form>
```

Note: set `default-value` to prove `formResetCallback` restores it (otherwise reset yields an empty value).

Verify:

- Included in FormData
- checkValidity works
- reportValidity works
- formResetCallback works
- formStateRestoreCallback works

---

### TC-FUNC-014: Character counter (P1)

Preconditions:

```html
<bds-textarea
  counter
  max-length="100"
></bds-textarea>
```

Verify:

- Counter visible
- Counter updates while typing
- Counter remains visible during errors

---

## Footer Message Precedence

The following precedence contract must match every Boreal form component.

Priority:

1. errorMessage (when `error=true`)
2. validationMessage
3. helper content

---

### TC-PREC-001: Helper text

Configuration:

```
validation=false
error=false
helper=text
```

Expected:

```
Helper text
```

Style:

```
default
```

---

### TC-PREC-002: Helper slot

Configuration:

```
validation=false
error=false
helper=slot
```

Expected:

```
Helper slot content
```

Style:

```
default
```

---

### TC-PREC-003: Error message

Configuration:

```
validation=false
error=true
errorMessage=true
```

Expected:

```
Error message
```

Style:

```
error
```

---

### TC-PREC-004: Error state without errorMessage

Configuration:

```
validation=false
error=true
errorMessage=false
helper=slot
```

Expected:

```
Helper slot content
```

Style:

```
error
```

---

### TC-PREC-005: Validation message

Note: `errorMessage` also replaces the built-in validation message when validation fails.

Configuration:

```
validation=true
error=false
```

Expected:

```
Validation message
```

Style:

```
error
```

---

### TC-PREC-006: Error wins over validation

Note: `errorMessage` also replaces the built-in validation message when validation fails.

Configuration:

```
validation=true
error=true
errorMessage=true
```

Expected:

```
Error message
```

Style:

```
error
```

---

## Accessibility

### TC-ACC-001: Label association (P0)

Verify:

- Label references textarea
- Accessible name is announced

---

### TC-ACC-002: aria-describedby (P0)

Verify:

- Points to helper content when visible
- Points to error content when visible
- Updates dynamically

---

### TC-ACC-003: Required semantics (P0)

Verify:

```
aria-required="true"
```

when required.

---

### TC-ACC-004: Invalid semantics (P0)

Verify:

```
aria-invalid="true"
```

during error state.

---

### TC-ACC-005: Keyboard interaction (P1)

Verify:

- Tab navigation works
- Shift+Tab works
- Enter inserts new lines
- Focus indicators visible

---

## React/Vue Parity

Run all 25 cases against the wrappers; each must match the raw web-component result.

How to run (no tracked files are modified):

1. `fnm use`; ensure `packages/boreal-web-components/components-build` and `packages/boreal-{react,vue}/dist` are built and contain `bds-textarea` (otherwise `pnpm run dev:pack:react` / `dev:pack:vue`, which rebuild via Turborepo).
2. Create a scratch Vite app outside the repo that imports `@pxglobal/boreal-react` / `@pxglobal/boreal-vue` and `.../css/boreal.css`; symlink its `node_modules` to `examples/react-testapp` / `examples/vue-testapp`; serve on a free port (not 3333).
3. Add the icon-font stylesheet `https://resources-borealds.s3.us-east-1.amazonaws.com/icons/current/boreal-styles.css`; without it the info icon has zero width and the tooltip cannot be hovered.
4. Drive with `playwright-cli --browser=chromium|webkit`.

Wrapper-specific mappings to verify:

| Concern | React | Vue |
| --- | --- | --- |
| Props | camelCase: `readOnly`, `minLength`, `maxLength`, `helperText`, `errorMessage`, `defaultValue`, `validationTiming` | kebab or camel: `read-only`, `min-length`, `max-length`, `helper-text`, `error-message`, `default-value`, `validation-timing` |
| `customValidators` | property: `{ key, isValid(el), message }[]` | `:custom-validators` binding |
| Events | `onValueChange`, `onBdsInput`, `onBdsChange`, `onBdsFocus`, `onBdsBlur`, `onBdsClear`, `onBdsValidationChange` (payload in `e.detail`) | `@value-change`, `@bds-input`, ... or `v-model` |
| Two-way value | controlled `value` + `onValueChange` | `v-model`; `bds-textarea` must be in `componentModels` of `targets/vue-output-target.ts` |
| Slots | `<span slot="helper-text">`, `<i slot="prefix">` as children | same |
| Methods | element ref: `clear()`, `checkValidity()`, `reportValidity()` | component ref (`$el`) |
| FACE | initial `value` appears in `FormData`; reset; fieldset disabled; `formStateRestoreCallback` | same |

---

## Known Design Gaps

| Gap | Details |
| --- | --- |
| No finalized Figma design | Current implementation follows TextField behaviors and shared form helper contracts |
| No clear button UI | Intentional design omission until a multiline-specific pattern is defined |
| No suffix slot | Not supported for textarea layouts |
| No textarea-specific visual spec | Validation based primarily on functional and accessibility behavior rather than pixel-perfect design |
