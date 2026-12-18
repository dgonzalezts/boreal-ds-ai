# Failure-Mode Catalog — bds-text-editor

Created 2026-11-19 with the component specs (EOA-18739 T8), audited against `bds-text-editor.tsx` at `14e14297`, not against the plan's list. The core helper specs (serializer, counter, plugins) predate this file and are not re-audited here.

Spec files: `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.{basics,a11y,events,form,validation,toolbar,labels,insertion,emoji,emoji-reset,link-transform,line-breaks}.spec.ts`. Rows FM-TE-15 to FM-TE-26 (the Emoji tool) were added on 2026-12-01 after a cold audit of `bds-text-editor.tsx` (`handleEmoji*`, `renderEmojiTool`, `renderEmojiPopover`, `setupEmojiPicker`, `syncEmojiAnchor`, the `emojiOpen` resets in `onEditableChange` and `onToolbarChange`), not from the plan's list. Rows FM-TE-30 to FM-TE-38 (the `linkTransform` prop) were added on 2026-12-01 after a cold audit of the uncommitted `insertLink`, `submitLink`, `runLinkTransform`, `resetLinkTransform`, `handleLinkInsertAsIs` and `focusLinkField` code. Rows FM-TE-39 to FM-TE-60 (T11 keyboard, return path and announcements, forced colours, T32 effect at editor level, T31 and the `\r\n` value paths) were added on 2026-12-02 after a cold audit of `handleToolbarShortcut`, `handleToolbarEscape`, `toolbarItems`, `hasExpandedTool`, `attachKeyboard`, `trackRemaining`, `announceLimitReached`, `closeLinkPopover` and `normalizeValue` at `2cf1506d` plus the uncommitted T31 change.

---

### FM-TE-01 | Hiding the link tool after it rendered threw from `componentDidRender`

- **ID:** FM-TE-01
- **Category:** race-timing
- **Risk:** every runtime `readOnly = true` (or a `toolbar` change that drops `link`) logged `TypeError: Cannot read properties of null (reading 'setAnchorElement')` and left the render lifecycle in an error state
- **Input that reveals it:** mount with the default toolbar, then set `readOnly = true` (or `toolbar = 'fields'`, `''`, `null`)
- **Observed current behavior:** `syncLinkAnchor` now returns early when `linkButton` or `linkPopover` is `undefined` or `null` (Stencil calls `ref` callbacks with `null` when the toolbar unmounts); fixed after the audit
- **Recommended contract:** toggling `readOnly` or `toolbar` after mount never throws and hides the toolbar or the dropped tool; showing the toolbar again anchors the popover to the new link tool
- **Contract status:** confirmed
- **Why it matters:** edit/view mode toggles are a normal consumer flow; same bug class as `stencil-ref-null-on-removal-defeats-undefined-guard`
- **Covered by:** `__test__/bds-text-editor.basics.spec.ts::'hides the toolbar without throwing when read-only is set after mount'`, `::'hides the link tool without throwing when the toolbar prop drops it after mount'`, `::'hides the toolbar without throwing when the toolbar prop is emptied after mount'`, `::'hides the toolbar without throwing when toolbar becomes %s after mount'`, `::'shows the toolbar again after read-only is turned off'`, `::'anchors the link popover to the new link tool after the toolbar is shown again'`

### FM-TE-02 | `valueChange` for values set by the app

- **ID:** FM-TE-02
- **Category:** equivalence
- **Risk:** a Vue `v-model` or a consumer listener must stay in sync with every value change, while `bdsInput` and `bdsChange` must stay user-only
- **Input that reveals it:** `el.value = 'x'` after mount; `formResetCallback()`; fields arriving after the value
- **Observed current behavior:** `onValueChange` always ends in `this.valueChange.emit(normalized)`; `bdsInput` and `bdsChange` are not emitted for app-set values
- **Recommended contract:** `valueChange` is the wrapper-sync event and fires once per actual value change, including app-set values (with the normalised payload, `''` for nullish) and form resets; it does not fire when the value is unchanged (same value set, value equal to what the user just typed, reset at the default, `fields` arriving after the value). `bdsInput` and `bdsChange` never fire for app-set values.
- **Contract status:** confirmed (ruled by the user)
- **Why it matters:** wrappers must receive their own writes back as the sync signal; consumers listening to `bdsInput`/`bdsChange` must only see user edits
- **Covered by:** `__test__/bds-text-editor.events.spec.ts` describe block "valueChange for values set by the app" (all tests) and "values set by the app"

### FM-TE-03 | `aria-invalid` while the visual error is suppressed

- **ID:** FM-TE-03
- **Category:** component-contract-bypass
- **Risk:** a disabled or read-only editor with `error` or a failed validation announced itself as invalid with no visual error
- **Input that reveals it:** `error = true` with `disabled = true` or `readOnly = true`
- **Observed current behavior:** `buildEditableAttributes` now sets `aria-invalid` only when `state.effectiveError && this.isEditable`, matching `showError`; fixed after the audit
- **Recommended contract:** `aria-invalid="true"` is present only while the editor is editable (not disabled, not read-only) and `error` is true or the last validation failed; toggling `disabled`, `readOnly` or the form disabled state at runtime adds and removes it; `aria-disabled` and `aria-readonly` are unaffected
- **Contract status:** confirmed (ruled by the user)
- **Why it matters:** the accessible state must match the visual state
- **Covered by:** `__test__/bds-text-editor.a11y.spec.ts` describe block "invalid state while not editable" (all tests) and "state attributes"

### FM-TE-04 | `insertText` with an empty string or a non-string

- **ID:** FM-TE-04
- **Category:** null-empty
- **Risk:** consumers calling `insertText('')` or `insertText(undefined)` from a slotted tool
- **Observed current behavior:** `insertPlainText` returns `false` for non-strings; `buildTextInsertion` returns `null` for `''` so the method resolves `false`
- **Recommended contract:** `insertText('')` and any non-string resolve `false`, insert nothing, leave a selection untouched, emit no `bdsInput` or `valueChange`, move no focus and never throw; a later valid insertion still works
- **Contract status:** confirmed (ruled by the user)
- **Covered by:** `__test__/bds-text-editor.toolbar.spec.ts` describe block "insertText method" ('resolves false and inserts nothing for an empty string', 'keeps the selected text when the inserted string is empty', 'does not emit input events or move focus for an empty string', 'resolves false without throwing and inserts nothing for the non-string %j', 'does not emit input events or move focus for a non-string', 'still inserts the next valid text after an empty string was rejected'); helper level: `__test__/bds-text-editor.insertion.spec.ts::'returns null for an empty string'`

### FM-TE-05 | Repeated and nullish `toolbar` ids

- **ID:** FM-TE-05
- **Category:** equivalence
- **Observed current behavior:** `parseToolbar` keeps one copy of a repeated tool, keeps repeated dividers (collapsed later) and reads a nullish `toolbar` as `''`
- **Recommended contract:** a repeated tool id renders one tool (`link,link` renders one Link and one popover, `fields,fields` one Fields dropdown) with no warning; a `null` `toolbar`, or `null`/`undefined` set after mount, is treated as `''` (no toolbar unless slotted content, no warning, no throw). An `undefined` at creation is an unset Stencil prop and keeps the default `emoji,link`; that is framework behaviour, not part of this contract.
- **Contract status:** confirmed (ruled by the user)
- **Covered by:** `__test__/bds-text-editor.basics.spec.ts` describe block "toolbar parsing" (the repeated-id rows of the parsing table, 'renders a single link tool and a single popover when the link id is repeated', 'renders a single Fields tool when the fields id is repeated', 'does not warn when a tool id is repeated', 'renders no toolbar when toolbar is null', 'shows only the slotted tool when toolbar is null', 'does not warn when toolbar is null', 'hides the toolbar without throwing when toolbar becomes %s after mount')

### FM-TE-06 | Link submit while the editor became disabled or read-only with the popover open

- **ID:** FM-TE-06
- **Category:** component-contract-bypass
- **Observed current behavior:** `submitLink` skips the insert when not editable, inserts nothing, shows no error and closes the popover
- **Recommended contract:** if the editor becomes disabled or read-only while the link popover is open (or while the URL is being sanitised), submitting inserts nothing, shows no error, moves no focus and closes the popover (a read-only editor has already unmounted it); the submit guard is released so a later submit works
- **Contract status:** confirmed (ruled by the user)
- **Covered by:** `__test__/bds-text-editor.toolbar.spec.ts` describe block "link submission after the editor stops being editable" (all tests)

### FM-TE-07 | An app-set value while focused counts as a change on blur

- **ID:** FM-TE-07
- **Category:** race-timing
- **Observed current behavior:** `commitBlur` compares `value` with `_valueAtFocus`, so `el.value = 'x'` between focus and blur emits `bdsChange`
- **Recommended contract:** a value set by the app between focus and blur counts as a change on blur: `bdsChange` fires once with the current value (same comparison as `bds-text-field`); no `bdsChange` fires when the value at blur equals the value at focus, however it got there; each focus takes a fresh baseline
- **Contract status:** confirmed (ruled by the user)
- **Covered by:** `__test__/bds-text-editor.events.spec.ts` describe block "bdsChange for values set between focus and blur" (all tests)

### FM-TE-08 | Duplicated `bds-text-field` and `bds-dropdown` events leaking out of the composite

- **ID:** FM-TE-08
- **Category:** component-contract-bypass
- **Risk:** the URL field's `bdsInput`, `bdsChange`, `bdsFocus`, `bdsBlur`, `bdsValidationChange`, `valueChange` and the dropdown's `bdsChange` reach consumers as editor events
- **Observed current behavior:** each is stopped (`:381-386`, `:455-459`, `:828-842`)
- **Recommended contract:** none of them reach the host
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.toolbar.spec.ts::'does not let %s from the URL field reach the editor listeners'`, `::'does not let the dropdown choice leak out as an editor change event'`

### FM-TE-09 | Blur decided from a null `relatedTarget`

- **ID:** FM-TE-09
- **Category:** race-timing
- **Risk:** spurious `bdsBlur`/`bdsChange`/validation when a field is inserted, the popover closes or focus is handed back
- **Observed current behavior:** `handleFocusOut` (`:395-407`) defers to `settleFocus` after one frame; `focusEditorLater` (`:588-597`) suppresses it while a refocus is pending
- **Recommended contract:** nothing is emitted when focus returns inside the host; one `bdsBlur` after one frame when it really left; nothing after the host is removed; repeated focusouts decide once
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.events.spec.ts` describe blocks "focus leaving without a related target" and "focus returning after an insertion"; `bds-text-editor.validation.spec.ts::'does not validate when focus leaves with no related target and returns'`

### FM-TE-10 | Limit boundary for insertions

- **ID:** FM-TE-10
- **Category:** boundary
- **Observed current behavior:** `fitsWithinLimit` (`insertion.ts:33-38`) accepts a result equal to the limit and any insertion that lowers the count; the Fields options use `length > space`
- **Recommended contract:** at the limit fits, one over does not, over-limit documents accept only reductions; the Fields option is disabled exactly when its length exceeds the space left
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.toolbar.spec.ts` (insertText, insertField, Fields tool options, link insertion) and `bds-text-editor.insertion.spec.ts`

### FM-TE-11 | Nullish and non-array `fields`, nullish `value`

- **ID:** FM-TE-11
- **Category:** null-empty
- **Observed current behavior:** nullish `fields` is `[]` with no warning; any other non-array warns once per change; `null`/`undefined` `value` is `''` at mount and after mount
- **Recommended contract:** as observed (plan T5 research pass)
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.form.spec.ts` describe blocks "nullish values" and "fields"

### FM-TE-12 | Double submit of the link form

- **ID:** FM-TE-12
- **Category:** race-timing
- **Observed current behavior:** `linkSubmitting` blocks a second submit while the sanitiser promise is pending
- **Recommended contract:** one insertion per pending submit; a later submit works
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.toolbar.spec.ts::'inserts a URL only once when Insert is activated twice before the first insertion settles'` and `::'allows a second insertion after the first one settled'`

### FM-TE-13 | Runtime change of `fieldsButton`, `labels` and `fields`

- **ID:** FM-TE-13
- **Category:** equivalence
- **Observed current behavior:** the trigger, the toolbar texts and the chip prefix follow the props after mount; an invalid `fieldsButton` falls back to `icon` with a warning
- **Recommended contract:** as observed (T5, T13)
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.toolbar.spec.ts` "Fields button display", `bds-text-editor.labels.spec.ts` "reactive changes"

### FM-TE-14 | Pointer press state

- **ID:** FM-TE-14
- **Category:** component-contract-bypass
- **Observed current behavior:** `--pressed` is set on a primary press in the editable only while editable, and cleared by window `pointerup`/`pointercancel` and by disconnect, which also removes both window listeners
- **Recommended contract:** as observed (T7 ruling 9)
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.events.spec.ts` describe block "pressed state"

---

## Emoji tool

Environment notes that shaped `bds-text-editor.emoji.spec.ts` and `bds-text-editor.emoji-reset.spec.ts`:

- `bds-emoji-picker` is not registered in the specs. It is an inert element, `setFocus` is defined on `HTMLElement.prototype` for the duration of each test, and the picker's own `@Listen` stoppers are absent, so the editor's shield is the only thing stopping the picker events. A registered picker would stop `bdsBlur`, `bdsChange`, `bdsFocus` and `bdsValidationChange` itself and hide a missing shield.
- Element methods of the registered `bds-popover` are read-only on the element and run one microtask after the call, so calls are recorded by spying on `BdsPopover.prototype` (recording `this.el`) and the test awaits `waitForChanges()` before asserting.
- Removing a registered `bds-popover` that holds a conditionally rendered child (an open picker) hangs mock-doc in an endless loop; the same sequence is correct in Chromium (verified against the dev server: open picker, `readOnly = true`, `readOnly = false`, reopen, `toolbar = 'link'`, `toolbar = 'emoji,link'`). The two removal scenarios live in `bds-text-editor.emoji-reset.spec.ts`, which leaves `BdsPopover` out of the registered components and stubs its methods. A failing assertion that prints a mock-doc element also hangs Jest, so DOM nodes are compared by identity inside `expect(a === b)`.

### FM-TE-15 | The Emoji tool renders where it is listed

- **ID:** FM-TE-15
- **Category:** equivalence
- **Risk:** the tool missing, doubled, or placed against the `toolbar` order; a popover mounted without a tool (or the reverse)
- **Input that reveals it:** `emoji`, `emoji,link`, `link,emoji`, `emoji,|,link`, `emoji,emoji`, `emoji` with a slotted tool, `toolbar` changed after mount, `readOnly`
- **Observed current behavior:** `toolSegments` keeps `emoji` like `link`; `renderEmojiPopover` is mounted only when the toolbar is visible and a segment holds `emoji`; the emoji popover precedes the link popover in the DOM
- **Recommended contract:** the tool renders once, in listed order, with exactly one popover; never when read-only or not listed; it survives toolbar changes that still list it
- **Contract status:** confirmed (plan T9 acceptance criteria)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "rendering" (all tests); `bds-text-editor.basics.spec.ts::'renders toolbar "%s" with %j fields as %j'` (the emoji rows), `::'places one divider between the emoji tool and the slotted tools'`, `::'hides the toolbar when it has no renderable tools and no slotted content'`

### FM-TE-16 | Button label, icon and disclosure

- **ID:** FM-TE-16
- **Category:** equivalence
- **Risk:** an unnamed icon-only button for assistive technology, or a label that ignores `labels`
- **Input that reveals it:** no `labels`, `labels.insertEmoji`, partial `labels`, `labels` changed or cleared after mount
- **Observed current behavior:** `label={labels.insertEmoji}` with `DEFAULT_TEXT_EDITOR_LABELS.insertEmoji = 'Insert emoji'`; `disclosure` is set; the icon is `ICONS.EmojiCircle` with `aria-hidden="true"` in the `icon` slot
- **Recommended contract:** the button is named by `insertEmoji` (default "Insert emoji", overridable, other keys unaffected), shows the disclosure indicator and a decorative icon
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "button" (all tests); `bds-text-editor.labels.spec.ts` (defaults, partial overrides, every key, reactive changes, cleared labels); `bds-text-editor.a11y.spec.ts::'names the emoji tool'`, `::'hides the emoji tool icon from assistive technology'`

### FM-TE-17 | Disabled when there is no room left

- **ID:** FM-TE-17
- **Category:** boundary
- **Risk:** a button that opens a picker whose every pick is rejected, or one that stays locked after room is freed
- **Input that reveals it:** `charCount` 10 with 9, 10 and 12 characters; no limit with 500 characters; typing to the limit then shrinking; `charCount` removed; disabled editor; form-disabled editor
- **Observed current behavior:** `disabled = isDisabled || (charCount > 0 && currentCharCount >= charCount)`, re-evaluated on every render; the popover is disabled with the editor only
- **Recommended contract:** disabled exactly when the editor is disabled, or a limit is set and the text has reached or passed it; enabled with one character of room, with no limit and with an empty editor; the link tool is not affected by the limit
- **Contract status:** confirmed (plan T9: "The button is disabled when no space is left")
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "disabled state" (all tests)

### FM-TE-18 | The picker is mounted only while the popover is open

- **ID:** FM-TE-18
- **Category:** race-timing
- **Risk:** the emoji data loading for every editor on the page, or a picker (and its stale search text and tab) surviving a close
- **Input that reveals it:** mount, open, close, reopen, unrelated re-render while open, `bdsOpen`/`bdsClose` from the link popover
- **Observed current behavior:** `{this.emojiOpen && <bds-emoji-picker>}`; `emojiOpen` follows only `bdsOpen`/`bdsClose` whose `target` is the emoji popover; each open creates a new picker
- **Recommended contract:** no picker before the first open or after a close; a new picker per open; the picker is not recreated by re-renders; the link popover's events never change it
- **Contract status:** confirmed (plan T9: the picker's data loads on first use)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "picker lifecycle" (all tests) and "popover events"

### FM-TE-19 | The open state resets when the editor stops being editable or the tool goes away

- **ID:** FM-TE-19
- **Category:** component-contract-bypass
- **Risk:** a picker reappearing already open, or still able to insert, after the editor was disabled, made read-only or lost the tool
- **Input that reveals it:** open picker, then `disabled`, `readOnly`, form disabled, `toolbar` without `emoji`, `toolbar` emptied; then the reverse
- **Observed current behavior:** `onEditableChange` and `onToolbarChange` set `emojiOpen = false`; a toolbar change that still lists `emoji` leaves it open
- **Recommended contract:** the picker unmounts and stays unmounted after the editor is editable again or the tool is listed again; a toolbar change that keeps the tool, or an unrelated prop, leaves an open picker alone
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "picker lifecycle" ('unmounts the picker and stays closed when the editor becomes disabled', '...when the form disables the editor', 'keeps the picker mounted when the toolbar changes but still lists the emoji tool', 'keeps the picker mounted when an unrelated prop changes'); `bds-text-editor.emoji-reset.spec.ts` (read-only and toolbar removal, which need the registered popover left out; see the environment notes)

### FM-TE-20 | The picker is configured and focused through the editor

- **ID:** FM-TE-20
- **Category:** equivalence
- **Risk:** a picker in the wrong language, focus not moved into it on open, or focus requested again on every render
- **Input that reveals it:** `emojiLocale` `en`, `es`, `fr`, changed after mount; re-renders while open; open, close, open
- **Observed current behavior:** `locale={this.emojiLocale}`; `checkPropValues` warns and falls back to `en` for invalid values both at load and after mount; `setupEmojiPicker` calls `setFocus()` once per created picker (the ref is a stable function) and registers the shield listeners once per picker
- **Recommended contract:** `emojiLocale` defaults to `en`, is forwarded (including changes while open), an invalid value falls back to `en` with a warning, and each picker is asked for focus exactly once, when it is created
- **Contract status:** confirmed (plan T9: "which gets `setFocus()` on open")
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "picker setup" (all tests)

### FM-TE-21 | Popover anchoring and toggling

- **ID:** FM-TE-21
- **Category:** race-timing
- **Risk:** a popover anchored to a removed button, to the link tool, or re-anchored on every render; a click that toggles the wrong popover or leaks out as `bdsClick`
- **Input that reveals it:** re-renders, `toolbar` changed to add the tool after mount, tool click
- **Observed current behavior:** `syncEmojiAnchor` anchors once per button instance and re-anchors to a new button; the popover is `managed`, `behavior="dialog"`, `placement="bottom-start"`, `width="auto"`, `floatingOptions={ hideArrow: true }`; the click handler stops the event and toggles only the emoji popover
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T9)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "popover" (all tests); `bds-text-editor.basics.spec.ts::'anchors the link popover to the new link tool after the toolbar is shown again'` (both tools); `bds-text-editor.toolbar.spec.ts::'anchors the popover to the link tool once and keeps it across re-renders'`

### FM-TE-22 | Picking an emoji

- **ID:** FM-TE-22
- **Category:** boundary
- **Risk:** the emoji lost or doubled, inserted away from the caret, miscounted against the limit, or the popover left open with focus stranded
- **Input that reveals it:** pick with the cursor mid-text, at the end, empty document, a two-code-point emoji, the limit one short, the limit reached, a pick of `''`; pick, close, reopen, pick
- **Observed current behavior:** `handleEmojiSelect` stops the event, calls `insertPlainText(detail.emoji)` (which refocuses after two frames on success), refocuses itself when the insertion is rejected, and always calls `closePopover` on the emoji popover
- **Recommended contract:** the emoji lands at the cursor and counts as one character; one `bdsInput` and one `valueChange`; the popover closes and focus returns to the editor once, whether the text was inserted or rejected (does not fit, empty string, same as `insertText`); the selection event never reaches the host
- **Contract status:** confirmed (plan T9; the rejected case follows FM-TE-04 and FM-TE-10)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "picking an emoji" (all tests)

### FM-TE-23 | Escape in the picker

- **ID:** FM-TE-23
- **Category:** component-contract-bypass
- **Risk:** Escape leaving the popover open, closing an enclosing popover or dialog as well, or leaving focus in the closed popover
- **Input that reveals it:** Escape on the picker and on a control inside it; Enter, ArrowDown, Tab and a letter on the picker
- **Observed current behavior:** `handleEmojiKeyDown` handles only `Escape`: `preventDefault`, `stopPropagation`, refocus after two frames, `closePopover`; other keys are untouched
- **Recommended contract:** Escape closes the emoji popover, is consumed, inserts nothing and returns focus without a blur; every other key passes through unchanged
- **Contract status:** confirmed (plan T9 and T25)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe block "Escape in the picker" (all tests)

### FM-TE-24 | Popover events from other targets and picker events leaking out

- **ID:** FM-TE-24
- **Category:** component-contract-bypass
- **Risk:** an inner popover's `bdsOpen`/`bdsClose` toggling the editor's picker; the picker's `bdsInput`, `bdsFocus`, `bdsBlur`, `bdsChange`, `bdsValidationChange` or `valueChange` reaching consumers as editor events, or `bdsOpen`/`bdsClose`/`bdsEmojiSelect` leaking out
- **Input that reveals it:** the same events dispatched from the emoji popover, the picker, an element inside the picker and the link popover
- **Observed current behavior:** `handleEmojiOpen` and `handleEmojiClose` stop every event and change `emojiOpen` only when `event.target` is the emoji popover; `setupEmojiPicker` adds a stopper for the six shielded names to each picker
- **Recommended contract:** only the emoji popover's own events change the state; none of these events reaches a listener on the host, before or after a re-render, from the picker or from a control inside it
- **Contract status:** confirmed (same contract as FM-TE-08)
- **Covered by:** `bds-text-editor.emoji.spec.ts` describe blocks "popover events" and "events from the picker" (all tests)

### FM-TE-25 | The picker stays open and unchecked when room runs out

- **ID:** FM-TE-25
- **Category:** race-timing
- **Risk:** the tool is disabled by the limit, but a popover that is already open stays open, and the pick that follows is rejected
- **Input that reveals it:** open the popover, then fill the text to `charCount` from the app (`el.value = ...`) or lower `charCount`
- **Observed current behavior:** nothing closes the popover when the button becomes disabled; the next pick fails to fit and then closes the popover and refocuses (FM-TE-22)
- **Recommended contract:** (a) leave the popover open; the pick that does not fit is rejected, then closes the popover and refocuses the editor (FM-TE-22). Option (b), closing it as soon as no room is left, was rejected
- **Contract status:** confirmed (decision, user, 2026-12-04)
- **Why it matters:** the user can see a pick do nothing; the rejected pick still closes the popover and returns focus
- **Covered by:** bds-text-editor.emoji-limit.spec.ts describe block "when room runs out while the picker is open" (all tests)

### FM-TE-26 | A pick event with a missing detail

- **ID:** FM-TE-26
- **Category:** null-empty
- **Risk:** `handleEmojiSelect` reads `event.detail.emoji` before any guard; a `bdsEmojiSelect` without a `detail` throws a `TypeError` and leaves the popover open
- **Input that reveals it:** `new CustomEvent('bdsEmojiSelect', { bubbles: true })` on the picker (a stand-in for a future picker or a consumer replacing it)
- **Observed current behavior:** throws before `closePopover`; a detail whose `emoji` is `undefined` is rejected by `insertPlainText` and the popover closes
- **Recommended contract:** (a) as today: no guard. The editor renders its own `bds-emoji-picker`, which always sends a detail, and consumers cannot replace it. Option (b), guarding the detail, was rejected. Revisit if the editor ever accepts a consumer-supplied picker
- **Contract status:** confirmed (decision, user, 2026-12-04)
- **Why it matters:** only reachable with a non-conforming picker, which the editor does not allow today
- **Covered by:** none; no spec, because the input cannot occur with the picker the editor renders

### FM-TE-27 | Both tool popovers open at once

- **ID:** FM-TE-27
- **Category:** race-timing
- **Risk:** the Emoji and Link popovers open together, overlapping, with two focus targets
- **Input that reveals it:** open the emoji popover, then click the Link tool (and the reverse)
- **Observed current behavior:** browser QA (Chromium and WebKit, 2026-12-01): the popovers are mutually exclusive; opening one closes the other through `bds-popover`'s focus-outside rule
- **Recommended contract:** rely on `bds-popover`; the editor adds no handling
- **Contract status:** confirmed
- **Why it matters:** two overlapping popovers would have two focus targets; covered by the browser QA only, since the spec environment does not model the focus-outside rule

### FM-TE-28 | Tab out of the picker

- **ID:** FM-TE-28
- **Category:** component-contract-bypass
- **Risk:** focus trapped in the open popover, or leaving it without the popover closing
- **Input that reveals it:** Tab and Shift+Tab from the picker's search field and from its grid
- **Observed current behavior:** the editor has no Tab handling. Browser QA (Chromium and WebKit, 2026-12-01): Tab from the last grid cell closes the popover and lands on the editor's own Emoji button; Shift+Tab from the first tab closes it and lands in the editor with the caret kept
- **Recommended contract:** accepted by the user on 2026-12-01 as it behaves; no editor handling
- **Contract status:** confirmed
- **Why it matters:** keyboard users; the behaviour is decided by `bds-popover` and the browser, not the editor, so it needs a browser check rather than a unit test

### FM-TE-29 | Disabling the editor while the picker is open

- **ID:** FM-TE-29
- **Category:** state-transition
- **Risk:** an empty open popover stays over the text after the editor is disabled, read-only, or loses the emoji tool
- **Input that reveals it:** open the picker, then set `disabled` in code
- **Observed current behavior:** `closeEmojiPicker()` resets `emojiOpen` and closes the popover once, and only when it was open
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.emoji.spec.ts`: `'closes the emoji popover once when the editor becomes disabled while it is open'`, `'does not close the emoji popover when the editor becomes disabled while it is closed'`; `bds-text-editor.emoji-reset.spec.ts` for read-only and toolbar changes
- **Why it matters:** the first browser QA found it; the playground button hid it because the click counts as an outside click


## Link transform

### FM-TE-30 | The transform replaces the link only when it resolves to a usable string

- **ID:** FM-TE-30
- **Category:** equivalence
- **Risk:** a consumer's shortener that rejects, throws, or resolves to something else must never insert garbage (`undefined`, `42`, `[object Object]`) or lose the user's URL
- **Input that reveals it:** `linkTransform` that rejects; throws synchronously; resolves to `''`, whitespace, `undefined`, `null`, a number, an object
- **Observed current behavior:** `runLinkTransform` wraps the call in `Promise.resolve().then(...)`, accepts only a `string` whose `trim()` is not empty, and otherwise stores the sanitised URL as the fallback and shows the alert plus the Insert as is button; nothing is inserted and the popover stays open
- **Recommended contract:** as observed; a non-function `linkTransform` behaves as if unset
- **Contract status:** confirmed
- **Why it matters:** the loading state must always end and the user must always have a way forward
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: `'shows the alert and the Insert as is button when the transform %s'` (8 cases), `'inserts the sanitised URL unchanged when linkTransform is %j'`

### FM-TE-31 | The too-long check applies to the inserted text, not the typed URL

- **ID:** FM-TE-31
- **Category:** boundary
- **Risk:** a shortener that returns a longer URL pushes the text past `charCount`, or a URL that does not fit is refused although its short form would
- **Input that reveals it:** `charCount` between the short and the long length; transformed result one character over and exactly at the space left
- **Observed current behavior:** the original is not measured when a transform exists; `insertLink` measures the transformed text (and, for Insert as is, the sanitised original) through `insertPlainText`; on failure it sets `linkTooLong`, inserts nothing and keeps the popover open
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** the counter and form validation depend on the limit being enforced at insertion
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: describe "too-long check" (all tests), `'applies the too-long check to the original and inserts nothing'`, `'accepts an original that fills the space left exactly'`

### FM-TE-32 | Double submission while the transform runs

- **ID:** FM-TE-32
- **Category:** race-timing
- **Risk:** two Insert clicks or two Enter presses call the (possibly billable) transform twice and insert two links
- **Input that reveals it:** Insert clicked twice, Enter pressed while pending, Insert as is clicked twice
- **Observed current behavior:** `linkSubmitting` ignores `submitLink` calls until the first settles; `linkFallbackUrl` is cleared on the first Insert as is click; Enter still calls `preventDefault`
- **Recommended contract:** one transform call and one insertion per submission; the Insert button shows `loading` while pending
- **Contract status:** confirmed
- **Why it matters:** duplicate links in a message are visible to the end customer
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: `'ignores extra Insert clicks while pending and inserts once'`, `'ignores Enter in the URL field while pending but still prevents the default'`, `'shows the Insert button as loading until the transform settles'`, `'inserts only once when the button is activated twice'`

### FM-TE-33 | Stale transform results

- **ID:** FM-TE-33
- **Category:** race-timing
- **Risk:** a late result inserts a link the user no longer wants: into a closed popover, after editing the URL, after the editor became disabled or read-only, or after the editor left the page
- **Input that reveals it:** resolve or reject the transform after `bdsClose`, `bdsOpen`, a URL edit (also back to the same text), `disabled`/`readOnly = true` (also reverted), `remove()`, or Escape; and after an overlapping newer call
- **Observed current behavior:** `resetLinkTransform` bumps `linkRequest` and clears `linkPending` and `linkSubmitting` on close, open, URL edit, editor not editable and disconnect; `runLinkTransform` drops a result whose request, editability or URL no longer match; a URL edited while the URL is still being sanitised skips the transform
- **Recommended contract:** a result is used only if nothing changed since the call started; editing the URL while pending unlocks Insert; only the newest call can insert, whatever the settle order
- **Contract status:** confirmed
- **Why it matters:** the transform is the only async step in the editor and the user can act during it
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: describes "stale results", "pending" (overlapping and unlock tests) and "Escape while pending"

### FM-TE-34 | Failure state lifetime

- **ID:** FM-TE-34
- **Category:** race-timing
- **Risk:** the alert or Insert as is button of an earlier URL stays visible and inserts a URL the user replaced
- **Input that reveals it:** after a failure: edit the URL, close, reopen, become read-only, or click Insert again; use a stale reference to the old button
- **Observed current behavior:** `linkTransformFailed` and `linkFallbackUrl` are cleared by every reset and at the start of a retry; Insert again calls the transform again with the same sanitised URL; the fallback is also cleared after use
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** Insert as is bypasses the transform on purpose, so it must never apply to a different URL
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: describes "failure state reset", "retry", "insert as is" (`'does nothing from a stale button after a retry started'`)

### FM-TE-35 | Link texts and focus

- **ID:** FM-TE-35
- **Category:** equivalence
- **Risk:** untranslated failure text for non-English consumers; keyboard focus lost on the disabled-looking loading button
- **Input that reveals it:** `labels` with and without `insertLinkAsIs` and `linkTransformError`; focus calls around a transform
- **Observed current behavior:** the alert is a `role="alert"` helper in error state; both keys fall back to English and update on a `labels` change; `focusLinkField` runs one frame after the popover opens, when a transform starts and when it fails, but not for an invalid URL or a stale failure
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** screen readers announce the alert; the focus keeps the user in the URL field
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: describe "labels" and "URL field focus"; `bds-text-editor.labels.spec.ts`: `'shows the overridden link transform texts'`, `'shows the English link transform texts'`

### FM-TE-36 | The transformed URL is not sanitised again

- **ID:** FM-TE-36
- **Category:** equivalence
- **Risk:** the transform can return a scheme the sanitiser rejects (`javascript:alert(1)`) and it is inserted
- **Input that reveals it:** `linkTransform` resolving to `'javascript:alert(1)'`
- **Observed current behavior:** `insertLink(transformed)` inserts the text as is; verified in a scratch run (value is `javascript:alert(1)`). The text is inserted as plain text, not as a link node
- **Recommended contract:** pending. Options: (a) trust the consumer's transform, as today; (b) sanitise the result and treat a blank URL as a failure
- **Contract status:** confirmed (accepted by the user on 2026-12-01: the result is inserted as plain text, never as an href; document it for consumers)
- **Why it matters:** the consumer owns the transform, but the editor owns the rule that only sanitised URLs enter the text; no test is written until ruled

### FM-TE-37 | A padded transform result

- **ID:** FM-TE-37
- **Category:** boundary
- **Risk:** a result such as `' https://s.co/a '` is inserted with its spaces and counted against `charCount`
- **Input that reveals it:** `linkTransform` resolving to a string with leading or trailing whitespace
- **Observed current behavior:** the trimmed result is inserted (decided by the user on 2026-12-01 and fixed)
- **Recommended contract:** insert the trimmed result
- **Contract status:** confirmed
- **Covered by:** `bds-text-editor.link-transform.spec.ts`: `'inserts the transformed URL without the spaces around it'`
- **Why it matters:** stray spaces would end up in the sent message

### FM-TE-38 | Overlapping transform calls and a closed popover with no transform run

- **ID:** FM-TE-38
- **Category:** race-timing
- **Risk:** (a) editing the URL while pending starts a second transform call while the first one still runs, and the first cannot be cancelled, so a billable or stateful transform runs twice. (b) With a transform, a submit or a pending result that meets a disabled or read-only editor ends silently with the popover left open, where the version without a transform closes it
- **Input that reveals it:** (a) submit, edit the URL, submit again; (b) set `disabled` before or during the call and submit
- **Observed current behavior:** (a) both calls run, only the newest result is used (FM-TE-33); the transform gets no abort signal (accepted by the user on 2026-12-01). (b) a submit that meets a non-editable editor now closes the popover, as the plain path does (decided and fixed on 2026-12-01)
- **Recommended contract:** (a) accept concurrent calls; (b) close the popover
- **Contract status:** confirmed
- **Why it matters:** (a) cost and side effects of consumer code; (b) consistency with the existing contract for a disabled editor. Only the confirmed part, that the transform is not called and nothing is inserted, has a test: `bds-text-editor.link-transform.spec.ts`: `'does not call the transform when the editor is disabled'` and `'closes the link popover when the editor is disabled at submit time'`

## Toolbar keyboard access (T11)

### FM-TE-39 | Alt+F10 from the editable focuses the first enabled toolbar control

- **ID:** FM-TE-39
- **Category:** component-contract-bypass
- **Risk:** a keyboard user cannot reach the toolbar, or the shortcut moves focus while the editor cannot use it (disabled, read-only, no tools), or the browser's own Alt+F10 is swallowed for nothing
- **Input that reveals it:** Alt+F10 keydown on the editable with the default toolbar; the same with `disabled`, `readOnly`, `toolbar=""`, a slotted tool that is `disabled`, F10 without Alt, Alt+F9, Ctrl+F10, and from the link URL input
- **Observed current behavior:** `handleToolbarShortcut` (`bds-text-editor.tsx`) calls `rovingTabindex(items, 0)` and `preventDefault()` only when the target is inside the editable and `toolbarItems` is not empty; `toolbarItems` is empty when the editor is not editable or has no toolbar element; items inside `bds-list-menu`, `bds-popover` or `[hidden]` are dropped; the first item gets `tabindex="0"` and `focus()`, the others `-1`, even when another item held the tab stop
- **Recommended contract:** as observed; when nothing can be focused the key is left alone
- **Contract status:** confirmed
- **Why it matters:** WCAG 2.1.1; the shortcut is the only keyboard route into the toolbar from the text
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "toolbar keyboard access" > "Alt+F10 from the editable" (all tests)

### FM-TE-40 | A built-in tool disabled by the host is still treated as an enabled control

- **ID:** FM-TE-40
- **Category:** component-contract-bypass
- **Risk:** at the character limit the Emoji tool is disabled and is the first control, yet it kept the toolbar's only `tabindex="0"`. Tab could not enter the toolbar, and Alt+F10 set `tabindex="0"` on a disabled native button so focus went nowhere
- **Input that reveals it:** mount with `charCount: 2, value: 'ab'` and the default toolbar (Emoji first), real `bds-toolbar` and `bds-button`; press Alt+F10 on the editable; the same at `bds-toolbar` level with a disabled `bds-button` first
- **Observed current behavior:** `bds-button` does not reflect `disabled`, so the old selector clause `bds-button:not([disabled]) button` matched the inner `<button disabled>`. Fixed on 2026-12-02: `TEXT_EDITOR_TOOLBAR_ITEM_SELECTOR` and `ITEM_SELECTOR` in `bds-toolbar.tsx` are now `button:not([disabled]), input:not([disabled]), a[href], [role="button"]`. Now the disabled control gets no `tabindex` and the first enabled control holds the only `0`. Remaining observation: when the limit is reached after load, the Emoji button keeps the `tabindex="0"` it already had (the sync only touches enabled items), so a disabled button still carries a stale `0` next to the enabled holder; browsers skip a disabled button, so there is one effective Tab stop
- **Recommended contract:** the first enabled control gets focus and the tab stop (T11 acceptance criterion: "first enabled toolbar control"); a disabled control never receives the roving `tabindex`
- **Contract status:** confirmed
- **Why it matters:** the tool at the limit is exactly when the user most needs the other tools; the defect also affected `bds-toolbar` on its own
- **Covered by:** `bds-text-editor.a11y.spec.ts`: `'gives the only tab stop to the first enabled tool when the Emoji tool is disabled by the character limit'`, `'focuses the first enabled tool when the Emoji tool is disabled by the character limit'`, `'focuses the first enabled tool when the character limit is reached after the editor loaded'`; `bds-toolbar.roving-tabindex.spec.ts`, describe "bds-button items" (disabled first, no tabindex on a disabled button, all enabled, all disabled, holder disabled later). Five of these fail against the old selector (checked by restoring it temporarily)

### FM-TE-41 | Alt+F10 and Escape return from the toolbar to the editable

- **ID:** FM-TE-41
- **Category:** component-contract-bypass
- **Risk:** keyboard focus is trapped in the toolbar, or moved into a disabled editor, or the key leaks to the page (an enclosing dialog closes on the same Escape)
- **Input that reveals it:** Alt+F10 and Escape keydown on each toolbar control and on a slotted tool; the same with the editor disabled
- **Observed current behavior:** both keys call `preventDefault()` and `stopPropagation()` and `returnToEditor()`, which calls `adapter.focus()` only when `isEditable`; the roving tab stop is not changed
- **Recommended contract:** as observed (user decision 2026-12-01, option 3)
- **Contract status:** confirmed
- **Why it matters:** WCAG 2.1.2 (no keyboard trap); an enclosing `bds-modal` must not see the key
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describes "Alt+F10 from a toolbar control" and "Escape from a toolbar control" (the tests that return focus, prevent the default, stop the event and skip a disabled editor)

### FM-TE-42 | Escape is left alone when it belongs to something else

- **ID:** FM-TE-42
- **Category:** equivalence
- **Risk:** Escape returns focus to the text while the Fields menu or a tool popover is open, so the menu stays open, or the picker/link handlers run twice, or Escape inside the text is swallowed
- **Input that reveals it:** Escape on a control while the Emoji, Link or Fields trigger has `aria-expanded="true"`; with `aria-expanded="false"`; with `aria-expanded="true"` on an element outside the toolbar; Escape in the editable; Escape in the emoji picker; Escape in the link URL input
- **Observed current behavior:** `hasExpandedTool` looks for `[aria-expanded="true"]` anywhere inside the toolbar (any tool, not only the focused one) and then the host handler returns without touching the event; targets outside the toolbar (editable, picker, link form) are ignored by the host handler, so `handleEmojiKeyDown` and `handleLinkKeyDown` run alone: `closePopover` once, focus back after two frames, nothing synchronous
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** an open menu or popover must close first (T11 acceptance criterion); Escape in the text keeps its own meaning (upstream calls `preventDefault`, documented for T15)
- **Covered by:** `bds-text-editor.a11y.spec.ts`: describe "Escape from a toolbar control" (`it.each` "leaves Escape alone while %s is expanded", "leaves Escape alone while the Fields menu trigger is expanded", "returns focus again once the expanded tool collapses", "ignores an expanded element outside the toolbar") and describe "Escape elsewhere in the editor". Escape inside the emoji picker is also covered by `bds-text-editor.emoji.spec.ts`, describe "Escape in the picker"

### FM-TE-43 | The keyboard listener is attached in the capture phase and follows the connection

- **ID:** FM-TE-43
- **Category:** race-timing
- **Risk:** a toolbar control or an enclosing component handles Escape or Alt+F10 first; the listener keeps firing on a removed editor or is missing or duplicated after the editor moves in the DOM
- **Input that reveals it:** mount, remove, re-append; disable and enable
- **Observed current behavior:** `attachKeyboard` calls `keyboard.attach(this.el, { capture: true })` from `componentDidLoad` and, after a reconnect, from `connectedCallback` only when the editable host exists and the adapter is gone; `disconnectedCallback` calls `keyboard.detach()`; a prop change does not attach again
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** the capture phase is what lets the host stop the key before a control or an enclosing dialog sees it
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "toolbar keyboard access" > "keyboard listener lifecycle". Not asserted by behaviour: Stencil's `mock-doc` ignores both the `capture` option (listeners fire in bubble order) and the `AbortSignal` (a removed listener keeps firing), so the tests spy on `KeyboardController.attach` and `detach` instead; the real capture and detach behaviour is covered by the manual test

### FM-TE-44 | Emoji tool opens from the keyboard

- **ID:** FM-TE-44
- **Category:** equivalence
- **Risk:** a keyboard user cannot open the picker, or Enter/Space toggle twice, or a disabled tool opens
- **Input that reveals it:** Enter and Space keydown on the `bds-button` host and on its inner button (real `bds-button`); keyup; other keys; the limit reached; a disabled editor
- **Observed current behavior:** `bds-button` emits `bdsClick` on Enter or Space keydown through its own `KeyboardController`, the editor's `handleEmojiToggle` toggles only the emoji popover; no toggle on keyup, other keys, `disabled` or the limit. The `bdsClick` is emitted in a microtask, so a spec must await before asserting
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** WCAG 2.1.1
- **Covered by:** `bds-text-editor.emoji.spec.ts`, describe "opening from the keyboard". Focus returning after a pick or Escape was already covered by describes "picking an emoji" and "Escape in the picker"

### FM-TE-45 | Roving tab stop at the editor level (the `bds-toolbar` fix)

- **ID:** FM-TE-45
- **Category:** race-timing
- **Risk:** each tool is a separate Tab stop (or none is), because the toolbar resolved its items inside a host that had not hydrated and inherited `visibility:hidden`
- **Input that reveals it:** mount with the real toolbar; stub `getComputedStyle` so every node inside the editor computes `visibility:hidden`
- **Observed current behavior:** exactly one control has `tabindex="0"` and the other `-1`, also under the inherited-hidden stub; against the toolbar before commit 2cf1506d the same mount leaves both controls without a `tabindex` (checked by swapping the old source in temporarily)
- **Recommended contract:** exactly one `tabindex="0"` after load
- **Contract status:** confirmed
- **Why it matters:** WCAG 2.4.3; one Tab stop per toolbar
- **Covered by:** `bds-text-editor.a11y.spec.ts`: `'leaves exactly one toolbar control with tabindex 0'`, `'keeps exactly one tab stop while the host is not hydrated and its visibility is inherited as hidden'`. Not coverable at the editor level: the re-sync when a tool is added later (`mock-doc` has no `MutationObserver`); `bds-toolbar.roving-tabindex.spec.ts` covers it

## Live region (T11)

### FM-TE-46 | Live region markup

- **ID:** FM-TE-46
- **Category:** null-empty
- **Risk:** announcements are not spoken (`aria-live` missing or `assertive`), are read in pieces (`aria-atomic` missing), or are visible
- **Input that reveals it:** mount in each state (default, with footer, disabled, read-only)
- **Observed current behavior:** a `div.bds-text-editor__sr-only` with `aria-live="polite"` and `aria-atomic="true"` is the last child of the host, after the footer, always rendered and empty at rest
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** assistive technology only reports changes inside a region that already exists
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "live region" > "markup"

### FM-TE-47 | Remaining-characters announcement: threshold, wording, once

- **ID:** FM-TE-47
- **Category:** boundary
- **Risk:** the message is spoken on every key, never, at 21 instead of 20, with the wrong plural, or twice
- **Input that reveals it:** `charCount: 40`; typing to 19, 20, 35, 39 and 40 characters in one edit; typing 40 characters one at a time; `charCount` 0
- **Observed current behavior:** `trackRemaining(true)` announces `${remaining} ${word}` when `remaining <= 20`, the editor is armed, `remaining >= 0` and the text is not empty; the singular word is used for exactly 1 and the plural for 0 and every other number; after the announcement the editor is disarmed, so typing through the threshold gives exactly one announcement; no limit gives none
- **Recommended contract:** as observed (ADR 0025)
- **Contract status:** confirmed
- **Why it matters:** per-keystroke announcements are noise; the wording is localised through two keys
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "live region" > "remaining characters" (threshold, jump, singular, zero, "announces the threshold once while typing one character at a time up to the limit", the two no-limit tests, `insertText`). Not tested on its own: the `currentCharCount > 0` guard, because no sequence of edits reaches it (disarming makes `remaining <= 20` with an armed editor impossible at zero characters)

### FM-TE-48 | The announcement clears and re-arms

- **ID:** FM-TE-48
- **Category:** race-timing
- **Risk:** a stale message stays in the region and is read again; the threshold is announced only once per session
- **Input that reveals it:** cross the threshold, then edit once more; delete back above 20 remaining and cross again; stay at or below 20
- **Observed current behavior:** every accepted edit (`handleDocChange(false)`) first empties `announcement`, then `trackRemaining(true)` may set a new one; going back above 20 remaining re-arms; staying at or below 20 does not announce again
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** a region that is never emptied cannot announce the same text again
- **Covered by:** `bds-text-editor.a11y.spec.ts`: `'clears the announcement on the next accepted edit'`, `'clears the announcement when the next accepted edit deletes text'`, `'announces again after the count went back above 20 remaining and crossed again'`, `'does not announce again when the count stays at or below 20 remaining'`

### FM-TE-49 | Nothing is announced for changes the user did not make

- **ID:** FM-TE-49
- **Category:** equivalence
- **Risk:** a screen reader announces a count on page load, on a model update or on a form reset, which is noise the user did not cause
- **Input that reveals it:** mount at or below 20 remaining; set `value`, lower `charCount`, set `fields` (a chip counts as its declared length), `formResetCallback`, `formStateRestoreCallback`, each crossing the threshold
- **Observed current behavior:** `onValueChange`, `onFieldsChange`, `onLimitOptionsChange` and `componentWillLoad` call `trackRemaining(false)`, which updates the armed flag and never announces; `handleDocChange(true)` (external transaction) does the same
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** only user edits are announced (T11 acceptance criterion)
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "live region" > "changes that come from outside the editor"

### FM-TE-50 | The limit-reached announcement

- **ID:** FM-TE-50
- **Category:** boundary
- **Risk:** a blind user keeps typing into a full editor with no feedback, or hears the message on every blocked key, or hears it when no limit exists
- **Input that reveals it:** `charCount: 5`, value `abcde`, type `f`; type a four-character chunk over a three-character text; a deletion at the limit; repeated rejected inputs; an accepted edit between two rejections; `announceLimitReached` with `charCount` 0
- **Observed current behavior:** the limit plugin's `onLimitBlocked` sets `announcement` to `labels.limitReached` when a transaction is rejected and `charCount > 0`; a second rejected input sets the same string again, which does not re-render the region (checked with a render spy); the next accepted edit clears it, so a later rejection announces again; deletions are never rejected
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** the only non-visual signal that input is being dropped
- **Covered by:** `bds-text-editor.a11y.spec.ts`, describe "live region" > "limit reached" (all tests)

### FM-TE-51 | The remaining-characters announcement is silent for an editor that starts at or below 20 remaining

- **ID:** FM-TE-51
- **Category:** race-timing
- **Risk:** an editor that loads with 30 of 40 characters, or whose `value` is set from outside to 35, never announces "5 characters left" while the user types towards the limit; the user hears nothing until `limitReached` at the limit
- **Input that reveals it:** `charCount: 40`, `value` of 30 characters, then type; or set `el.value` to 35 characters, then type
- **Observed current behavior:** `trackRemaining(false)` disarms the editor when the load or the external change is already at or below 20 remaining, and only going back above 20 re-arms it, so the first typed characters announce nothing
- **Recommended contract:** decided: keep as is (2026-12-02); document in the editor MDX. The threshold is announced only when the user crosses it (option a); option (b), announcing on the first edit after a load or external change at or below 20 remaining, was not taken
- **Contract status:** decided: keep as is (2026-12-02); document in the editor MDX
- **Why it matters:** edit forms that load saved drafts near the limit are the common case; the user asked only for "no announcement on load or external changes", which both options respect
- **Covered by:** none; the behaviour is documented, not pinned by a test

### FM-TE-52 | Limit feedback for inputs that do not go through the editing keys

- **ID:** FM-TE-52
- **Category:** component-contract-bypass
- **Risk:** a paste that is cut at the limit, an emoji pick that does not fit, `insertText` and `insertField` calls that return `false`, and a link that is too long end silently for a non-visual user (the link shows a visible error, the others nothing)
- **Input that reveals it:** paste more text than the space left; pick an emoji at the limit; call `insertText` with text that does not fit
- **Observed current behavior:** `announceLimitReached` runs only from the limit plugin's `filterTransaction` rejection; `buildPasteTransaction` truncates and dispatches an accepted transaction, and `insert()` returns `false` before dispatching, so none of these announce (known gap recorded in the T11 status)
- **Recommended contract:** decided: keep as is (2026-12-02); document in the editor MDX. These paths stay silent (option a); announcing a truncated paste or a rejected emoji pick (option b) was not taken
- **Contract status:** decided: keep as is (2026-12-02); document in the editor MDX
- **Why it matters:** the paste case is the likeliest way to hit the limit with large text
- **Covered by:** none; the behaviour is documented, not pinned by a test

### FM-TE-53 | Announcement texts are localisable

- **ID:** FM-TE-53
- **Category:** equivalence
- **Risk:** English text for non-English consumers, a partial override that blanks the other keys, a plural built from the wrong key
- **Input that reveals it:** `labels` with all three keys (Spanish), with one key, with none, set after mount, cleared
- **Observed current behavior:** `mergedLabels` merges the overrides over `DEFAULT_TEXT_EDITOR_LABELS` at announcement time; `formatRemaining` picks the singular key for exactly 1 and the plural key otherwise; an announcement already shown is not rewritten when `labels` changes
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** ADR 0025
- **Covered by:** `bds-text-editor.labels.spec.ts`, describe "announcements" (all tests)

## Forced colours (T11)

### FM-TE-54 | Chips keep a visible border under forced colours

- **ID:** FM-TE-54
- **Category:** boundary
- **Risk:** under Windows High Contrast the chip border disappears, so a chip cannot be told from the text
- **Input that reveals it:** `@media (forced-colors: active)` on a document with a chip, selected and not selected
- **Observed current behavior:** `bds-text-editor.scss` sets `border: 1px solid CanvasText` on the chip and `border-color: Highlight` plus an outline on `.ProseMirror-selectednode` inside the forced-colours block (added in commit 10d2cc7f)
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** WCAG 1.4.11
- **Covered by:** none in specs, on purpose. A spec runs without any stylesheet and without a forced-colours media state, so only a text match on the SCSS file would be possible, which tests the source text and not the rendering. The check stays in the manual test (DevTools forced-colours emulation, T11) and T16/T18

## Link popover when the editor stops being editable (T31)

### FM-TE-55 | The open link popover closes and its state is discarded

- **ID:** FM-TE-55
- **Category:** component-contract-bypass
- **Risk:** the URL form stays open and usable on a disabled or read-only editor (found by the T10 browser QA), or a URL and an error typed before reappear when the editor is enabled again
- **Input that reveals it:** open the link popover (`bdsOpen`), type a URL, trigger an error, then set `disabled`, `readOnly` or the form disabled state
- **Observed current behavior:** `onEditableChange` calls `closeLinkPopover()`, which resets the transform state, and only when the popover is open clears `linkUrl` and `linkError` and calls `closePopover()` on the link popover once; the emoji popover is not touched; no focus request is made; a popover that was never opened or that the user already closed is not closed again; `linkOpen` is set by `bdsOpen` and cleared by `bdsClose`; becoming editable again does not close anything; a second disable without a new open does not close again; a reopened popover closes again
- **Recommended contract:** as observed (the plan's T31 proposal)
- **Contract status:** confirmed
- **Why it matters:** parity with the emoji popover (T9, FM-TE-29)
- **Covered by:** `bds-text-editor.toolbar.spec.ts`, describe "link popover when the editor stops being editable" (the `it.each` over disabled, read-only and form-disabled, and the editable-again, twice, reopened tests)

### FM-TE-56 | A pending or failed transform when the editor stops being editable

- **ID:** FM-TE-56
- **Category:** race-timing
- **Risk:** a transform that resolves after the editor was disabled inserts text into it, or an "Insert as is" fallback from before survives and can be used after re-enabling
- **Input that reveals it:** pending transform then `disabled` or `readOnly`, then resolve or reject; failed transform with the fallback button shown, then `disabled`, then enable
- **Observed current behavior:** `closeLinkPopover` always runs `resetLinkTransform`, which clears `linkFallbackUrl` and `linkTransformFailed` and, when pending, increments `linkRequest` and clears `linkPending`; the late result is ignored by the `request !== this.linkRequest` guard, so nothing is inserted and `closePopover` is not called again; the fallback button is gone after re-enabling
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** the editor must never change while it is not editable
- **Covered by:** `bds-text-editor.link-transform.spec.ts`, describe "the editor stops being editable" (all tests); the older "stale results" `it.each` for disabled and read-only keeps covering the no-open case

### FM-TE-57 | A submit that settles after the editor became disabled closes the popover a second time

- **ID:** FM-TE-57
- **Category:** race-timing
- **Risk:** none visible: `closePopover` on a closed `bds-popover` is a no-op. A spec that fires `bdsOpen` before the sanitise call sees two `closePopover` calls where a spec that does not fire it sees one
- **Input that reveals it:** `bdsOpen`, type a URL, click Insert with a deferred sanitiser, disable the editor, release the sanitiser
- **Observed current behavior:** the first call comes from `closeLinkPopover` (the popover is open); the second from `insertLink`, which closes the popover when the editor is not editable
- **Recommended contract:** as observed, because the second close is idempotent and `insertLink` is also the path of the submit-while-disabled contract (FM-TE-38 part b). The test asserts the two calls deliberately (task instruction)
- **Contract status:** confirmed
- **Why it matters:** a future change that removes one of the closes must update the test knowingly; `linkOpen` is not reset by the second close because the real `bdsClose` event does that
- **Covered by:** `bds-text-editor.toolbar.spec.ts`: `'closes the popover when the editor is disabled and again when the pending submit settles'`

### FM-TE-58 | Dropping the link tool while its popover is open or a transform is pending

- **ID:** FM-TE-58
- **Category:** race-timing
- **Risk:** removing `link` from `toolbar` while the popover was open or a transform was pending left `linkOpen`, `linkUrl` and the pending transform alive, so the late result was inserted into the text although the popover was gone and the old URL reappeared when the tool came back
- **Input that reveals it:** open the link popover, submit with a deferred transform, set `toolbar = 'emoji'`, resolve the transform, then set `toolbar = 'emoji,link'`
- **Observed current behavior:** fixed on 2026-12-02: `onToolbarChange` calls `closeLinkPopover()` when `link` is no longer listed (the emoji tool already worked this way). It resets the transform state (`linkRequest` +1, pending, failure and fallback cleared), and when the popover was open clears `linkUrl` and `linkError` and calls `closePopover()` once. The late result or rejection inserts nothing and shows no failure; a popover that was never opened or already closed is not closed; a toolbar that keeps `link` (any order, any other tools) changes nothing, the pending transform still inserts its result; dropping `link` again after reopening closes again
- **Recommended contract:** as observed (treat dropping the link tool like the editor becoming non-editable, FM-TE-55 and FM-TE-56)
- **Contract status:** confirmed
- **Why it matters:** a text insertion the user can no longer see or cancel; same class as FM-TE-19
- **Covered by:** `bds-text-editor.toolbar.spec.ts`, describe "link popover when the link tool is dropped from the toolbar" (all tests) and `'does not close the popover again when the editor stops being editable after the link tool was dropped'`; `bds-text-editor.link-transform.spec.ts`, describe "the link tool is dropped from the toolbar" (all tests). Removing the new line from `onToolbarChange` fails 14 of them

## Line breaks (v1 gap)

### FM-TE-59 | `\r\n` is normalised on every value path at component level

- **ID:** FM-TE-59
- **Category:** equivalence
- **Risk:** a value with Windows line breaks produces two paragraph breaks per line, an empty paragraph between lines, a `\r` in the submitted value, or a longer character count
- **Input that reveals it:** `\r\n` (and a lone `\r`) in the `value` prop at mount, a later `value` change, `defaultValue`, form reset, form state restore, `insertText` and a paste event
- **Observed current behavior:** `normalizeLineBreaks` (`/\r\n?/g` to `\n`) runs in `componentWillLoad`, `onValueChange` (which rewrites the prop and re-enters the watcher, so `valueChange` fires once with the normalised value), `formResetCallback`, and in `parse` for the insertion and paste builders; every path gives one paragraph per line and the serialised `value` contains `\n` only; each break counts as one character towards `charCount`
- **Recommended contract:** as observed (a lone `\r` is a line break too, as in the serializer)
- **Contract status:** confirmed
- **Why it matters:** Windows data sources and clipboards are the usual origin; the serializer and plugin specs cover parse and paste in isolation only
- **Covered by:** `bds-text-editor.line-breaks.spec.ts` (all tests). A truncated paste is asserted only as "does not keep the text after the break" because the exact cut belongs to the paste plugin, not to this row

### FM-TE-61 | A rejected `setFocus()` of the emoji picker is caught and logged

- **ID:** FM-TE-61
- **Category:** component-contract-bypass
- **Risk:** the editor starts the picker's focus hand-off without awaiting it, so a rejection from `setFocus()` was an unhandled promise rejection (console error, and a failing test run or a crash in strict hosts); the opposite risk is swallowing it silently and hiding why focus did not move
- **Input that reveals it:** the Emoji popover opens and the picker's `setFocus()` rejects, resolves, or returns `undefined`
- **Observed current behavior:** `setupEmojiPicker` (`bds-text-editor.tsx` about line 986) runs `void this.focusEmojiPicker(element)`; `focusEmojiPicker` (about line 789) awaits `element.setFocus()` inside `try`/`catch` and logs `[BorealDS TextEditor]: Could not move focus into the emoji picker: <String(error)>` through the editor's `Logger.warn`, once per failing call. Nothing else happens: the picker stays rendered and the popover stays open. It is called once per created picker, not per re-render.
- **Recommended contract:** a failing hand-off is a warning, never an exception: one warning per failing picker, with the error type and message; no warning when `setFocus()` resolves or returns `undefined`; no unhandled rejection; the popover is unaffected.
- **Contract status:** confirmed
- **Why it matters:** the failure is cosmetic for the user (focus stays on the tool button) but must be visible to the developer.
- **Covered by:** `bds-text-editor.emoji-focus.spec.ts`: `'logs one warning through the editor logger with the reason'`, `'names the error type in the warning'`, `'keeps the picker rendered and the popover open'`, `'resolves focusEmojiPicker instead of rethrowing the rejection'`, `'leaves no unhandled rejection behind'`, `'warns once per picker that fails'`, `'does not warn again when the editor re-renders'`, `'logs nothing when setFocus resolves'`, `'logs nothing and does not throw when setFocus returns undefined'`, `'resolves focusEmojiPicker when setFocus returns undefined'`. Limit: the unhandled-rejection check listens on the Jest sandbox `process`, which may not receive the host's event; the `resolves` test on `focusEmojiPicker` is the reliable proof.

## Focus when a toolbar change closes a tool popover (T38)

### FM-TE-62 | Focus falls to `body` when a dropped tool closes the popover that held focus

- **ID:** FM-TE-62
- **Category:** race-timing
- **Risk:** a keyboard or screen-reader user with focus inside the Link popover (URL field, Insert button) or the Emoji picker loses their place when the host drops that tool from `toolbar`: the popover closes and its content is removed, so the browser moves focus to `body` and the next Tab starts at the top of the page
- **Input that reveals it:** open the Link (or Emoji) popover, move focus inside it, set `toolbar` to a value without that tool (`'emoji'`, `'link'`, `''`, a list with `fields` only, or both tools dropped at once)
- **Observed current behavior:** `onToolbarChange` (`bds-text-editor.tsx` about line 339) computes `focusLost` before closing anything: the emoji tool is gone and `hasFocusWithin(this.emojiPopover)`, or the link tool is gone and `hasFocusWithin(this.linkPopover)`. It then closes the removed tools' popovers as before and calls `focusEditorLater()` once if `focusLost`, so the editor is focused after two animation frames (the same hand-off as Escape in the picker) and no `bdsBlur` is emitted. Dropping both tools at once requests one refocus, not two. `hasFocusWithin` is `popover != null && document.activeElement != null && popover.contains(document.activeElement)`
- **Recommended contract:** as observed: focus that was inside a popover closed by a dropped tool returns to the editor; exactly one refocus per toolbar change
- **Contract status:** confirmed (decided 2026-12-03, option 2 of T38)
- **Why it matters:** same keyboard-trap class as FM-TE-19 and the Escape return path; losing focus to `body` is a WCAG 2.4.3 focus-order failure
- **Covered by:** `bds-text-editor.toolbar.spec.ts`, describe "focus when the link tool is dropped from the toolbar": `'returns focus to the editor after two frames when the link tool is dropped while focus is inside its popover'`, `'requests exactly one refocus and clears it once the frames have passed'`, `'still closes the link popover once when it returns focus to the editor'`, `'emits no blur when it returns focus to the editor'`, `'returns focus to the editor when the toolbar becomes %j'`, `'attempts no editor focus when the link tool is dropped from a disabled editor'`, `'attempts no editor focus and does not throw when the link tool is dropped from a read-only editor'`; `bds-text-editor.emoji.spec.ts`, describe "focus when a tool is dropped from the toolbar": the same set for the emoji picker plus `'requests one refocus when both tools are dropped at once with focus inside the picker'` and `'requests one refocus when both tools are dropped at once with focus inside the link popover'`. Note: a read-only editor renders no toolbar, so its popover ref is already gone and no refocus is requested; only a disabled editor reaches the `isEditable` guard of `focusEditorLater`

### FM-TE-63 | Focus is not stolen when it was elsewhere, or when the tool and its popover are kept

- **ID:** FM-TE-63
- **Category:** component-contract-bypass
- **Risk:** the refocus fires for any toolbar change, pulling focus from another field the user is typing in (for example a host that rewrites `toolbar` while a sibling input has focus), or from a kept tool's popover
- **Input that reveals it:** `toolbar` changes while `document.activeElement` is the body, the editor, an unrelated element, the tool button, or nothing; `toolbar` drops one tool while focus is inside the other tool's open popover; `toolbar` is reordered or gains a tool
- **Observed current behavior:** `focusLost` is false unless the focused element is inside the popover of a tool that is no longer listed. The dropped tool's popover still closes (existing behaviour, FM-TE-58), the kept tool's popover is not closed, and `pendingRefocuses` stays 0, so the editor is not focused. Reordering or adding a tool closes nothing and requests no refocus
- **Recommended contract:** as observed: a toolbar change only refocuses the editor when focus would otherwise be lost to the closing popover
- **Contract status:** confirmed
- **Why it matters:** stealing focus is as harmful as losing it; the guard is the whole point of checking `activeElement` rather than always refocusing
- **Covered by:** `bds-text-editor.toolbar.spec.ts`: `'closes the link popover without taking focus when it is %s'` (body, editor, outside element, link tool button, no element), `'requests no refocus and leaves the popover open when the toolbar becomes %j and keeps the link tool'`, `'requests no refocus when the toolbar only gains a tool'`; `bds-text-editor.emoji.spec.ts`: `'closes the emoji popover without taking focus when it is %s'`, `'requests no refocus when both tools are dropped at once and focus is elsewhere'`, `'leaves the kept link popover untouched and requests no refocus when the emoji tool is dropped'`, `'leaves the kept emoji popover untouched and requests no refocus when the link tool is dropped'`, `'requests no refocus and keeps the picker open when the toolbar becomes %j and keeps the emoji tool'`, `'requests no refocus when the toolbar becomes %j and drops nothing'`

### FM-TE-64 | `disabled`, `readOnly` and form-disabled deliberately leave focus alone

- **ID:** FM-TE-64
- **Category:** component-contract-bypass
- **Risk:** a future change that adds the same refocus to `onEditableChange` would try to focus a control that is no longer editable (a no-op at best, a focus ring on a disabled editor at worst) and would differ from native controls
- **Input that reveals it:** open the Link or Emoji popover with focus inside it, then set `disabled`, set `readOnly`, or call `formDisabledCallback(true)`
- **Observed current behavior:** `onEditableChange` closes both popovers (FM-TE-55, FM-TE-56) and requests no refocus; focus stays wherever the browser puts it
- **Recommended contract:** decided 2026-12-03: matches native controls, which also lose focus when they become disabled; no refocus on `disabled`, `readOnly` or form-disabled
- **Contract status:** confirmed
- **Why it matters:** regression guard for a decision that is easy to reverse by accident when the toolbar path is made consistent
- **Covered by:** `bds-text-editor.toolbar.spec.ts`: `'closes the link popover without requesting a refocus when the editor becomes %s while focus is inside it'` (disabled, read-only, disabled by the form); `bds-text-editor.emoji.spec.ts`: `'closes the emoji popover without requesting a refocus when the editor becomes %s while focus is inside the picker'`

## WhatsApp format, mark tools and unavailable tools (EOA-22368 phase 1)

Rows FM-TE-65 to FM-TE-86 were added on 2026-12-11 from the phase 1 results. FM-TE-25 stays covered by `bds-text-editor.emoji-limit.spec.ts`.

### FM-TE-65 | Literal markers read back as formatting

- **ID:** FM-TE-65
- **Category:** input-edge-case
- **Risk:** a literal marker typed by hand or written with `insertText()` serialises to the same characters, so it reads back as formatting after a reload
- **Input that reveals it:** `insertText('*hi*')` or type `*hi*` in `format="whatsapp"`, then set the value again
- **Observed current behavior:** the editor shows the literal `*hi*` while editing; the value is `*hi*`; loading that value renders bold `hi`. WhatsApp has no escape character
- **Recommended contract:** accepted and documented (ADR 0026 and the MDX); no escape syntax
- **Contract status:** confirmed (user, 2026-12-09)
- **Why it matters:** a consumer that round-trips user text through `value` can turn typed asterisks into formatting
- **Covered by:** `bds-text-editor.format.spec.ts` and `bds-text-editor.marks.spec.ts` (literal while editing, bold after a reload)

### FM-TE-66 | Mid-word unformatted insertion splits a marked range

- **ID:** FM-TE-66
- **Category:** input-edge-case
- **Risk:** mid-word unformatted insertion splits a marked range: `Hello *br*XY*ave* world` re-parses as one bold span after a reload, which also applies to `insertField`
- **Input that reveals it:** insert text or a field in the middle of a bold word, reload the value
- **Observed current behavior:** the serialised value keeps the markers around the inserted text; the parser pairs the nearest eligible closers and changes the span
- **Recommended contract:** accepted (ADR 0026 trade-off)
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** the live document and the reloaded document can differ in which text is bold
- **Covered by:** `bds-text-editor.marks.spec.ts` (the `Hello *br*XY*ave* world` and `{{1}}` cases)

### FM-TE-67 | A mark directly against a field chip

- **ID:** FM-TE-67
- **Category:** input-edge-case
- **Risk:** a mark directly against a field chip cannot be represented, because a chip is a word character at boundaries
- **Input that reveals it:** bold `a` followed by a chip, serialise and reload
- **Observed current behavior:** the value is `*a*first_name`, which reads back as literal text
- **Recommended contract:** documented limitation: a mark next to a chip needs a space or punctuation between them (ADR 0026, MDX "Next to a field")
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** formatting next to a chip is lost on reload and on paste, and a copied selection with it pastes back as literal text
- **Covered by:** `formats/__test__/whatsapp.spec.ts` and `bds-text-editor.copy-whatsapp.spec.ts`

### FM-TE-68 | Values that need a second pass to settle

- **ID:** FM-TE-68
- **Category:** input-edge-case
- **Risk:** `serialize(parse(x))` needs a second pass to settle for about 0.01% of marker-dense values (adjacent same-marker pairs merge into a range containing literal markers)
- **Input that reveals it:** exhaustive strings up to length 7: 31 of 335,923 need two passes
- **Observed current behavior:** no limit violation, no length growth; the value is stable after the second pass
- **Recommended contract:** accepted and documented with the literal-marker note
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** one extra load can change a pathological value once
- **Covered by:** none for the two-pass cases themselves; `formats/__test__/whatsapp.spec.ts` pins the properties that hold (stable after one parse where no marker touches a letter or chip, `count` equals the written length)

### FM-TE-69 | Edge whitespace of split ranges

- **ID:** FM-TE-69
- **Category:** input-edge-case
- **Risk:** edge whitespace of an emitted range, including ranges split by a nested mark, is written outside the markers
- **Input that reveals it:** `~_a_ b~` and the three-level nesting cases
- **Observed current behavior:** `~_a_ b~` serialises to `_~a~_ ~b~`; in the live editor the struck range can include the space, so after a reload the space is no longer struck
- **Recommended contract:** as observed (ADR 0026): the stored value is the reference
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** a marker against whitespace is read as literal text and loses the formatting
- **Covered by:** `formats/__test__/whatsapp.spec.ts` (exact strings, trailing and leading mirrors, tabs, whitespace-only ranges, a 4,000-document seeded property check)

### FM-TE-70 | Paste whose markers nest in another order

- **ID:** FM-TE-70
- **Category:** limit
- **Risk:** paste truncation: a paste whose markers nest in a different order than the serializer writes can re-serialise longer than its cut
- **Input that reveals it:** paste a marker-dense string near the limit (23 of 30,000 fuzz cases)
- **Observed current behavior:** the limit plugin refuses the paste whole; the limit is never exceeded
- **Recommended contract:** accepted
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** a paste can be refused where the raw text fit
- **Covered by:** `bds-text-editor.paste-whatsapp.spec.ts` (limit table and typing-equality specs)

### FM-TE-71 | Multi-line pastes and selections starting at a range start near the limit

- **ID:** FM-TE-71
- **Category:** limit
- **Risk:** multi-line pastes inside a marked range add a marker pair per line that the cut does not charge; a selection that starts at the start of a marked range and runs past it can be refused where the post-deletion formula accepted it
- **Input that reveals it:** paste several lines inside bold near the limit; replace a selection that starts at a range start
- **Observed current behavior:** refused whole by the limit plugin; same as typing
- **Recommended contract:** accepted
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** near the limit a paste can be refused, never truncated into a broken pair
- **Covered by:** `bds-text-editor.paste-whatsapp.spec.ts`

### FM-TE-72 | Pasted markers inside italic

- **ID:** FM-TE-72
- **Category:** input-edge-case
- **Risk:** pasted `*x*` inside italic serialises as `_he_*_x_*_llo_`
- **Input that reveals it:** paste `*x*` inside an italic word
- **Observed current behavior:** the value reads `_he_*_x_*_llo_`
- **Recommended contract:** accepted, pinned
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** valid but unexpected markers
- **Covered by:** `formats/__test__/whatsapp.spec.ts`

### FM-TE-73 | Select-all then type in an entirely bold document

- **ID:** FM-TE-73
- **Category:** input-edge-case
- **Risk:** select-all then type or paste in a document that is entirely bold gives plain text, because the selection is anchored at the paragraph level and has no marks to inherit
- **Input that reveals it:** bold every character, press Ctrl+A or Cmd+A, then type or paste
- **Observed current behavior:** the new text is plain; double-click, triple-click, drag and Shift+arrow selections keep bold
- **Recommended contract:** accepted
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** formatting is lost on a replace-all; a native rich editor behaves the same way for some selection shapes
- **Covered by:** none; manual check only (Chromium, real mouse and keyboard)

### FM-TE-74 | Marks over a code range are a silent no-op

- **ID:** FM-TE-74
- **Category:** component-contract-bypass
- **Risk:** bold, italic or strikethrough over a code range is a silent no-op; the buttons stay enabled inside code
- **Input that reveals it:** select a code word and click Bold, Italic or Strikethrough, or press the shortcut
- **Observed current behavior:** the value and the live region do not change; the buttons are not disabled
- **Recommended contract:** as observed: a toggle that changes neither the document nor the stored marks is not dispatched; "disable inside code" is a polish item, not decided
- **Contract status:** confirmed (user, 2026-12-10); polish item uncovered, follow-up task proposed with the user
- **Why it matters:** an enabled button that does nothing, with no announcement
- **Covered by:** `bds-text-editor.marks.spec.ts` (26 of the 40 added tests fail without the change)

### FM-TE-75 | Mixed selection pressed state

- **ID:** FM-TE-75
- **Category:** component-contract-bypass
- **Risk:** a mixed selection is not pressed and a click applies the mark to all of it; a selection mixing bold text and code reads pressed and removes
- **Input that reveals it:** select bold plus plain text and click Bold twice
- **Observed current behavior:** `Hello *brave world*` and "Bold on", then "Bold off"
- **Recommended contract:** as observed (user, 2026-12-10)
- **Contract status:** confirmed
- **Why it matters:** the pressed state and the next click must agree
- **Covered by:** `bds-text-editor.marks.spec.ts`

### FM-TE-76 | Unset and unknown `format` values

- **ID:** FM-TE-76
- **Category:** component-contract-bypass
- **Risk:** `format` set to `undefined`, `null` or an empty string falls back to `text` silently; other unknown strings warn once per distinct value
- **Input that reveals it:** set `format` to each value at runtime
- **Observed current behavior:** no warning for the three unset values; one warning per distinct unknown string; Stencil ignores an `undefined` set before the first load
- **Recommended contract:** as observed (user, 2026-12-10)
- **Contract status:** confirmed
- **Why it matters:** a framework wrapper that clears the attribute must not log noise
- **Covered by:** `bds-text-editor.format.spec.ts` (unknown value and unset value)

### FM-TE-77 | Refusal announcements at the limit

- **ID:** FM-TE-77
- **Category:** race-timing
- **Risk:** a refused insertion at the limit is announced again when it repeats, and a refused Fields-menu pick announces the limit; the public `insertText` and `insertField` methods stay silent and return `false`
- **Input that reveals it:** type at the limit twice; pick a field that does not fit; call the public methods at the limit
- **Observed current behavior:** each refusal re-announces after the live region is cleared; the methods return `false` without a message
- **Recommended contract:** as decided (ADR 0026, amending ADR 0022)
- **Contract status:** confirmed (user, 2026-12-10)
- **Why it matters:** screen reader users need the refusal heard each time; application code calls the methods without user action
- **Covered by:** `bds-text-editor.announcement.spec.ts` (repeated refusals, refused pick, public insertion methods)

### FM-TE-78 | Unavailable toolbar buttons stay reachable

- **ID:** FM-TE-78
- **Category:** component-contract-bypass
- **Risk:** an unavailable toolbar button (the Emoji tool with no room left) is `aria-disabled`, not natively disabled, so it stays reachable by arrow keys and names why it does nothing
- **Input that reveals it:** fill the editor to `charCount`, press Alt+F10 and arrow to Insert emoji; activate it
- **Observed current behavior:** reachable, no popover, no `bdsClick`, no form submit, name suffixed with the `limitReached` label; native `disabled` and `loading` win
- **Recommended contract:** as decided (user, 2026-12-11; ADR 0026)
- **Contract status:** confirmed
- **Why it matters:** a natively disabled button vanishes from keyboard navigation and gives no reason
- **Covered by:** `bds-text-editor.toolbar-unavailable.spec.ts`, `bds-text-editor.a11y.spec.ts`

### FM-TE-79 | Removing `aria-disabled` after load

- **ID:** FM-TE-79
- **Category:** input-edge-case
- **Risk:** `removeAttribute('aria-disabled')` on a `bds-button` after load does not re-enable it; only `"true"` and `"false"` are observed
- **Input that reveals it:** remove the attribute at runtime
- **Observed current behavior:** the last value stays in force
- **Recommended contract:** accepted: the same limit as `aria-pressed`; the MDX example uses `setAttribute('aria-disabled', 'false')`
- **Contract status:** confirmed (user, 2026-12-11)
- **Why it matters:** a consumer who removes the attribute keeps a soft-disabled button
- **Covered by:** none for the removal case; the `"true"` and `"false"` forwarding is covered in the `bds-button` specs

### FM-TE-80 | Copy and cut do not round-trip every selection

- **ID:** FM-TE-80
- **Category:** input-edge-case
- **Risk:** copy and cut write the WhatsApp text, and 32 of 324 scanned single-paragraph selections do not round-trip: 30 select leading or trailing whitespace inside a range, 2 select literal marker text
- **Input that reveals it:** copy a selection that starts or ends on a space inside a marked range, then paste it
- **Observed current behavior:** the space loses its mark on paste, as after a reload; literal marker text pastes as formatting; a mark inside a word or next to a chip pastes back as literal text; no dangling or mismatched marker
- **Recommended contract:** accepted (user, 2026-12-11)
- **Contract status:** confirmed
- **Why it matters:** the clipboard text is canonical WhatsApp text, not a lossless copy of the selection
- **Covered by:** `bds-text-editor.copy-whatsapp.spec.ts` (46 tests; fallback, empty and `text` cases included)

### FM-TE-81 | Trailing newlines of a triple-click copy

- **ID:** FM-TE-81
- **Category:** browser-difference
- **Risk:** triple-click copy of an HTML paragraph carries different trailing newlines per browser (Chromium `\n\n`, WebKit `\n`, Firefox none)
- **Input that reveals it:** triple-click a paragraph and copy
- **Observed current behavior:** the clipboard text ends differently per browser
- **Recommended contract:** accepted: browser behaviour, no baseline in the editor
- **Contract status:** confirmed (observation, 2026-12-11)
- **Why it matters:** a pasted copy can carry one or two extra line breaks
- **Covered by:** none; manual check only

### FM-TE-82 | Escape and tooltips, menus and popovers

- **ID:** FM-TE-82
- **Category:** component-contract-bypass
- **Risk:** hover-opened mark tooltips do not close on `Esc` (a tooltip opened by keyboard focus does); the Fields menu `Esc` returns focus to the trigger; `Esc` from the emoji popover returns focus to the editing area
- **Input that reveals it:** hover Bold and press Escape with the pointer over it (confirmed again 2026-12-11, 4 of 4 checks, Chromium)
- **Observed current behavior:** the tooltip stays until the pointer leaves
- **Recommended contract:** gap in `bds-tooltip` (WCAG 1.4.13 dismissible); Fields menu behaviour accepted as the usual menu pattern; the emoji popover focus return is pre-existing
- **Contract status:** pending-decision for the tooltip gap (a `bds-tooltip` task, user to decide)
- **Why it matters:** a pointer user cannot dismiss the tooltip without moving away
- **Covered by:** none; manual check only

### FM-TE-83 | Look of unavailable and disabled primary buttons

- **ID:** FM-TE-83
- **Category:** visual
- **Risk:** the unavailable Emoji tool has a white background where the native-disabled one is transparent; a disabled `color="primary"` `bds-button` is white text on light blue (low contrast, library style)
- **Input that reveals it:** view them on a non-white editor background; view a disabled primary button
- **Observed current behavior:** white box behind the unavailable tool; low-contrast disabled primary
- **Recommended contract:** accepted as library style; polish item
- **Contract status:** confirmed (observation, 2026-12-11)
- **Why it matters:** visible only on non-white backgrounds; the contrast is the library's disabled look
- **Covered by:** none; manual check only

### FM-TE-84 | Popover attributes written onto the `bds-button` host

- **ID:** FM-TE-84
- **Category:** component-contract-bypass
- **Risk:** the managed popover writes `aria-describedby`, `aria-haspopup` and `aria-expanded` onto the `bds-button` host, where they do nothing for assistive technology, so the emoji and link buttons probably never expose `aria-expanded`
- **Input that reveals it:** inspect the emoji and link buttons with a screen reader or the accessibility tree
- **Observed current behavior:** the attributes sit on the host, not the inner button; existing behaviour
- **Recommended contract:** candidate ticket
- **Contract status:** pending-decision (follow-up ticket, user to decide)
- **Why it matters:** a disclosure state that assistive technology cannot read
- **Covered by:** none

### FM-TE-85 | Wrapper warnings and pack tooling leftovers

- **ID:** FM-TE-85
- **Category:** tooling
- **Risk:** load-time "No accessible name found" warnings and "Icon-only button" infos for `bds-button` elements with slot text through the wrappers (raw not compared); `scripts-boreal` `publish.js` leaves modified package files, tarballs and a `pnpm dev` child behind after SIGINT; the `bds-button` SCSS mixin is included 12 times; other `bds-button` users (`bds-pagination`, the `bds-date-picker` header) could adopt `aria-disabled`
- **Input that reveals it:** load the React and Vue pack apps; interrupt `dev:pack`
- **Observed current behavior:** the warnings appear in the wrappers; leftovers after SIGINT
- **Recommended contract:** candidate tickets
- **Contract status:** pending-decision (follow-up tickets, user to decide)
- **Why it matters:** noise for consumers and a dirty working tree after an interrupted pack run
- **Covered by:** none

### FM-TE-86 | Equivalence argument for the `trimRun` peeling

- **ID:** FM-TE-86
- **Category:** tooling
- **Risk:** the mutation-equivalence argument for the `trimRun` peeling used 6 of the 9 valid mark sets and depends on mark lists being sorted subsets of the markers
- **Input that reveals it:** change the order or the set of marks a text node can carry
- **Observed current behavior:** the 21-million-document comparison no longer covers the new case
- **Recommended contract:** re-run the differential search if the mark sets change
- **Contract status:** confirmed (T28 note)
- **Why it matters:** a future mark or ordering change could invalidate the dead-code proof
- **Covered by:** `formats/__test__/whatsapp.spec.ts` (Stryker 93.38%); the differential harness is not kept in the repo

### FM-TE-87 | The html format loads lazily and can fail or still be pending

- **ID:** FM-TE-87
- **Category:** async-loading
- **Risk:** an editor with `format="html"` mounts before the html format (and its sanitizer) is available, or the load rejects, and the component reads, writes or edits through a format that is not there
- **Input that reveals it:** mount with `format="html"` while the load is held back; mount while the load rejects; set `value` and `toolbar` before and during the load
- **Observed current behavior:** while pending the editing area is held back and the tools are disabled; after a failure the raw value is shown as read-only text, a warning is logged, the tools and Source are disabled and the value is not rewritten; a value and toolbar set before or during the load are used once it resolves, and several toolbar changes while loading build one view; the registry shares one load between concurrent requests, re-tries after a failure and does not reload once available; text and whatsapp never load the sanitizer
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T14 bullets: lazy load, load failure, value and toolbar set before load)
- **Why it matters:** a pending or failed load must never write a half-built document into `value` or leave live buttons that act on no editor
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html.spec.ts::lazy loading` (all tests); `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/formats/__test__/html-loading.spec.ts` (all tests)

### FM-TE-88 | A failed html load is not retried by the same editor

- **ID:** FM-TE-88
- **Category:** async-loading
- **Risk:** the same editor instance stays on the read-only fallback for good, while the registry would load again for a new instance
- **Input that reveals it:** load rejects once, then assign the same `format` value again or change the toolbar
- **Observed current behavior:** the registry reloads on the next request (`html-loading.spec.ts`), but the editor does not ask again while `format` is unchanged, so the failed state sticks until the format actually changes
- **Recommended contract:** accepted by the user on 2026-12-17: the failed state stays until the page is reloaded; no retry by assigning `format` again; documented under HTML format > Loading in `bds-text-editor.mdx`
- **Contract status:** confirmed (accepted by the user on 2026-12-17)
- **Why it matters:** a transient network failure on the lazy chunk leaves the editor read-only until the page is reloaded
- **Covered by:** `html-loading.spec.ts` for the registry reload; the editor behavior is accepted as it is, so no further spec

### FM-TE-89 | Switching format reinterprets the value string instead of converting it

- **ID:** FM-TE-89
- **Category:** contract-ambiguity
- **Risk:** the new format parses the old value as if it had been written for it, so formatting syntax from the old format shows up as literal text or is lost
- **Input that reveals it:** change `format` between text, whatsapp and html with a non-empty value
- **Observed current behavior:** text to html wraps the text in a paragraph; html to whatsapp or text leaves the html string unchanged and displays it as literal text; the toolbar swaps to the default of the new format and the editing area is rebuilt with the new schema; the focus follows the old editing area; assigning the same format again changes nothing
- **Recommended contract:** accepted by the user on 2026-12-17: no conversion; the consumer supplies the new value together with the new format; documented under Formats in `bds-text-editor.mdx`
- **Contract status:** confirmed (the conversion rule accepted by the user on 2026-12-17; the swaps of toolbar, schema and focus were already confirmed)
- **Why it matters:** a consumer who flips `format` at runtime can end up showing raw markup
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html.spec.ts::switching formats` for the toolbar, schema, focus and same-value rows; the value rule is accepted as it behaves, so no further spec

### FM-TE-90 | Dropping a tool from the toolbar rebuilds the editor but does not rewrite the value

- **ID:** FM-TE-90
- **Category:** contract-ambiguity
- **Risk:** formatting that only the removed tool could express stays in the stored value while the editor can no longer show it, or is silently dropped from the document view without the value being updated
- **Input that reveals it:** remove a mark tool from `toolbar` while the value carries that mark; add a tool; reorder tools
- **Observed current behavior:** a tool that adds or leaves a schema mark rebuilds the editing area; a change that keeps the same schema (reorder, tools with no schema entry) keeps the editing area; a rebuild that leaves the serialized value as it was emits nothing; the value is not rewritten on removal; the cursor tools keep working after a rebuild
- **Recommended contract:** accepted by the user on 2026-12-17: the value is not rewritten when a tool is removed; unsupported markup is kept untouched until the next edit
- **Contract status:** confirmed (the removal case accepted by the user on 2026-12-17; the rebuild and no-rebuild rows were already confirmed)
- **Why it matters:** the next edit can serialize a document that no longer matches the stored value
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html.spec.ts::changing the toolbar`

### FM-TE-91 | Source view flows over html

- **ID:** FM-TE-91
- **Category:** state-machine
- **Risk:** the Source button, its textarea and the editing area get out of step: an edit applied that should have been refused or discarded, an event fired twice, or a tool enabled while the view hides the editor
- **Input that reveals it:** open Source, edit, return; exceed `max`; disable or read-only the editor while open; change the toolbar or the external `value` while open; press every other tool while open; reach the Source button from the keyboard; call `setFocus`
- **Observed current behavior:** opening shows the cleaned html of the document in a textarea; returning cleans the text, loads it and emits the change events once; returning unchanged text emits nothing; a result over the limit is refused with an announcement and the view stays open; disabling, read-only and a toolbar change close the view and discard the edit; an external `value` re-seeds the open view; only the Source button stays enabled while open; Alt+F10 and Escape move focus between the textarea and the toolbar; `setFocus` targets the textarea while open
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T14 bullets)
- **Why it matters:** a mis-ordered close can overwrite the user's document with markup they never confirmed
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.source.spec.ts` (all groups). The real sanitizer is replaced by a stub there; real cleaning is covered by the pure cleaner specs

### FM-TE-92 | Alignment tools and their shortcuts

- **ID:** FM-TE-92
- **Category:** keyboard-contract
- **Risk:** an alignment shortcut is ignored, double-applies, falls through to the browser, or stops working when Caps Lock changes the key
- **Input that reveals it:** Mod-Shift-L, E, R and J on a block with and without that alignment; the same keys with `key` upper-cased and `keyCode` set (Caps Lock)
- **Observed current behavior:** each shortcut sets the alignment of every selected block; when every block already has it the command reports not handled yet the shortcut still consumes the key (`claimShortcut`); an upper-case key with `keyCode` 76 reaches the keymap through its keyCode fallback; tooltip text carries the shortcut (the plan's older wording of a label-only tooltip without `aria-keyshortcuts` is superseded) and `aria-keyshortcuts` is written per platform; left is pressed when the block has no alignment
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** a shortcut that is not consumed lets the browser act on the key (reload, bookmark)
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/__test__/alignment.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/__test__/shortcuts.spec.ts`

### FM-TE-93 | Horizontal line insertion

- **ID:** FM-TE-93
- **Category:** contract
- **Risk:** the rule is inserted inside a block, without an editable block after it, or in a schema that has no rule
- **Input that reveals it:** press the Horizontal line tool with the cursor in a paragraph, heading, multi-block selection, selected rule; with whatsapp and text schemas
- **Observed current behavior:** a rule and an empty paragraph are inserted after the block that ends the selection and the cursor lands in the new paragraph; nothing is dispatched where the schema has no rule; the button never writes `aria-pressed`; the insertion adds two characters, so at the limit it is refused with the limit announcement
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** a missing trailing paragraph would trap the cursor after a rule
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/__test__/horizontal-rule.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-tools.spec.ts::horizontal line tool`

### FM-TE-94 | Colour tools write normalised colours

- **ID:** FM-TE-94
- **Category:** contract
- **Risk:** a picked or pasted colour is stored in a form the editor and the sanitizer disagree on, or the bar shows a colour the text does not have
- **Input that reveals it:** pick a swatch or a point in the picker; press Remove color; move the cursor between colours; select mixed colours; paste rgb(), rgba(), named and 3-digit hex
- **Observed current behavior:** a pick writes a lower-case six-digit hex and keeps the panel open (`restoreFocus: false`); Remove closes the popover and clears only its own mark; the bar and the accessible name follow the colour at the cursor, a mixed selection reads `Mixed`, and the rendered colour of the block is the fallback; `readColour` and the parse rules normalise rgb, rgba (alpha dropped), named and 3-, 4-, 6- and 8-digit hex, clamp out-of-range channels and return the trimmed text for anything else
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** a colour stored in two spellings makes equal colours compare unequal and breaks the mixed state
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/__test__/colour-tool.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/formats/html/__test__/read-colour.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/formats/html/__test__/style-values.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-tools.spec.ts::colour tools`

### FM-TE-95 | Fields inherit the cursor marks only when inserted from the menu in html

- **ID:** FM-TE-95
- **Category:** contract-ambiguity
- **Risk:** a field chip takes bold, colour and the like from the text around the cursor in one insertion path and not in the other
- **Input that reveals it:** insert a field from the Fields menu and with `insertField()` while the cursor carries marks
- **Observed current behavior:** the menu insertion inherits the cursor marks in html only; `insertField()` never does; text and whatsapp never do (there are no such marks)
- **Recommended contract:** as observed (deliberate branch in the code)
- **Contract status:** confirmed
- **Why it matters:** a consumer who expects both paths to behave alike sees formatting differ by entry point
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-tools.spec.ts::fields in the html format`

### FM-TE-96 | Html-only tools are rejected in other formats

- **ID:** FM-TE-96
- **Category:** contract
- **Risk:** an html-only tool id in a text or whatsapp toolbar renders a button that has no command to run
- **Input that reveals it:** put each html-only tool id in a text and in a whatsapp toolbar
- **Observed current behavior:** each id is ignored with `[BorealDS TextEditor]: Toolbar tool "<id>" is not available in the "<format>" format and is ignored.`
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Why it matters:** a silently ignored tool is the only symptom a consumer would otherwise get
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-tools.spec.ts::tools of other formats`

### FM-TE-97 | Shortcut handlers keep working on a view that is not editable

- **ID:** FM-TE-97
- **Category:** contract-ambiguity
- **Risk:** the alignment and mark keymaps run their command on a view whose state is read-only or whose editor is disabled
- **Input that reveals it:** call the keymap handler directly with a non-editable view
- **Observed current behavior:** the handler does not check editability itself; a browser does not deliver key events to a non-editable ProseMirror view, so the path is unreachable by a user, but a handler call with such a view dispatches
- **Recommended contract:** accepted by the user on 2026-12-17 as it behaves, after the check: with the Source view open the editing area is hidden and the source field is not inside it, so key events typed in the field never reach the shortcut handlers; no guard in the handler
- **Contract status:** confirmed (accepted on 2026-12-17; real-browser check in Chromium, Firefox and Playwright WebKit: 11 formatting and history chords typed in the source field, with and without a selection in the rich view, left `value` unchanged and fired no event; the same chords in the rich view change it)
- **Why it matters:** low; only a synthetic key event could reach it
- **Covered by:** `bds-text-editor.source.spec.ts::formatting shortcuts while the source view is open` for the structure (editing area hidden, source field outside it); the key behavior itself is checked in a real browser only, because the test environment does not run ProseMirror's key handling

### FM-TE-98 | Mock-doc artifacts that a spec can mistake for a defect

- **ID:** FM-TE-98
- **Category:** tooling
- **Risk:** a spec asserts an environment artifact as if it were component behavior
- **Input that reveals it:** set `readOnly` on an html editor whose toolbar has a value menu while a real `BdsDropdown` is registered; read the Font menu trigger label with no font set; read `label` on a real `bds-button` host; read a registered `bds-textarea` value
- **Observed current behavior:** mock-doc has no `fontFamily` in `getComputedStyle`, so an unset Font trigger reads `Font: undefined`; a real `bds-button` host does not expose `label` as an attribute (the inner `button[aria-label]` does); removing the toolbar subtree that holds a real `BdsDropdown` (what `readOnly` does) loops inside Stencil's testing runtime (`putBackInOriginalLocation` called from `removeVnodes`) and never finishes, while a real browser handles it; a registered `bds-textarea` exposes `label` and `value` as properties
- **Recommended contract:** not a component defect; note for spec authors
- **Contract status:** confirmed (note)
- **Why it matters:** false failures and false passes in future specs
- **Covered by:** none (documented in the testing memory)

### FM-TE-99 | Drag and drop in the html format

- **ID:** FM-TE-99
- **Category:** input-edge-case
- **Risk:** a drag of a field chip inside the editor turns into token text, or an external drop skips the cleaning that paste applies
- **Input that reveals it:** drag a chip inside the editor; drop external html with a script, a table, style values and field tokens; drop past the character limit; drop into a disabled or read-only editor
- **Observed current behavior:** an internal drag is left to ProseMirror (`handleDrop` returns false while `view.dragging` is set) and keeps the chip; an external drop goes through the same insertion as paste (cleaned with the allow-list, tokens become chips, cut to the limit with the limit announcement); the plugin sets its own clipboard serializers (`createTokenSerializer` for the html flavor, `visibleText` for `text/plain`); the value changes only by the move
- **Recommended contract:** as observed
- **Contract status:** confirmed (ruled by the user, T41, 2026-12-17)
- **Why it matters:** a dragged chip becoming plain text, or an unsanitized drop, changes the stored value silently
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-drop.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-paste.spec.ts`; real browser: Chromium (drag and external drop), React and Vue wrappers through packed builds (external drop by a synthetic `DataTransfer`, chip drag by a real pointer)

### FM-TE-100 | External drop in the text and whatsapp formats skips field matching and the limit cut

- **ID:** FM-TE-100
- **Category:** contract-ambiguity
- **Risk:** dropped `{{1}}` text stays plain text instead of becoming a field, and an over-limit drop is refused whole
- **Input that reveals it:** drop external text containing `{{1}}` into a text or whatsapp editor; drop more text than fits
- **Observed current behavior:** `plain-paste.ts` has no drop handler, so ProseMirror's own parser reads the drop: tokens are not matched to fields and the limit plugin refuses an over-limit drop (announced) instead of cutting it as paste does; an internal drag is fine
- **Recommended contract:** pending: add a drop handler that reuses the paste path of those formats, or accept and document
- **Contract status:** pending-decision (T51)
- **Why it matters:** drop and paste differ in the two formats that predate html
- **Covered by:** none; no test is written until ruled

### FM-TE-101 | Table cells run together when html is dropped or pasted

- **ID:** FM-TE-101
- **Category:** input-edge-case
- **Risk:** the text of two table cells is joined without a separator (`cell Acell B`)
- **Input that reveals it:** drop or paste a table with two cells into an html editor
- **Observed current behavior:** before the fix, paste and drop both gave `cell Acell Brow2 Arow2 B` (Chromium, real DOMPurify, synthetic events). After the fix, a table becomes one paragraph per row with a space between cells. A bare `<tr><td>` with no `<table>` is dropped by the browser parser before cleaning, so its cells still run together.
- **Recommended contract:** a space between cells, one paragraph per row, in the shared cleaning path (decided, option A)
- **Contract status:** confirmed (T52; the bare-row gap is accepted)
- **Why it matters:** words from different cells merge into one word
- **Covered by:** `formats/html/__test__/tables.spec.ts`, `clean-config.spec.ts`, `clean-cleaner.spec.ts`, `bds-text-editor.html-paste.spec.ts`, `bds-text-editor.html-drop.spec.ts`

### FM-TE-102 | The toolbar state is first computed after the first render

- **ID:** FM-TE-102
- **Category:** race-timing
- **Risk:** changing state inside `componentDidLoad` triggers Stencil's development warning, or the toolbar paints its first frame with the wrong pressed and value states
- **Input that reveals it:** mount an html editor whose html module is already cached; mount a text or whatsapp editor
- **Observed current behavior:** `componentDidLoad` defers the first refresh of the toolbar snapshot by one microtask instead of changing it inside the hook; the warning fired only when the html module was already cached (text and whatsapp did not trigger it); the first state is right
- **Recommended contract:** as observed
- **Contract status:** confirmed (T39, 2026-12-17)
- **Why it matters:** a state change in `componentDidLoad` triggers an extra render and a console warning for every html editor
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.toolbar-first-paint.spec.ts`; real browser: the playground logged no `toolbarSnapshot` warning after the change

### FM-TE-103 | The style controls read the style of a selected field chip

- **ID:** FM-TE-103
- **Category:** input-edge-case
- **Risk:** a selected chip shows the defaults in the Font, Size and color controls although it is styled
- **Input that reveals it:** select only a chip that carries font, size, color and background marks; select an unmarked chip
- **Observed current behavior:** `carriesStyle` counts a text node or a field node, so a styled chip shows its font, size and colors, and an unmarked chip reads the paragraph defaults
- **Recommended contract:** as observed
- **Contract status:** confirmed (T42, 2026-12-17)
- **Why it matters:** the controls would apply a change on top of a style the user cannot see
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/styles/__test__/style-commands.spec.ts`; real browser in Chromium

### FM-TE-104 | Mixed values across blocks in the Format, Font and Size controls

- **ID:** FM-TE-104
- **Category:** component-contract-bypass
- **Risk:** a selection across blocks shows the first block's value, so the control claims a state the selection does not have
- **Input that reveals it:** select all across a heading and a paragraph; a heading and a paragraph where only one has a Georgia mark; two paragraphs; pick Heading 2 while the Format reads Mixed
- **Observed current behavior:** Format reads Mixed when the blocks differ in type; Font and Size read Mixed only when the rendered family or size of the blocks differs (a heading and a paragraph with the same rendered family keep the family, and differ in size); the trigger is empty, no item is selected and the accessible name ends with Mixed; the color buttons stay mark-based; choosing an entry applies it to every selected block
- **Recommended contract:** as observed
- **Contract status:** confirmed (ruled by the user, T34, 2026-12-17)
- **Why it matters:** a wrong pressed state or value on a multi-block selection
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/blocks/__test__/block-commands.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/blocks/__test__/format-menu.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/tools/__test__/toolbar-state.spec.ts`; `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.html-tools.spec.ts`; real browser in Chromium, WebKit and through the React and Vue wrappers

### FM-TE-105 | A value menu left open when the editor stops being usable

- **ID:** FM-TE-105
- **Category:** state-transition
- **Risk:** the Format, Font, Size or Insert field list stays open, and acts, after the editor becomes disabled
- **Input that reveals it:** open each menu, then set `disabled`; set `readOnly`; open the Source view
- **Observed current behavior:** `disabled` closes every open value menu and re-enabling does not reopen it; `readOnly` removes the toolbar, so the lists go with it; the Source button closes an open list; the same holds through the React and Vue `disabled` prop; the scroll position of a reopened Size list and the End key in an open list belong to `bds-dropdown` and `bds-list-menu`
- **Recommended contract:** as observed; the two list details go to a `bds-dropdown` or `bds-list-menu` ticket
- **Contract status:** confirmed (T36, 2026-12-17); the two list details are pending in those components
- **Why it matters:** an open list on a disabled editor
- **Covered by:** `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-text-editor/__test__/bds-text-editor.value-menus.spec.ts` (disabled and re-enable); real browser in Chromium; React and Vue wrappers; the read-only and Source cases only in a real browser, see FM-TE-98

### FM-TE-106 | Toolbar layout and pressed styles checked only in browsers

- **ID:** FM-TE-106
- **Category:** visual
- **Risk:** a layout or style regression that no spec can see
- **Input that reveals it:** a toolbar at 300, 320 and 360px; a pressed toolbar button with keyboard focus and hover
- **Observed current behavior:** the toolbar and its container overflow by 0 at those widths after the hidden row-edge divider got a margin that keeps it inside the toolbar; a pressed button keeps the hover tint and the focus ring with keyboard focus (the hover shadow cannot show with the ring, as in `bds-button`); the toolbar icon contrast was accepted as built
- **Recommended contract:** as observed
- **Contract status:** confirmed (T35, T43, T44, 2026-12-17)
- **Why it matters:** a spec runs without a stylesheet, so these are only visible in a real browser
- **Covered by:** none, on purpose; manual playground scenarios and real-browser checks in Chromium, Firefox and WebKit

## Related component: bds-button-group

### FM-TE-60 | `bds-button-group` navigates with the selector that matched disabled buttons

- **ID:** FM-TE-60
- **Category:** component-contract-bypass
- **Risk:** inside a `bds-button-group` (role `toolbar`, not nested in another toolbar) arrow-key navigation can land on, or start from, a `bds-button` whose inner `<button>` is disabled, because the group still uses `bds-button:not([disabled]) button`, the selector FM-TE-40 removed from `bds-toolbar` and the editor. `bds-button` does not reflect `disabled`, so the host never has the attribute
- **Input that reveals it:** `bds-button-group` with a disabled `bds-button` among enabled ones; arrow keys, Home and End
- **Observed current behavior:** `_setupKeyboard` in `actions/bds-button-group/bds-button-group.tsx` (about line 125) passes `items: 'bds-button:not([disabled]) button'` to `setLinearNavigation`; `bds-button-group-keyboard.spec.ts` builds the same selector in its own helper, so it cannot see the difference. Not changed and not tested (out of scope of this task)
- **Recommended contract:** pending. Options: (a) use `button:not([disabled])`, as `bds-toolbar` now does; (b) keep it and treat a disabled button as a stop that navigation skips by another rule
- **Contract status:** pending-decision. The decision and the fix are tracked in `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §10, outside the editor's scope (2026-12-04)
- **Why it matters:** the editor's own button groups (`bds-button-group` with `variant="plain"`) sit inside `bds-toolbar`, so the group's keyboard setup is skipped there (`closest('[role="toolbar"]')`); the defect shows only for standalone groups
- **Covered by:** none; no test is written until ruled
