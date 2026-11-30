# BUG: initial `value` assigned by the React wrapper never reaches `FormData` for `bds-textarea`, `bds-text-field` and `bds-tag-field`

**Severity:** Medium
**Priority:** P2
**Type:** Functional
**Status:** Open (fix prototyped and verified locally, not committed)
**Ticket:** To be created (out of scope of the `bds-textarea` EOA-21591 review)
**Component(s):** shared `useFormField` helper (`utils/form/field-form-association.ts`), `bds-textarea`, `bds-text-field`, `bds-tag-field`; surfaced through `@pxglobal/boreal-react`
**Found during:** EOA-21149 manual QA of `bds-textarea`, React/Vue parity run (TC-FUNC-004)
**Introduced by:** Pre-existing in the form-field pattern; not introduced by the `bds-textarea` PR

---

## Environment

- **Framework:** Stencil Web Components (`@pxglobal/boreal-web-components`), React wrapper `@pxglobal/boreal-react` (packed through `pnpm dev:pack:react`)
- **Browsers:** Chromium and Playwright WebKit (both reproduce)
- **OS:** macOS
- **Repro app:** `examples/react-testapp/src/App.tsx`
- **Vue:** not affected (`examples/vue-testapp`, `@pxglobal/boreal-vue`)

---

## Description

A form-associated field only registers its value with the form (`ElementInternals.setFormValue`) in two places: `formAssociatedCallback`, which runs when the element is inserted into a form, and `@Watch('value')`, which runs when the value changes later. A value assigned in between is never registered. The React wrapper creates and inserts the element, then assigns props, so an initial `value` shows in the field but is missing from `FormData` until the user edits it.

Raw elements show the same ordering sensitivity: property assigned after insertion into the form is lost, while property assigned before insertion, or an attribute, works. The Vue wrapper sets props before inserting the element, so it never hits the gap.

---

## Steps to Reproduce

Preconditions: run `pnpm dev:pack:react` (React test app, `examples/react-testapp`) with `src/App.tsx` containing the repro.

1. Render inside a `<form>`:
   ```tsx
   <BdsTextarea name="message" value="Initial message" />
   <BdsTextarea name="readonly" readOnly value="Readonly content" />
   <BdsTextField name="field" value="Initial field" />
   <BdsTagField name="tags" value={['one', 'two']} />
   ```
2. Click "Read FormData" (`new FormData(form)`) without touching any field.

**Reproduction Rate:** Always (100%).

---

## Expected Behavior

`FormData` contains `message=Initial message`, `readonly=Readonly content`, `field=Initial field`, `tags=["one","two"]`.

---

## Actual Behavior

`message`, `readonly` and `field` are empty strings and `tags` is `[]`, although the fields display their values.

| Field | Wrapper | FormData before the fix |
|---|---|---|
| `BdsTextarea value` | React | empty |
| `BdsTextarea readOnly value` | React | empty |
| `BdsTextField value` | React | empty |
| `BdsTagField value` | React | `[]` |
| wrapper mounted later | React | empty |
| raw element, property set after insert | none | empty |
| raw element, property set before insert / attribute | none | correct |
| all of the above | Vue | correct |

`bds-number-field` and `bds-color-picker` are **not** affected. Both already put the value into the form while loading (read from source; not instrumented at runtime):

- **`bds-number-field`:** `componentWillLoad` calls `this.handleValueChange(this.value)` explicitly. That handler calls `syncFormValue`, which calls `setFormValue`, so the initial value is registered on every load regardless of the order the wrapper assigns props. An existing unit test expects exactly one `setFormValue` call after load.
- **`bds-color-picker`:** `componentWillLoad` runs `initializeColor()`, which assigns `this.hsva`. The `@Watch('hsva')` handler (`onColorChange`) calls `setFormValue(this.internals, toHex8String(this.hsva))`, so assigning `hsva` during load registers the value. `initializeColor` also normalizes `value` to the hex8 form (for example `#ff0000ff` becomes `#FF0000FF`).

The affected fields (`bds-textarea`, `bds-text-field`, `bds-tag-field`) have no equivalent step during load, so their only paths to the form are `formAssociatedCallback` at insertion and `@Watch('value')` on later changes.

**Mechanism note:** watchers do run for changes made inside `componentWillLoad` (the color picker's `hsva` watcher relies on it). What they miss is a `value` assigned to the host by the wrapper before the component instance exists. This narrows an earlier hypothesis that watchers do not run during initial load; it has not been confirmed against Stencil's internals.

---

## Impact

- **User Impact:** a pre-filled React form submits empty or default values for untouched fields.
- **Frequency:** Always, for React consumers that pass an initial value.
- **Workaround:** set the value before the element is inserted (not practical in React), or re-assign the value after mount.

---

## Suggested Fix (prototyped and verified locally)

Add a helper method and call it once from `componentDidLoad` in each affected component.

`utils/form/field-form-association.ts`:

```ts
registerInitialValue(formValue: FormDataEntryValue | null): void {
  setFormValue(host.internals, formValue);
},
```

Call sites:

- `bds-textarea.tsx` and `bds-text-field.tsx`: `this._field.registerInitialValue(this.value);`
- `bds-tag-field.tsx`: `this._field.registerInitialValue(JSON.stringify(this.value));`

Verification on rebuilt packs (`pnpm dev:pack:react`, Chromium and WebKit): `message`, `readonly`, `field`, `number`, `tags=["one","two"]`, `color=#FF0000FF`, the late-mounted wrapper and the raw "set after insert" element all give the correct `FormData` value.

Unit tests: `utils/form/__test__/field-form-association.spec.ts` (helper), plus a load-time `setFormValue` spec in the textarea, text-field and tag-field form specs. The forms suites pass (157 suites, 2734 tests). Adding the call to `bds-number-field` breaks an existing test that expects exactly one `setFormValue` call, which is why it was left out.

**Open question (not investigated, left for the new ticket):** other form-associated components (checkbox, radio, slider, file picker, select) were not tested for the same gap. They may be affected if they only register the value in `formAssociatedCallback` and a `@Watch`. Check each in the React repro (`examples/react-testapp/src/App.tsx`) with an initial value, reading `FormData` without touching the field.

---

## Additional Context

- Regression: No (pre-existing).
- Related: EOA-21149 execution report, defect W1 (React/Vue parity).
