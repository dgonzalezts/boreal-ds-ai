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
- **Covered by:** none yet; the spec is in the scope of the v3 ticket (`ai-work/tickets/TBD-bds-text-editor-v3.md`)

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
