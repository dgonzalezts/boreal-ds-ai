# Failure-Mode Catalog — bds-emoji-picker

Created 2026-11-30 with the picker specs (EOA-21589 T8), audited cold against `bds-emoji-picker.tsx` and `helpers/{emojiData,emojiSearch,emojiSupport,flagSupport}.ts` at `a6d02e54`, not against the plan's list.

Spec files: `packages/boreal-web-components/src/components/forms/bds-text-editor/bds-emoji-picker/__test__/bds-emoji-picker.{basics,search,data,a11y,keyboard,support}.spec.ts`, with shared fixtures in `bds-emoji-picker.test-utils.ts`. Paths below are relative to that `__test__` folder.

Summary: 27 rows, 27 `confirmed` (FM-EP-01 to FM-EP-27), 0 `pending-decision`. FM-EP-20 was resolved by the search bar's Escape-propagation change. Rows FM-EP-21, FM-EP-22 and FM-EP-24 were closed by the picker fixes (T28); FM-EP-23, FM-EP-25 and FM-EP-26 are accepted contracts with no code change.

Environment notes that shaped the specs:

- `jest.mock` is not hoisted by Stencil's transform, so the helpers are replaced with `jest.spyOn` on the module namespace (`mockPickerHelpers`). The helpers' module-level caches are reset with `jest.resetModules()` plus `jest.requireActual`, only in `bds-emoji-picker.support.spec.ts`; `resetModules` breaks `newSpecPage`, so no spec mixes the two.
- mock-doc ignores `AbortSignal`, so a controller re-attached to the same table would double-handle keys in specs only. The keyboard spec patches `addEventListener` (`honourAbortSignals`) to honour `signal`, as browsers do.
- `Array.isArray(module) ? module : module.default` in `emojiData.ts` is only reachable through the `default` branch under the spec transpile (`__importStar` wraps an array module), so the array branch cannot be covered.

---

## Confirmed

### FM-EP-01 | Emoji of versions the device cannot draw are hidden

- **ID:** FM-EP-01
- **Category:** equivalence
- **Risk:** black boxes in the grid for emoji newer than the platform font; unusable picks
- **Input that reveals it:** a version whose candidates draw grey, blank or mostly transparent; a category whose emoji are all hidden
- **Observed current behavior:** `filterSupportedEmoji` removes every emoji of an unsupported version from all categories, drops categories left empty, returns the same array when nothing is hidden, never mutates the input
- **Recommended contract:** a version is supported when at least one of up to five evenly spread candidates (singles preferred over sequences) draws in colour; versions below 11 are never checked; verdicts are cached per version; categories and their tabs disappear when empty; search only sees the kept emoji
- **Contract status:** confirmed (plan T26 and its manual test)
- **Why it matters:** visible defect on older Windows and Android devices
- **Covered by:** `bds-emoji-picker.support.spec.ts` describe blocks "filterSupportedEmoji with a reliable canvas", "candidates", "cache"; `bds-emoji-picker.basics.spec.ts::'applies the support filter to the loaded categories'`; `bds-emoji-picker.search.spec.ts::'searches only the emoji the support filter keeps'`

### FM-EP-02 | An unreliable canvas hides nothing

- **ID:** FM-EP-02
- **Category:** null-empty
- **Risk:** privacy modes return blank pixel data; hiding on that signal would empty the picker
- **Input that reveals it:** control emoji (🙂) not drawn in colour; `getContext` returning `null` or throwing; `getImageData` throwing
- **Observed current behavior:** control failure returns the input groups and draws no candidate; the control is drawn once per module; a missing context or any thrown error returns the input groups and caches no verdict
- **Recommended contract:** when the canvas cannot be trusted every emoji stays visible
- **Contract status:** confirmed (plan T26)
- **Why it matters:** a false negative removes real emoji for privacy-mode users
- **Covered by:** `bds-emoji-picker.support.spec.ts` describe blocks "filterSupportedEmoji control emoji", "failure handling"

### FM-EP-03 | A sequence that breaks apart counts as not rendered

- **ID:** FM-EP-03
- **Category:** boundary
- **Risk:** multi-part emoji (ZWJ sequences) showing as several glyphs side by side
- **Input that reveals it:** a candidate sequence measured at 1.5 times the reference emoji width or more; a single code point or a variation-selector emoji that measures wide
- **Observed current behavior:** only sequences are width-checked against `😀`; the variation selector is ignored when deciding if a glyph is a sequence; an unmeasurable reference accepts sequences
- **Recommended contract:** a sequence at about 1.5 times the reference or more is hidden; single glyphs are never width-checked
- **Contract status:** confirmed (plan T26: "about 1.5 times or more")
- **Why it matters:** broken family and profession emoji
- **Covered by:** `bds-emoji-picker.support.spec.ts` describe block "filterSupportedEmoji sequences"

### FM-EP-04 | Flag emoji detection and removal

- **ID:** FM-EP-04
- **Category:** equivalence
- **Risk:** Windows renders flags as two letters; the Flags tab and its search hits would show letter pairs
- **Input that reveals it:** the flag measured and drawn like its two regional letters; no canvas; a thrown error
- **Observed current behavior:** `supportsFlagEmoji` compares measured widths then pixels, defaults to supported when a context is missing or anything throws, and caches the result; the picker removes the `flags` group before the support filter, so the tab and search results lose it
- **Recommended contract:** unsupported flags remove the Flags category from the tabs and from results; detection runs once and never sniffs the user agent
- **Contract status:** confirmed (plan T5, T6)
- **Why it matters:** visible defect on Windows
- **Covered by:** `bds-emoji-picker.support.spec.ts` describe block "supportsFlagEmoji"; `bds-emoji-picker.search.spec.ts` describe block "flags"

### FM-EP-05 | Loader cache per locale, cleared by a rejection

- **ID:** FM-EP-05
- **Category:** race-timing
- **Risk:** re-downloading the dataset on every mount, or a permanently failed locale after one network error
- **Input that reveals it:** two callers for one locale; a failing import followed by a retry; one locale failing while another is cached
- **Observed current behavior:** one promise per locale, shared by concurrent callers, deleted when the import rejects; `.default` or a raw array both unwrap
- **Recommended contract:** one import per locale per page; a failure never sticks; a failing locale never evicts another
- **Contract status:** confirmed (plan T5)
- **Why it matters:** data cost and retry correctness
- **Covered by:** `bds-emoji-picker.support.spec.ts` describe block "loadEmojiGroups"

### FM-EP-06 | A stale load never overwrites a newer one

- **ID:** FM-EP-06
- **Category:** race-timing
- **Risk:** switching locale while the first request is slow shows the wrong language or a stale error
- **Input that reveals it:** `locale` changed before the first load settles; the first load then resolves or rejects last
- **Observed current behavior:** `loadRequestId` discards any result or failure that is not the latest
- **Recommended contract:** only the latest request updates state, for both success and failure
- **Contract status:** confirmed
- **Why it matters:** wrong-language picker, phantom error banner
- **Covered by:** `bds-emoji-picker.data.spec.ts::'ignores a slower response for a locale that is no longer current'`, `::'ignores a late failure for a locale that is no longer current'`

### FM-EP-07 | Locale change keeps the active category and the query

- **ID:** FM-EP-07
- **Category:** equivalence
- **Risk:** the user loses their place when the editor's locale changes
- **Input that reveals it:** `locale` set while a non-first category or a query is active; a dataset that no longer has the active category
- **Observed current behavior:** the active key is kept when present, otherwise the first category is selected; the query is kept and results are recomputed against the new dataset; a spinner shows while loading
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan: "locale change reloads and keeps the active category and query")
- **Why it matters:** continuity; avoids a blank panel
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "locale"; `bds-emoji-picker.data.spec.ts` describe block "locale switching"

### FM-EP-08 | Invalid locale falls back to English with a warning

- **ID:** FM-EP-08
- **Category:** equivalence
- **Risk:** an untyped consumer passing `fr` loads nothing
- **Input that reveals it:** `locale="fr"` at creation or set later
- **Observed current behavior:** `validatePropValue` resets to `en`, warns, and the English dataset loads
- **Recommended contract:** as observed
- **Contract status:** confirmed (project enum-prop convention)
- **Why it matters:** wrapper and HTML consumers are untyped
- **Covered by:** `bds-emoji-picker.basics.spec.ts::'falls back to english and warns when the locale is invalid'`, `::'falls back to english when the locale becomes invalid after mount'`

### FM-EP-09 | Labels merge and react

- **ID:** FM-EP-09
- **Category:** equivalence
- **Risk:** a partial override dropping the other defaults, or a late change not rendering
- **Input that reveals it:** `labels` with one key; `labels` replaced after mount
- **Observed current behavior:** `labelsMerged` starts from `DEFAULT_EMOJI_PICKER_LABELS` and overrides a key only when its value is not `undefined`, read on every render (an explicit empty string still overrides; see FM-EP-21)
- **Recommended contract:** omitted keys keep their defaults; changes render
- **Contract status:** confirmed (plan T4, ADR 0014)
- **Why it matters:** localisation
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "labels"

### FM-EP-10 | Loading, error and retry states

- **ID:** FM-EP-10
- **Category:** race-timing
- **Risk:** a stuck spinner, a stuck error, or a retry that leaks its click upward
- **Input that reveals it:** a rejected load; Retry clicked; retry failing again
- **Observed current behavior:** spinner (`md`, labelled by `labels.loading`) while loading; `role="alert"` text plus a Retry `bds-button`; Retry stops propagation and reloads with the current locale; one picker failing does not affect another
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T6)
- **Why it matters:** offline recovery
- **Covered by:** `bds-emoji-picker.data.spec.ts` describe blocks "loader states", "per-picker locale"; `bds-emoji-picker.basics.spec.ts` describe block "loading state"; `bds-emoji-picker.a11y.spec.ts` describe block "status messages"

### FM-EP-11 | `setFocus` waits for the load and handles the error state

- **ID:** FM-EP-11
- **Category:** race-timing
- **Risk:** focusing before the search field exists (the editor popover calls it on open)
- **Input that reveals it:** `setFocus()` while loading; after a failed load; with no categories
- **Observed current behavior:** waits for the pending load (re-checks if a newer load started), focuses the search input of the rendered panel, the Retry button in the error state, and resolves without focusing when there is no search bar
- **Recommended contract:** as observed; never throws or hangs
- **Contract status:** confirmed (plan T6)
- **Why it matters:** keyboard users opening the picker
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "setFocus"

### FM-EP-12 | One selection event per activation

- **ID:** FM-EP-12
- **Category:** race-timing
- **Risk:** double insertion if both a key handler and the native click fired
- **Input that reveals it:** Enter or Space on a focused emoji button
- **Observed current behavior:** only the `click` handler emits `bdsEmojiSelect`; the grid controller has no activate handler, and Enter and Space keydown are not cancelled, so the native button fires one click
- **Recommended contract:** exactly one `bdsEmojiSelect` per activation, payload `{ emoji, label }`, bubbling to ancestors
- **Contract status:** confirmed (plan T5 manual test: exactly one event each)
- **Why it matters:** duplicate emoji in the editor
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "selection"; `bds-emoji-picker.keyboard.spec.ts` describe block "selection with Enter and Space"

### FM-EP-13 | Inner events stay inside the picker; tab bar keys stay in the panel

- **ID:** FM-EP-13
- **Category:** component-contract-bypass
- **Risk:** the search field's `bdsInput`, `bdsClear`, `bdsSearch`, `valueChange`, `bdsFocus`, `bdsBlur`, `bdsChange` or `bdsValidationChange` and the tab group's `bdsTabSelect` reaching the editor or a form; ArrowLeft, ArrowRight, Home and End typed in the grid or search field switching category
- **Input that reveals it:** each event dispatched from the search field; keys dispatched inside a panel; an unknown tab name in `bdsTabSelect`
- **Observed current behavior:** JSX handlers and host `@Listen` handlers stop propagation; `stopTabBarKeys` stops the four keys at each panel; an unknown tab name is ignored; Escape, Tab and other keys still bubble
- **Recommended contract:** as observed; listeners on an ancestor never see inner events
- **Contract status:** confirmed (plan T6, composite light DOM event boundary)
- **Why it matters:** the editor sits in a form and a popover
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe blocks "event boundary", "categories"; `bds-emoji-picker.keyboard.spec.ts` describe block "tab bar keys"

### FM-EP-14 | Search matching, order and de-duplication

- **ID:** FM-EP-14
- **Category:** equivalence
- **Risk:** "corazon" missing "Corazón", a duplicated emoji, results out of dataset order
- **Input that reveals it:** mixed case, accents (composed and decomposed), padding spaces, an emoji present in two categories, tag-only matches
- **Observed current behavior:** `searchEmoji` normalises query, label and tags (trim, lower case, NFD, strip combining marks), matches by substring, keeps the first occurrence per unicode in dataset order, returns `null` for an empty or whitespace query and `[]` for no match
- **Recommended contract:** as observed; the input is never mutated
- **Contract status:** confirmed (plan T5)
- **Why it matters:** Spanish users type without accents
- **Covered by:** `bds-emoji-picker.search.spec.ts` describe block "searchEmoji" and "results"

### FM-EP-15 | Results announcement and no-results state

- **ID:** FM-EP-15
- **Category:** boundary
- **Risk:** "1 results", silent empty search, a grid with no cells
- **Input that reveals it:** zero, one and several results; no query; a category with no emoji
- **Observed current behavior:** the live region (`aria-live="polite"`, `aria-atomic="true"`) is empty without a query, `${n} ${resultsSingular}` only for exactly one, `${n} ${resultsPlural}` otherwise, `noResults` for none; the grid is replaced by a `<p>` with the no-results text; the heading becomes `labels.searchResults` and names the grid
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T6)
- **Why it matters:** screen reader feedback
- **Covered by:** `bds-emoji-picker.search.spec.ts` describe blocks "live region", "no results"; `bds-emoji-picker.a11y.spec.ts` describe blocks "grid semantics", "search and results"

### FM-EP-16 | Selecting a category clears the query

- **ID:** FM-EP-16
- **Category:** equivalence
- **Risk:** a stale query hiding the category the user chose
- **Input that reveals it:** a click or an arrow key on the tab bar while a query is active
- **Observed current behavior:** the tab-select handler sets the active key, clears the query and the results; with automatic activation, arrow keys, Home and End on the tab group select categories and wrap
- **Recommended contract:** as observed; only the active panel renders content
- **Contract status:** confirmed (plan T6)
- **Why it matters:** the plan's own decision for the single search-in-panel layout
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "categories"; `bds-emoji-picker.keyboard.spec.ts` describe block "category tabs"

### FM-EP-17 | Grid keyboard navigation, one tab stop, controller lifecycle

- **ID:** FM-EP-17
- **Category:** component-contract-bypass
- **Risk:** several tab stops, wrapping across rows, a stale controller on a replaced grid or after removal
- **Input that reveals it:** arrows, Home, End, Ctrl+Home, Ctrl+End; a shorter last row; a category switch or a query; removing the picker
- **Observed current behavior:** `KeyboardController.setGridNavigation` over rows of eight, `wrap: false`, roving tabindex with the first cell as the only stop; the controller is attached again only when the grid element or its set of buttons changed (FM-EP-22), detached when no grid exists and on disconnect, and attached again on reconnect
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T5, T6)
- **Why it matters:** WCAG grid pattern
- **Covered by:** `bds-emoji-picker.keyboard.spec.ts` describe blocks "arrow keys", "Home and End", "single tab stop", "after the grid re-renders", "controller lifecycle"

### FM-EP-18 | Roles, labels and ids

- **ID:** FM-EP-18
- **Category:** component-contract-bypass
- **Risk:** unnamed controls, duplicate ids across two pickers on a page
- **Input that reveals it:** two pickers mounted together
- **Observed current behavior:** `grid`/`row`/`gridcell` roles, `aria-label` on the table equal to the heading, emoji buttons labelled by the emoji name with `aria-hidden` glyphs, tabs labelled by the category name with `aria-hidden` glyphs, tab and panel ids built from a per-instance `createId` prefix
- **Recommended contract:** as observed
- **Contract status:** confirmed (plan T6)
- **Why it matters:** accessibility and multiple pickers per page
- **Covered by:** `bds-emoji-picker.a11y.spec.ts` (all describe blocks)

### FM-EP-19 | An empty dataset does not throw

- **ID:** FM-EP-19
- **Category:** null-empty
- **Risk:** an exception from `activeGroupKey` or the panel render when no category is left
- **Input that reveals it:** the loader resolving `[]`
- **Observed current behavior:** the picker reaches the ready state with no tabs and no error; `setFocus` resolves
- **Recommended contract:** never throws or leaves the spinner on (what is shown instead is FM-EP-24)
- **Contract status:** confirmed
- **Why it matters:** robustness of a generated dataset
- **Covered by:** `bds-emoji-picker.data.spec.ts::'renders an empty picker without failing when the dataset has no categories'`; `bds-emoji-picker.basics.spec.ts::'resolves without focusing anything when there is no search field to focus'`

### FM-EP-21 | Explicit `undefined` label values keep the defaults

- **ID:** FM-EP-21
- **Category:** null-empty
- **Risk:** wrappers or consumers passing `{ noResults: undefined }` would get an empty placeholder and an empty no-results message
- **Input that reveals it:** `labels = { searchPlaceholder: undefined, noResults: undefined, ... }`; an explicit empty string
- **Observed current behavior:** `labelsMerged` overrides a default only when the label value is not `undefined`; an explicit empty string still overrides (before T28 the spread copied the `undefined` and blanked the placeholder, the no-results text and the announcement)
- **Recommended contract:** `undefined` keys are ignored and every English default stays; an empty string is a deliberate override; a partial override applies the defined keys; changing `labels` between `undefined` and real values updates the rendered text
- **Contract status:** confirmed (decision 2026-11-30: fix it; the same spread pattern in `bds-date-picker` and `bds-text-editor` (ADR 0014) needs its own follow-up decision)
- **Why it matters:** localisation through typed wrappers often produces `undefined` keys
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "labels": `'keeps the default search placeholder when every label is undefined'`, `'keeps the default no-results text when every label is undefined'`, `'keeps the default result count words when every label is undefined'`, `'keeps the default heading while searching when every label is undefined'`, `'keeps the default spinner label when every label is undefined'`, `'keeps the default load error and retry texts when every label is undefined'`, `'lets an empty string override the default search placeholder'`, `'lets an empty string override the default no-results text'`, `'applies the labels that are defined and keeps the defaults for the undefined ones'`, `'shows the new texts when labels change from undefined values to real values'`, `'returns to the default texts when labels change from real values to undefined values'`; `bds-emoji-picker.data.spec.ts::'shows the default no-results text when the label is undefined'`

### FM-EP-22 | The tab stop survives a re-render of the same grid

- **ID:** FM-EP-22
- **Category:** race-timing
- **Risk:** after a prop change (`labels`) while focus rests on another cell, the only tab stop would move back to the first cell while DOM focus stays put; leaving and re-entering the grid would land on the first cell
- **Input that reveals it:** focus a later cell, then set `labels`; a category switch; a query; removing and re-adding the picker
- **Observed current behavior:** `syncGridNavigation` attaches the controller only when the grid element or the list of its buttons differs from the last attached one (`attachedGrid`, `attachedButtons`); no grid, or a disconnect, detaches and clears both, so a reconnect attaches again (before T28 the controller was attached on every render and re-initialised roving tabindex)
- **Recommended contract:** a re-render that leaves the grid and its buttons unchanged keeps the tab stop and does not attach again; a new grid (category switch, query that replaces the emoji, a query cleared after no results) gets exactly one tab stop on its first emoji and working arrows; removing the grid or the picker detaches; re-adding the picker attaches again
- **Contract status:** confirmed (decision 2026-11-30: keep the stop across re-renders but re-initialise when the grid or its buttons change)
- **Why it matters:** keyboard position loss on any prop change
- **Covered by:** `bds-emoji-picker.keyboard.spec.ts` describe block "tab stop across re-renders": `'keeps the tab stop on the focused emoji when labels change'`, `'keeps the tab stop on the focused emoji when labels change more than once'`, `'keeps navigating from the focused emoji after labels change'`, `'does not attach the controller again when labels change and the grid is unchanged'`, `'attaches the controller to the new grid when the category changes'`, `'gives the new grid one tab stop on its first emoji after a category change from a later emoji'`, `'gives the grid one tab stop on its first emoji when returning to a category'`, `'gives the grid one tab stop and working arrows after a query replaces the emoji'`, `'gives the grid one tab stop and working arrows after a query swaps the emoji for as many others'`, `'attaches the controller again when a query replaces the emoji of the same grid'`; describe block "controller lifecycle": `'detaches the controller when a query leaves no emoji to navigate'`, `'navigates the new grid after a query with no results is cleared'`, `'attaches the controller again when the picker is removed and added back'`

### FM-EP-23 | Host-level listeners still see the search field's focus and blur

- **ID:** FM-EP-23
- **Category:** component-contract-bypass
- **Risk:** a listener on the `bds-emoji-picker` element itself receives `bdsFocus` and `bdsBlur` from the inner field
- **Input that reveals it:** a listener on the picker element
- **Observed current behavior:** `@Listen` handlers sit on the host, so `stopPropagation` blocks only ancestors (plan T6 observation)
- **Recommended contract:** ancestors of the picker are shielded from the search field's focus and blur; a listener on the picker element itself still sees them, and that is accepted
- **Contract status:** confirmed (accepted contract, decision 2026-11-30, no code change; only the ancestor shielding is tested)
- **Why it matters:** only matters to code listening on the picker element directly
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "event boundary" (ancestor shielding)

### FM-EP-24 | The no-results text shows when no category remains

- **ID:** FM-EP-24
- **Category:** null-empty
- **Risk:** an empty dataset, or every emoji hidden by FM-EP-01 or the flag removal (FM-EP-04), would render a blank box with no tabs, no search and no message
- **Input that reveals it:** the loader resolving `[]`; `filterSupportedEmoji` returning `[]`; flags unsupported with a dataset that holds only flags
- **Observed current behavior:** once ready with no category, `renderBody` shows `<p class="bds-emoji-picker__empty">` with `labels.noResults`; no tab group, no search bar, no heading, no grid and no keyboard attachment; the empty state has no live region and no status role (observed, accepted for now); loading and error states still take precedence
- **Recommended contract:** show the no-results text (default, overridden through `labels`, and reactive to a `labels` or `locale` change) instead of a blank box
- **Contract status:** confirmed (decision 2026-11-30: show `noResults`; announcing it to assistive technology is not part of the contract yet)
- **Why it matters:** an invisible failure for the user; FM-EP-19 covers that it never throws
- **Covered by:** `bds-emoji-picker.data.spec.ts` describe block "empty picker": `'shows only the no-results text when the dataset has no categories'`, `'renders the empty message without a live region or status role'`, `'renders no grid and attaches no keyboard navigation when no category remains'`, `'shows the no-results text from labels'`, `'shows the default no-results text when the label is undefined'`, `'updates the no-results text when labels change'`, `'shows the no-results text when the support filter hides every emoji'`, `'shows the no-results text when flags are unsupported and the dataset has only flags'`, `'shows the categories when flags are supported and the dataset has only flags'`, `'replaces the empty message with the categories when a locale change loads emoji'`, `'replaces the categories with the empty message when a locale change loads none'`, `'shows the loading spinner rather than the empty message while the data loads'`, `'shows the load error rather than the empty message when loading fails'`

### FM-EP-25 | Numeric detection thresholds are implementation constants

- **ID:** FM-EP-25
- **Category:** boundary
- **Risk:** the colour spread (32), alpha floor (128), flag width tolerance (0.5) and width ratio edge (1.5, upper side) have no stated contract
- **Input that reveals it:** values on either side of each constant
- **Observed current behavior:** the constants in `emojiSupport.ts` and `flagSupport.ts`
- **Recommended contract:** the thresholds are tuning constants and are deliberately not pinned; only clear-cut inputs (grey, blank, mostly transparent, much wider) are tested
- **Contract status:** confirmed (accepted contract, decision 2026-11-30, no code change)
- **Why it matters:** tests pinned to constants would fail on any tuning
- **Covered by:** `bds-emoji-picker.support.spec.ts` (clear-cut inputs only; see FM-EP-01, FM-EP-03 and FM-EP-04)

### FM-EP-26 | A query made only of combining marks, and a `bdsInput` without a value

- **ID:** FM-EP-26
- **Category:** null-empty
- **Risk:** `searchEmoji(groups, '́')` returns `null` (treated as no query) because the normalised text is empty; a `bdsInput` whose `detail` lacks `value` makes the handler throw (observed: `TypeError`)
- **Input that reveals it:** a lone combining mark; `new CustomEvent('bdsInput', { detail: {} })`
- **Observed current behavior:** as described; the event only comes from the picker's own search bar
- **Recommended contract:** a query made only of combining marks returns no results (there is nothing to search for), and the picker's own search bar always supplies a value in `bdsInput`, so no guard is added
- **Contract status:** confirmed (accepted contract, decision 2026-11-30, no code change)
- **Why it matters:** low; internal event, rare input
- **Covered by:** `bds-emoji-picker.search.spec.ts` (search normalisation); the missing-`value` input is intentionally not tested

### FM-EP-20 | Escape is swallowed by the search bar

- **ID:** FM-EP-20
- **Category:** component-contract-bypass
- **Risk:** the editor's Emoji popover does not close on Escape while the search field is focused
- **Input that reveals it:** Escape pressed in the picker's search field inside a `bds-popover`
- **Observed current behavior:** before the search bar change, `bds-search-bar` called `stopPropagation` and `preventDefault` on Escape even with nothing to clear (plan T6 observation). Now the search bar consumes Escape only when it clears a query, closes an open minimized bar or closes its own suggestions popover (`bds-search-bar` FM-43 and FM-44); in the picker's `mode="search"` bar an Escape from the empty field reaches the enclosing popover.
- **Recommended contract:** resolved by the search bar change: Escape in the search field with an empty query bubbles to an ancestor of the picker and is not default-prevented; with text typed, the first Escape clears the query and is consumed, and the second Escape bubbles. Escape on a grid emoji button bubbles as before.
- **Contract status:** confirmed
- **Why it matters:** unblocks the editor's close-on-Esc acceptance criterion (T9).
- **Covered by:** `bds-emoji-picker.keyboard.spec.ts::Escape key propagation › lets Escape pressed in an empty search field reach an ancestor of the picker`; `… › does not cancel Escape pressed in an empty search field`; `… › clears the typed query with the first Escape and keeps that key press inside the picker`; `… › lets the second Escape reach an ancestor once the first one cleared the query`; `… › lets Escape pressed on an emoji of the grid reach an ancestor of the picker`

### FM-EP-27 | The tab stop follows focus from any source: click, programmatic focus or keyboard

- **ID:** FM-EP-27
- **Category:** race-timing
- **Risk:** the roving tab stop moved only through keyboard navigation, so after a mouse click or a programmatic `focus()` on a cell the single `tabindex="0"` stayed on the previously keyboard-focused cell; Tab out and Shift+Tab back landed on the old cell instead of the one the user was on.
- **Input that reveals it:** a `focusin` event on an emoji button that is not the current stop (click or `.focus()` in a browser, a dispatched `FocusEvent('focusin', { bubbles: true })` in the specs); then a `focusin` on another button, on the table, on a row, on the live region and on the search field.
- **Observed current behavior:** `handleGridFocusIn` (`bds-emoji-picker.tsx:108-114`), bound with `onFocusin` on the grid `<table>` (`:276`), returns unless the target is a `BUTTON` inside a table; otherwise it sets `tabindex="0"` on that button and `-1` on every other button of that table. It writes attributes only and never calls `focus()`. Keyboard navigation still sets the stop itself, so the focus event that follows a key press lands on the same cell. A new grid (category change, query) is rebuilt with the stop on its first cell, as in FM-EP-22.
- **Recommended contract:** after any focus on an emoji button the grid has exactly one `tabindex="0"`, on that button, every other emoji has `-1`, and no focus call is made; a `focusin` whose target is not a button changes nothing; a labels change keeps the stop on the focused cell; a category change or a query starts the new grid with one stop on its first cell; each key of the grid navigation ends with exactly one stop equal to the focused button.
- **Contract status:** confirmed
- **Why it matters:** the grid is one Tab stop; Tab-out and Shift+Tab-back must return to where the user was, whatever moved focus there.
- **Covered by:** `bds-emoji-picker.keyboard.spec.ts` describe block "tab stop that follows focus": `'moves the only tab stop to an emoji that receives focus'`, `'demotes the previous tab stop when an emoji receives focus'`, `'moves the tab stop again when another emoji receives focus'`, `'moves the tab stop away from the emoji reached with the keyboard when another one is focused'`, `'keeps the single tab stop when the focused emoji receives focus again'`, `'does not move focus itself when it moves the tab stop'`, `'keeps navigating from the emoji that received focus'`, `'keeps the tab stop on the emoji that received focus when labels change'`, `'gives a new grid one tab stop on its first emoji after a category change'`, `'gives the results one tab stop on the first emoji after a query'`, `'moves the tab stop within the search results once one of their emoji receives focus'`, `'ends with the focused emoji as the only tab stop after …'` (ArrowRight, ArrowLeft, ArrowDown, ArrowUp, Home, End, Ctrl+End, Ctrl+Home), `'keeps the only tab stop on the emoji that receives the focus event after a key press'`, `'changes nothing when the grid itself receives focus'`, `'… a row of the grid …'`, `'… the live region …'`, `'… the search field …'`. Limits: mock-doc's native `focus()` dispatches only `focus`, never `focusin`, and the spec's focus tracker only records calls, so a real `.focus()` cannot drive the handler; the specs dispatch `focusin` directly. The `target === null` and `closest('table') === null` guards of the handler are unreachable from a listener bound on the table, so they have no test.

### FM-EP-28 | Focus after a successful Retry

- **ID:** FM-EP-28
- **Category:** focus-management
- **Risk:** focus falls to `body` after Retry, so Escape in an enclosing popover restores focus to the wrong element
- **Input that reveals it:** fail the data load, press Retry, let it succeed
- **Observed current behavior:** `handleRetry` calls `setFocus()`, which focuses the search field on success and the Retry button when the load fails again
- **Recommended contract:** as observed
- **Contract status:** confirmed
- **Covered by:** `bds-emoji-picker.basics.spec.ts` describe block "setFocus": `'focuses the search input after a retry succeeds'`, `'focuses the retry button again when the retry fails too'`
- **Why it matters:** keyboard users; found by browser QA in Chromium. In WebKit the retry itself did not recover (the browser keeps a failed dynamic import), tracked for T16

### FM-EP-29 | `setFocus()` in a build without `componentOnReady`

- **ID:** FM-EP-29
- **Category:** component-contract-bypass
- **Risk:** in the custom-elements build the React and Vue wrappers use, host elements have no `componentOnReady`, so `setFocus()` threw `componentOnReady is not a function`; the editor's Emoji popover then opened without focus moving into the picker, and the rejection was unhandled
- **Input that reveals it:** `setFocus()` on a picker whose host, `bds-tab-content`, `bds-search-bar`, `bds-text-field` and `bds-button` have no `componentOnReady`; the same with the error state and the Retry button
- **Observed current behavior:** `setFocus` (`bds-emoji-picker.tsx:148-166`) waits through `whenComponentReady` (`helpers/componentReady.ts`) for the host, the Retry button, the search bar's `bds-tab-content`, the search bar and its `bds-text-field`. The helper returns at once for `null` or `undefined`, awaits `componentOnReady` when it is a function, and otherwise polls `requestAnimationFrame` for the `hydrated` class, checking before it waits so a hydrated element costs no frame. The spec environment never adds `hydrated`, so the specs add it by hand.
- **Recommended contract:** `setFocus()` resolves and focuses the search input (or the Retry button in the error state) whether or not `componentOnReady` exists; with `componentOnReady` present it is awaited and no frame is polled; an already hydrated element costs zero frames; a `componentOnReady` that is not a function counts as missing; a rejection from `componentOnReady` propagates to the caller of the helper; repeated calls do not throw.
- **Contract status:** confirmed
- **Why it matters:** keyboard users of the editor's Emoji tool in the React and Vue wrappers; browser QA found it in the custom-elements build.
- **Covered by:** `bds-emoji-picker.component-ready.spec.ts` (all tests: null and undefined resolve at once, `componentOnReady` awaited with the element as receiver, rejection propagates, non-function and undefined `componentOnReady` poll, hydrated element costs zero frames, resolves after N frames, resolves after 59 frames); `bds-emoji-picker.focus.spec.ts` describe blocks "when componentOnReady is available", "when componentOnReady does not exist (custom-elements build)" and "repeated calls": `'focuses the search input after the data has loaded'`, `'resolves instead of throwing'`, `'focuses the retry button when loading failed'`, `'resolves without focusing anything when there is no search field to focus'`, `'does not poll animation frames when every host is already hydrated'`, `'waits until the search bar is hydrated before focusing the input'`, `'does not throw when setFocus is called repeatedly in the custom-elements build'`, `'does not throw when a call overlaps a retry in the error state'`. Limits: the `retry?.` and `input?.` null branches (`bds-emoji-picker.tsx:156`, `:165`) cannot be reached, the error state always renders the button and a ready panel always renders the input.

### FM-EP-30 | The wait for a host to hydrate is bounded

- **ID:** FM-EP-30
- **Category:** race-timing
- **Risk:** an element that never gets the `hydrated` class (a child whose definition is never registered, or a build that does not add the class) would make `setFocus()` wait forever and keep a pending promise per call
- **Input that reveals it:** an element with no `componentOnReady` and no `hydrated` class
- **Observed current behavior:** `whenComponentReady` polls at most `COMPONENT_READY_MAX_FRAMES = 60` frames (`utils/constants.ts`), about one second at 60 Hz, and then resolves without rejecting, so `setFocus()` goes on and focuses whatever exists. The check runs before each wait, so the class appearing on the 59th frame ends the wait after 59 frames, and a class that appears after the 60th is not seen. Frames are not requested after the budget is spent.
- **Recommended contract:** the wait never hangs and never rejects: it ends after exactly 60 frames at most; focus is still attempted afterwards; a throttled background tab (rAF paused) delays the wait but does not break it.
- **Contract status:** confirmed
- **Why it matters:** the editor does not await the picker's `setFocus()`, but a pending promise per open of the popover would leak for the life of the page.
- **Covered by:** `bds-emoji-picker.component-ready.spec.ts`: `'resolves without rejecting after exactly the frame budget when the element never hydrates'`, `'requests no further frame once the budget is spent'`, `'does not resolve before the hydrated class appears'`, `'resolves after 59 frames when the element hydrates on the last polled frame of the budget'`; `bds-emoji-picker.focus.spec.ts::still focuses the search input when a child never hydrates` (the spec stubs a zero-delay frame, so the budget runs out in milliseconds)

### FM-EP-31 | The scroll area is not a Tab stop (Firefox)

- **ID:** FM-EP-31
- **Category:** component-contract-bypass
- **Risk:** Firefox makes an `overflow: auto` container keyboard-focusable, so Tab from the search field landed on `.bds-emoji-picker__scroll`, where arrows, Enter and Space do nothing; the grid could not be reached from the keyboard. Chromium and WebKit are unaffected
- **Input that reveals it:** the category grid, the search-results grid, after switching category, after typing and clearing a query; the loading, error and no-results states
- **Observed current behavior:** `renderGrid` (`bds-emoji-picker.tsx:277`) renders the scroller with `tabindex="-1"`; the loading and error states and the empty search result render no scroller
- **Recommended contract:** the scroller carries `tabindex="-1"` in every grid it renders; outside the search field and the tabs, the only tab stop in the picker is the roving grid cell (one `tabindex="0"` button); the loading, error and empty states have no scroller
- **Contract status:** confirmed (plan T40)
- **Why it matters:** keyboard users of the picker in Firefox. mock-doc has no layout, so the specs model Firefox by treating the scroller as a tab stop unless it opts out with a negative `tabindex`
- **Covered by:** `bds-emoji-picker.a11y.spec.ts` describe "scroll area": `'keeps the category grid scroller out of the tab order'`, `'keeps the search results scroller out of the tab order'`, `'keeps the scroller out of the tab order after switching category'`, `'keeps the scroller out of the tab order after a search that ends with a cleared query'`, `'renders no scroller while the data is loading'`, `'renders no scroller when loading failed'`, `'renders no scroller when a search has no results'`; describe "tab stops": `'leaves the first emoji as the only tab stop outside the search field and the tabs'`, `'keeps the emoji as the only tab stop after switching category'`, `'keeps the emoji as the only tab stop while showing search results'`, `'makes nothing tabbable beyond the search field and the tabs when a search has no results'`, `'detects a scroller that is not excluded from the tab order'`
