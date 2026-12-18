# Follow-up ticket from EOA-18739 and EOA-21589 — shared-component defects and decisions

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source plans:** `ai-work/plans/EOA-18739-bds-text-editor-v1.md` (tasks T12, T14, T15, T17, T18, T19, T20) and `ai-work/plans/EOA-21589-bds-text-editor-v2.md` (tasks T27, T29, T30, T33, T34)
**Suggested project:** EOA · type: Task · components: `bds-button`, `bds-popover`, `bds-dropdown`, `bds-button-group`, `bds-toolbar`, `bds-search-bar`, `bds-text-field`, `bds-calendar-grid`, shared `useFormField`, `KeyboardController` and the `bds-focus-ring` mixin

**Status (2026-12-03):** open, kept local on purpose (no Jira ticket yet). Nothing in §1 to §4, §6 and §7 was fixed by the EOA-18739 merge (`55cb2f08` on `release/current`). §5 was fixed in EOA-21589 (`2cf1506d`). §8 to §13 were found while building v2. §19 was found in the v3 spike (2026-12-04); its dependency shipped on 2026-12-11 but the defect is still open (see §19). §20 to §26 were found during EOA-22368 (phase 1, 2026-12-11). Re-checked against the code on 2026-12-11: §2 and §10 are unchanged.
**Overlaps:** §6 and §10 are the same component (`bds-button-group`); decide them together with §4. §13 and §8 both touch the shared keyboard and focus utilities. §3 re-enables the link popover arrow in `bds-text-editor` once fixed (remove `LINK_POPOVER_OPTIONS`). §4 and §5 share the keyboard handling of `bds-button-group` and `bds-toolbar`; decide them together. §6 is why the editor builds its toolbar group per render (`group-${index}-${tools}` keys).

## Jira fields (copy when creating)

- **Summary:** Shared components: fix defects found while building `bds-text-editor`
- **Type:** Task (umbrella; split into sub-tasks or separate tickets when picked up)
- **Links:** found during EOA-18739 (v1) and EOA-21589 (v2)

## Summary

Pre-existing defects and open decisions in shared components, found while building and testing `bds-text-editor` (v1 and v2). None is caused by the editor. Each item has its own acceptance criteria and can be picked up alone. §4 was planned for the next sprint (2026-11-20) and may be better as its own ticket.

## 1. Localizable validation messages across form components (was v1 T12)

`valueMissing` and `tooLong` messages in `bds-text-editor`, `bds-text-field`, `bds-color-picker`, `bds-date-picker` and `bds-file-picker` are English literals. Consumers localize them today through `errorMessage`.

- **Needs an ADR first:** placeholder syntax for `tooLong` (`{max}`) and plurals are not covered by ADR 0014. The v2 plan proposes ADR 0025 for strings with numbers or plurals; settle both together.
- **AC:** ADR accepted; then per-component work in its own plan.
- Effort: large (cross-cutting). Priority: medium.

## 2. `bds-button` accessible name and empty text (was v1 T14)

- With `experimentalSlotFixes`, `hasSlotContent(this.el)` in `componentWillLoad` is empty for default-slot text, so a text-only `bds-button` warns "No accessible name found".
- `bds-button` does not re-detect removed slot text, so the `--is-empty` class stays off. Visible effect in the editor: switching `fieldsButton` back to `icon` at runtime leaves the Fields trigger about 8px wider. `--is-empty` is only ever turned off from `handleTextSlotChange`, which does not fire when the text is removed.
- **AC:** no warning for a text-only button; removing the text restores `--is-empty`; specs for both.
- **Re-checked 2026-12-11 (EOA-22368):** unchanged. `componentWillLoad` still calls `hasSlotContent(this.el)` and `checkAccessibleName`, and `--is-empty` is still only updated from `handleTextSlotChange`. The raw playground showed no such warning in the final QA pass, but the React and Vue pack apps logged five "No accessible name found" warnings and five "Icon-only button" infos for buttons that do have slot text (raw not compared in that session).
- Effort: small. Priority: medium.

## 3. `bds-popover` arrow position (was v1 T15)

`bds-popover.setArrowPosition` hardcodes `left: 20px` for `top-start` and `bottom-start`, ignoring the trigger-centred `arrowData.x` from floating-ui. The editor's link popover hides its arrow because of this (`floatingOptions={ hideArrow: true }`).

- **Recommended:** use `arrowData.x` with only a minimum inset from the corner. Own commit, specs, stories and QA for every `top-start` and `bottom-start` popover.
- **Alternative (editor only):** `placement="bottom"`; the 320px popover overhangs the small button on both sides.
- `floatingOptions.offset` is a distance only, so it cannot align the arrow.
- **AC:** the arrow points at the centre of the trigger for every start placement; decide with design whether the link popover shows an arrow, then re-enable it in the editor.
- Effort: medium. Priority: low.

## 4. Dropdown menu keys leak to ancestor roving handlers (was v1 T18)

Pre-existing; reproduces on the EOA-20193 base (`4774509f`) in Chromium, WebKit and Firefox.

- **A.** With a `bds-dropdown` menu open, ArrowLeft, ArrowRight, Home and End close the menu and move focus to a `bds-button-group` or `bds-toolbar` button. This also happens with a dropdown directly in a `bds-toolbar`, with no group. Cause: the container's roving handler is bound on the host in the bubble phase with no check on the event target, and the dropdown does not stop these keys; with focus on a menu item the index lookup fails and focus moves anyway. Proposed fix: bind the menu keys in `bds-dropdown.tsx` and stop propagation for keys whose target is inside the list (the `stopPropagation` option on the dropdown's own bindings is untested).
- **B.** In a vertical `bds-button-group`, ArrowDown and ArrowUp on the dropdown trigger open the menu and the group then moves focus away: the menu ends closed in Chromium and WebKit and open in Firefox. Arrow navigation inside the menu is also taken by the group. Enter, Space and Tab still work. Needs a design decision (for example, the dropdown does not open on Up and Down inside a vertical group).
- **Evidence:** manual scenarios BG-01 to BG-07 (temporary playground section, no longer on `release/current`); agent memory notes `bds-button-group-dropdown-keyboard-hijack` and `base-vs-head-worktree-build-pnpm-symlink-hazard`.
- **AC:** with a menu open, none of the four keys moves focus out of it, in all three browsers; a decision recorded for B.
- Effort: medium. Priority: high (keyboard accessibility defect).
- **Related (EOA-22749, 2026-12-17):** the Size menu of `bds-text-editor` shows the same End behavior, and its list reopens at the previous scroll position with the selected item out of view; the scroll part is in `TBD-bds-dropdown-list-menu-scroll-and-end-key.md`.

## 5. `bds-toolbar` Tab-stop model (was v1 T20) — fixed in EOA-21589

**Status:** fixed in `2cf1506d` and `c7e5c5ca` (EOA-21589 T32); verified in Chromium and WebKit, and in all 20 toolbar stories. Kept here for the record.

Cause: `bds-toolbar` set its roving tabindex once in `componentDidLoad`, and its item filter dropped every item that inherited `visibility:hidden` from an unhydrated Stencil host (the editor, `bds-card-header`, `bds-collapse-header`, `bds-dialog`), so no item got a `tabindex`. The filter now ignores inherited hiding, and a `MutationObserver` re-syncs when items, `disabled`, `hidden`, `aria-hidden`, `style` or `class` change. The disabled-first-tool case (`bds-button` does not reflect `disabled`) was fixed in the toolbar and the editor; `bds-button-group` still has it (§10).

## 6. `bds-button-group` ignores children added after load (was v1 T19)

Validation, prop propagation and roving setup run once in `componentDidLoad`. A `bds-button` or `bds-dropdown` appended later gets no `size`, `color` or `variant` from the group, is an extra Tab stop (no roving `tabindex`), and a late wrapped child gets no warning. The button-group MDX describes the prop limitation ("Group children").

- **Proposed fix:** a `MutationObserver` or `slotchange` handler in `bds-button-group.tsx` that re-runs the three steps. Same component as §10; do both in one change.
- **AC:** a child appended after load receives the group props, joins the roving order and warns when wrapped; specs; the MDX limitation note removed.
- Effort: small to medium. Priority: low.

## 7. Focus on `reportValidity()` and blocked submit (was v1 T17)

Native `reportValidity()` and a blocked submit flag the editor but leave focus where it was. `bds-text-field` behaves the same way in Chromium, so a fix belongs in the shared `useFormField` and affects every form component.

- **AC:** decide whether the first invalid control takes focus; if yes, implement it in `useFormField` with specs for every form component that uses it, and a real `<form>` submit check in Chromium, WebKit and Firefox.
- Effort: medium. Priority: medium (affects every form component).

## 8. Forced-colours focus and hover indicators, library-wide (was v2 T27)

`bds-focus-ring` is a `box-shadow`, which forced-colours mode removes, and nothing in the library has a `@media (forced-colors: active)` fallback. With `forcedColors: active` a focused control shows no ring and hover is invisible. Seen first on the emoji picker cells; the same applies to every component that uses the mixin. Fixing one component would diverge from the others, so the fix belongs in the shared mixin (for example an `outline` that forced-colours mode keeps).

- **AC:** a decision on scope; the mixin keeps a visible focus and hover indicator in forced-colours mode; the components that use it are reviewed in Chromium with forced-colours emulation and in Windows high-contrast mode.
- Effort: large (touches every focusable component). Priority: medium (accessibility, WCAG 2.4.7 and 1.4.11). Needs its own plan before work starts.

## 9. `bds-search-bar` Escape handling (was v2 T29 and T30)

Found by the EOA-21589 browser QA of the Escape change (`cdc704f5`, `4b4401ac`, `8d047151`). Both are pre-existing and need a decision.

- **A. The first `Escape` is swallowed after the text is deleted by hand (T29).** After typing and deleting by hand, `typedText` is `''` (not `null`), so `clearsQuery` in `listenKeydown` is true, the first `Escape` is consumed although nothing clears, and an enclosing popover needs a second `Escape`. The plain bar behaves the same. Proposed fix: treat an empty `typedText` as nothing to clear.
- **B. Inner events leak, and `Escape` arrives `defaultPrevented` (T30).** The inner list popover's `bdsOpen` and `bdsClose` bubble out of the search bar to an enclosing popover, so a consumer listening on the outer popover without checking `event.target` sees them. In items mode an `Escape` that bubbles has `defaultPrevented` true; the source is between the input and `bds-text-field`, not the bar's own handlers. A consumer that skips `Escape` when `defaultPrevented` would ignore it. Investigate the source before deciding.
- **AC:** A: the first `Escape` after a manual delete reaches an enclosing popover, with a spec; B: decision recorded and, if changed, specs for the event boundary.
- Effort: small (A) and medium (B). Priority: low to medium.

## 10. `bds-button-group` keyboard selector treats a disabled button as enabled (was v2 T33)

`bds-button-group.tsx` passes `items: 'bds-button:not([disabled]) button'` to `setLinearNavigation`. `bds-button` does not reflect `disabled` on its host, so a disabled button's inner `<button disabled>` still matches, and a disabled first button keeps the only `tabindex="0"`. This is the selector EOA-21589 removed from `bds-toolbar` and the editor (`c7e5c5ca`). Only standalone groups are affected, because a group inside a toolbar skips its own keyboard setup. Its keyboard spec builds the same selector in a helper, so it cannot see the defect (catalog row FM-TE-60).

- **Re-checked 2026-12-11:** still `items: 'bds-button:not([disabled]) button'` (`bds-button-group.tsx` line 125). EOA-22368 added `aria-disabled` soft-disabling; that button stays focusable by design, so the selector change must keep matching it and exclude only the native `disabled` inner button.
- **Proposed fix:** the same selector change (`button:not([disabled])`), with a spec on the real component.
- **AC:** a group whose first button is disabled gives its first enabled button the `tabindex="0"`; arrow keys skip disabled buttons; spec.
- Effort: small. Priority: low to medium. Do it with §6.

## 11. `bds-text-field` input has no `color` rule (was v2 T34)

The `<input class="bds-text-field__control">` has no `color` rule in the shared `form-field-control` mixin, so it renders the browser default `rgb(0,0,0)` in every theme, while the shell colour is `--boreal-text-default` (engage `rgb(39,42,47)`). The editor's text uses the token, so an editor and a text field side by side differ slightly. Found by the EOA-21589 T21 browser check.

- **Proposed fix:** `color: inherit` in the shared control mixin, which affects every component that uses it. Needs a visual pass in all four themes.
- **AC:** the input text colour equals the shell colour in all four themes for every component that uses the mixin; visual review.
- Effort: small to medium. Priority: low.

## 12. `bds-calendar-grid` roving tab stop does not follow focus (bug report 2026-12-01)

The roving tab stop does not follow focus that is not a keyboard move or a parent re-render (a mouse click, or `focus()` from a script), so Tab and Shift+Tab return to the wrong cell. The cause is in the shared `KeyboardController`, which never syncs the roving tab. The emoji picker got a local fix (`8d047151`, an `onFocusin` handler on the grid), and the picker's version of the bug is closed.

- **Reference:** `ai-work/qa/bug-reports/2026-12-01-bds-calendar-grid-bug-001.md` and catalog row FM-CG-22 (pending-decision).
- **AC:** decide between fixing `KeyboardController` once and a per-component handler; the date picker follows focus with a spec and a browser check.
- Effort: small to medium. Priority: low (P3).

## 13. Guideline: lazy-only Stencil APIs in component code

`componentOnReady` exists only in the lazy loader build, so code that calls it fails in the custom-elements build the React and Vue wrappers use (EOA-21589 T35, fixed in `0bcc5779` for the emoji picker, the only non-test caller). Specs cannot catch it because `newSpecPage` provides the method.

- **AC:** a note in `ai-docs/guidelines/stencil-best-practices.md` that lazy-only APIs must not be used in component code, with the `whenComponentReady` helper as the portable pattern; check whether a lint rule or a build check can flag new uses.
- Effort: small. Priority: low.

## 14. `bds-dropdown` menu in Firefox: clipped focus ring and `:focus-visible` (found in EOA-21589 T16)

In Firefox, in a scrolling Fields menu (14 items, after ArrowDown 13 times) the focused last item sits 6 px past the scroller edge and its 3px ring is cut off; the top edge is fine (4 px gap), and Chromium and WebKit are fine. Also in Firefox, `:focus-visible` is false on the first item reached with ArrowDown (true on later items). Both are in the shared `bds-dropdown` and `bds-list-menu`, not the editor.

- **AC:** the ring is fully visible at the bottom of a scrolling list in all three browsers; `:focus-visible` is true for every item reached by the keyboard; browser checks in all three.
- Effort: small to medium. Priority: medium (keyboard accessibility in Firefox).

## 15. Field border and focus-ring contrast in the brand themes (found in EOA-21589 T16)

Measured in Chromium on the editor (white background): the container border is 1.28:1 (engage), 1.28:1 (connect), 1.22:1 (protect) and 1.32:1 (proximus), and the focus ring is about 1.8:1 in engage (158,197,255) and 2.0:1 in proximus (152,180,255), against 3:1 for UI boundaries and focus indicators (WCAG 1.4.11 and 2.4.11). Connect (5.7:1) and protect (6:1) pass the ring. The tokens are shared by the form components, so the values probably apply to `bds-text-field` and the others too. Text contrast is fine (10.5 to 14.4:1).

- **AC:** a decision with design on the border and ring tokens for engage and proximus (and the border for every theme); if changed, a contrast check across the form components and a visual review.
- Effort: medium (token change, visual review). Priority: medium (accessibility claim). Related to §8 (forced colours and the focus ring mixin).

## 16. First mouse open of the emoji picker focuses the search field late (found in EOA-21589 T42)

On the first open after page load the picker loads a waterfall of lazy chunks and about 200 KB of emoji data before it renders the search field, so focus stays on the trigger for about 50 to 300 ms locally (70 to 150 ms click to focus on a fast machine) and for seconds on a slow link. Later opens are cached. Not a loss of focus: 288 cold runs ended with focus in the search field in Chromium, WebKit and Firefox, on production and dev builds. Decided not to change in EOA-21589 (2026-12-03).

- **Possible improvements:** (A) move focus into the picker host at once (`tabindex="-1"` on the host and `host.focus()` in `setupEmojiPicker`), then upgrade to the search field only if focus is still on the trigger or the host, with a guard against stealing focus the user moved elsewhere; (B) prefetch the emoji data on `pointerenter` or `focusin` of the Emoji button; (D) focus-on-open in `bds-popover`, for every popover that holds a dialog.
- **AC:** if taken up, focus is inside the popover within one frame of opening and on the search field once loaded, in all three browsers, with a throttled-CPU and a delayed-network check.
- Effort: small to medium. Priority: low.

## 17. Emoji picker: Retry does not recover after a failed data download (found in EOA-21589 T36)

Retry cannot recover in the same page after the emoji data download fails, in Chromium, WebKit and Firefox: the loader clears the rejected entry and calls `import()` again, but the browser keeps the failed module request (no new request is made, and a native `import()` of the same URL rejects at once), whatever the error (abort, 500, 404, wrong content type) and the server headers. A page reload recovers it; `?x=1` on the URL loads. EOA-21589 keeps the Retry button and documents the reload. 40 runs per browser, QA head-to-head 2026-12-03.

- **Option:** a fetch-based JSON loader that bypasses the module map (asset-path plumbing for the lazy and custom-elements builds, no tree-shaking of the data); a cache-busting dynamic specifier would defeat Stencil and bundler chunking.
- **AC:** after a failed download and a restored network, Retry loads the picker in the same page in all three browsers, in the raw, React and Vue builds; specs for the loader's retry; no extra request on the success path.
- Effort: medium. Priority: low (an uncommon failure; a reload works).

## 18. Chromatic snapshots and mutation testing for the editor and the picker (closed here on 2026-12-04)

**Status (2026-12-04):** nothing left in this draft. Mutation testing moved to the v3 ticket `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md`. The Chromatic snapshots were dropped (decision, user): they have to run in the CI/CD pipeline, which is not available for this work. The text below is kept as the record.

**Re-scoped (2026-12-09, user):** v3 phase 1 (EOA-22368, task T21) runs Stryker on the five helper units only. `bds-text-editor.tsx`, `bds-emoji-picker.tsx` and `bds-toolbar.tsx` are dropped from mutation testing: a run on `bds-text-editor.tsx` alone was 1,149 mutants, several hours, and it swapped the 18 GB machine (measured 2026-12-07). Baseline scores: `counter.ts` 86.96%, `limit.ts` 100%, `plain-paste.ts` 91.23%, `serializer.ts` 96.1% (`ai-work/qa/mutation-reports/mutation-bds-text-editor-EOA-22368-baseline.md`).

- **Chromatic in all four brand themes (was v2 T18, dropped 2026-12-02):** it cannot run locally. EOA-21589 replaced it with a manual four-theme check (test plan case TC-29). **AC:** snapshots of every editor state and the picker in engage, connect, protect and proximus, reviewed and accepted.
- **Mutation testing (was v2 T19, deferred to v3 on 2026-12-02):** resource-heavy, and the unit coverage is already high (99.7% statements on `bds-text-editor.tsx`, 100% on `bds-toolbar.tsx`). Only temporary hand mutations were run (ten on the editor, six on the T38 change, five on the toolbar, plus the helper and `focusEmojiPicker` checks), and all of them failed at least one test. **AC:** Stryker on `serializer.ts`, `counter.ts`, `plugins/limit.ts`, `plugins/plain-paste.ts`, `emojiSearch.ts`, `bds-text-editor.tsx`, `bds-emoji-picker.tsx` and `bds-toolbar.tsx`, with a score of at least 90% per unit and the survivors closed in the existing specs.
- Effort: medium (mutation), small (snapshots, once Chromatic is available). Priority: low.

## 19. `bds-toolbar` text-formatting stories: unnamed buttons with no pressed state (found in the v3 spike, 2026-12-04)

The "Text formatting toolbar" (`TextFormattingBar`) and "Rich content editor toolbar" (`RichContentEditorToolbar`) stories in `apps/boreal-docs/src/stories/layouts/bds-toolbar/bds-toolbar.stories.ts` set `aria-label` and `aria-pressed` on the `bds-button` host, but `bds-button` passes only its `label` prop to the inner `<button>`. In the published Storybook (checked 2026-12-04) the Bold button's inner `<button>` has no `aria-label`, no `aria-pressed` and no text, and the "No accessible name found" warning fires 10 times on the page. The "pressed" Align left button (`color="primary"`) looks like the others. The divider is a local `div` with a hard-coded fallback colour instead of `bds-divider`, and the story's JSDoc lists a font-size spin input and a night-mode toggle that the markup does not render.

- **Depends on:** `bds-button` forwarding host `aria-pressed` to its inner button. **Shipped 2026-12-11** (EOA-22368 T8, with live updates). The stories' `aria-pressed` now reaches the inner button; `bds-button` gets no pressed variant, so the visible state stays the story's own styling.
- **Re-checked 2026-12-11:** the defect is still open. `bds-button` forwards only `aria-pressed`, `aria-disabled` and `aria-keyshortcuts` from the host; `aria-label` on the host is not forwarded, and the inner button's name comes from the `label` prop. Both stories (`bds-toolbar.stories.ts`, `TextFormattingBar` and `RichContentEditorToolbar`) still use host `aria-label`, so the icon buttons remain unnamed. The fix is `label="Bold"` and the like, as the AC says.
- **AC:** both stories name icon buttons with `label`, and `aria-pressed` reaches the inner button; no "No accessible name found" warning on the page; the pressed buttons look pressed (story-local style, or drop the misleading `color="primary"`); dividers use `bds-divider`; the JSDoc matches the markup.
- Effort: small. Priority: low (docs only; pick up after the forwarding ships).

## 20. Disable or explain Bold, Italic and Strikethrough inside a code range (found in EOA-22368, 2026-12-11)

Inside a code range the three mark buttons stay enabled and a click or shortcut does nothing: the toggle is not dispatched, the value and the live region do not change. Decided in EOA-22368 (T25) as a silent no-op; "disable inside code" was left as a polish item (catalog row FM-TE-74).

- **AC:** decide between disabling the buttons inside code, announcing the refusal, or keeping the no-op; if disabling, use the `aria-disabled` soft-disable so the buttons stay reachable by arrow keys; specs and a manual check.
- Effort: small. Priority: low. Needs a decision first.

## 21. `bds-tooltip`: a hover-opened tooltip does not close on Escape (found in EOA-22368, 2026-12-11)

A tooltip opened by hover stays open when Escape is pressed with the pointer over the trigger (Chromium, Firefox and WebKit; confirmed again on 2026-12-11, four checks in Chromium); one opened by keyboard focus closes. WCAG 1.4.13 asks for content shown on hover to be dismissible without moving the pointer (catalog row FM-TE-82).

- **AC:** Escape closes a hover-opened tooltip while the pointer stays over the trigger, without changing the focus-opened behaviour; specs; manual check in the three browsers.
- Effort: small. Priority: medium (accessibility).
- **Re-confirmed in EOA-22749 (2026-12-17):** failure mode FM-TE-82; a standalone draft exists as `TBD-bds-tooltip-dismiss-on-escape.md`, so file one of the two.

## 22. `bds-popover` writes disclosure attributes on the `bds-button` host (found in EOA-22368, 2026-12-11)

The managed popover writes `aria-describedby`, `aria-haspopup` and `aria-expanded` onto the `bds-button` host, where they do nothing for assistive technology, so the editor's emoji and link buttons probably never expose `aria-expanded` (catalog row FM-TE-84). `bds-button` now forwards `aria-pressed`, `aria-disabled` and `aria-keyshortcuts` to the inner button, so the same mechanism could carry these.

- **AC:** confirm with the accessibility tree what the inner button exposes today; decide whether `bds-button` forwards the three disclosure attributes or the popover writes to the inner button; specs; a screen-reader check.
- Effort: small to medium. Priority: medium (accessibility). Needs a decision first.

## 23. Wrapper warnings and pack-script leftovers (found in EOA-22368, 2026-12-11)

- The React and Vue pack apps log five load-time "No accessible name found" warnings and five "Icon-only button" infos for `bds-button` elements that have slot text (related to §2; raw not compared in that session).
- `scripts-boreal` `publish.js` leaves modified package files, tarballs and the `pnpm dev` child process behind after SIGINT.
- The `bds-button` SCSS mixin is included 12 times, so each new rule repeats per variant (about 967 bytes gzipped in EOA-22368).
- Other `bds-button` users could adopt the opt-in `aria-disabled`: `bds-pagination` previous and next, and the `bds-date-picker` header buttons (catalog row FM-TE-85).

- **AC:** per bullet; each can be its own sub-task. Do the first with §2.
- Effort: small each. Priority: low.

## 24. `bds-button` look of the soft-disabled and disabled states (found in EOA-22368, 2026-12-11)

- An unavailable toolbar button (`aria-disabled="true"`, the Emoji tool at the limit) has a white background where the native-disabled one is transparent. It is visible only on a non-white editor background.
- A disabled `color="primary"` `bds-button` is white text on light blue (`rgb(158, 197, 255)`), a low contrast; the soft-disabled and the native-disabled primary buttons look identical (catalog row FM-TE-83).

- **AC:** decide whether the soft-disabled look should match the native-disabled one (transparent background); check the disabled primary contrast against the design and the tokens; specs or a story for each state.
- Effort: small. Priority: low. Needs a design check first.

## 25. `bds-popover`: Escape returns focus to the editor body, not the trigger (found in EOA-22368, 2026-12-11)

Pressing Escape inside the editor's emoji popover returns focus to the editing area, not to the Emoji button that opened it. It is pre-existing (it also happens in the earlier emoji and link flow), unlike the Fields menu, where Escape returns focus to the trigger, the usual menu pattern (catalog row FM-TE-82). The editor's own focus return after a refused or successful pick is a separate, decided rule (FM-TE-22 and FM-TE-25).

- **Standards check (2026-12-14, W3C pages read):** no WCAG 2.2 success criterion requires focus to return to the trigger or Escape to dismiss (2.1.1, 2.1.2 and 2.4.3 pass; the trigger return appears only in informative text). The APG menu pattern requires Escape to return focus to the menu button, and the APG dialog pattern returns focus to the opener by default, with an exception when the task completed in the dialog leads to a next step (a pick, not a cancel). So Escape from a popover landing in the editor is an APG departure, not a WCAG failure. Also check SC 2.4.3 failure F85: popover content must follow its trigger in the Tab order.
- **AC:** decide whether Escape from a popover returns focus to its trigger or to the editor; if the trigger, change the editor's popover handling and add specs; manual check with the keyboard in the three browsers.
- Effort: small. Priority: low to medium (keyboard users). Needs a decision first.

## 26. Watch items from EOA-22368 (not reproduced, no ticket)

- The pressed icon's computed colour in forced colours differs between Chromium (white) and Firefox and WebKit (navy), with no known cause. Check on real Windows High Contrast and real Safari before deciding.
- The first click after picking a field was swallowed once (not isolated).
- The Fields menu was once hidden at size 0 after many editors had been used (not reproduced).

- **AC:** none until one reproduces; then open a bug with the steps.

