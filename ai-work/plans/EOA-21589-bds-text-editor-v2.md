---
ticket: EOA-21589
component: bds-text-editor
status: done
created: 2026-11-13
---

# bds-text-editor v2 (emoji, Short URL, hardening) Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use executing-plans to implement this plan task-by-task.

**Goal:** Complete `bds-text-editor` with a reusable `bds-emoji-picker` and the Emoji tool, Short URL support and the remaining accessibility work. Then verify it across browsers, wrappers, assistive technology and all four themes (by hand). The Chromatic check (T18) was dropped, and the mutation-testing gate (T19) is deferred to v3.

**Ticket brief:** [`ai-work/tickets/EOA-21589-bds-text-editor-v2.md`](../tickets/EOA-21589-bds-text-editor-v2.md) · Previous version: [`EOA-18739-bds-text-editor-v1.md`](./EOA-18739-bds-text-editor-v1.md)

**Design:** [`ai-work/sessions/2026-11-13-bds-text-editor-design.md`](../sessions/2026-11-13-bds-text-editor-design.md) · Research: [`ai-work/research/2026-11-13-bds-text-editor-engine-spike.md`](../research/2026-11-13-bds-text-editor-engine-spike.md)

**Decisions:** ADR 0020 (engine), 0021 (value contract and field tokens), 0022 (counting and limits), 0023 (toolbar extension model), 0014 (localizable copy) — `ai-docs/decisions/`. All Proposed until review.

**Architecture:**
- **Picker.** `bds-emoji-picker` is a panel-only Molecule composed of `bds-search-bar`, `bds-tab-group` and `role="grid"` cells driven by `KeyboardController`. It lazy-loads a trimmed dataset generated from `emojibase-data`.
- **Editor additions.** The editor gains an Emoji tool (`bds-popover` + picker), `linkTransform`, and the remaining accessibility features on top of the v1 core.

**Tech Stack:** As v1, plus `emojibase-data` ^18.0.0 (dev only, used by the generator; re-verify the version).

**Branch:** `feat/EOA-21589-bds-text-editor-v2`, created from `release/current` (v1 is merged; tip `2eeb04c7`). **Target branch: `develop`** (DevOps decision of 2026-11-25: every new PR targets `develop`; `release/current` is retired; `CONTRIBUTING.md` still names it until the EOA-18870 cutover). Checked 2026-12-03: `develop` is `release/current` plus 3 commits (EOA-18870 format baseline, EOA-18735 `bds-voice-player`, EOA-21591 textarea); the branch merges into `develop` with no conflicts (`git merge-tree`), and the diff is the same against both (38 commits, 75 files). Bitbucket pull request 227 targets `develop`.

**Working rules:** as the v1 plan (`fnm use`, Context7 or the official ProseMirror reference, no inline comments, tokens only, `index.html` never committed, no ticket IDs in tests, no version labels in consumer text, commits only after confirmation, no `Co-Authored-By`).

**Localizable copy (ADR 0014):**
- The picker has more than one string, so it exposes one `labels?: EmojiPickerLabels` object with `DEFAULT_EMOJI_PICKER_LABELS`, not flat props.
- Every new editor string is added as a key of the existing `TextEditorLabels`, never as a literal.
- **ADR 0025 (accepted 2026-11-24)** sets the shape for strings with numbers or plurals: a `Singular`/`Plural` key pair inside `labels`, rendered as `${n} ${word}`, and `{name}` placeholders for embedded values. This unblocks T11.

**JSDoc gate:** every task that declares a `@Prop`, `@Event` or `@Method` keeps JSDoc to 1–2 consumer-facing sentences, per `ai-docs/guidelines/jsdoc-template.md`.

**Wrapper parity:** the editor already ships from v1, so tasks that add editor behaviour (T9 to T11) re-check React and Vue in their own manual test. T16 is the full matrix.

---

## Files to create / modify

Paths are relative to `packages/boreal-web-components/` unless they start with `apps/`.

| File | Notes |
| --- | --- |
| `package.json`, root `pnpm-lock.yaml` | Modify — `emojibase-data` dev dependency (T2) |
| `src/components/forms/bds-text-editor/bds-emoji-picker/helpers/emojiManifest.ts` | New — generator, following `bds-flag/helpers/flagsManifest.ts` (T3) |
| `src/components/forms/bds-text-editor/bds-emoji-picker/generated/emoji-en.json`, `emoji-es.json` | New — generated, committed (T3) |
| `testing.config.ts` | Modify — exclude the generator and `generated/` from coverage (T3) |
| `src/components/forms/bds-text-editor/bds-emoji-picker/types/*` | New — T4 |
| `src/components/forms/bds-text-editor/bds-emoji-picker/utils/constants.ts` | New — `DEFAULT_EMOJI_PICKER_LABELS` (T4) |
| `src/components/forms/bds-text-editor/bds-text-editor/utils/constants.ts` | Modify — new `DEFAULT_TEXT_EDITOR_LABELS` keys (T9 to T11) |
| `ai-docs/decisions/0025-localizable-strings-with-numbers-and-plurals.md` | New — accepted 2026-11-24 |
| `src/components/forms/bds-text-editor/bds-text-editor.scss` | Modify — T20 to T22 |
| `src/components/forms/bds-text-editor/bds-emoji-picker/helpers/emojiData.ts`, `emojiSearch.ts`, `flagSupport.ts` | New — T5 |
| `src/components/forms/bds-text-editor/bds-emoji-picker/bds-emoji-picker.tsx`, `.scss` | New — T4 to T7 |
| `src/components/forms/bds-text-editor/bds-emoji-picker/__test__/*.spec.ts` | New — T8 |
| `src/components/forms/bds-text-editor/bds-text-editor.tsx`, `types/*`, `helpers/plugins/limit.ts`, `bds-text-editor.scss` | Modify — T9 to T12 |
| `src/components/forms/bds-text-editor/bds-text-editor/__test__/*.spec.ts` | Modify — T13 |
| `apps/boreal-docs/src/stories/forms/bds-emoji-picker/*`, `forms/bds-text-editor/*` | New and modify — T15 |

---

## Progress

| Task | Status |
| --- | --- |
| T1 Design inputs: picker sign-off values and four-theme check of the editor | done |
| T2 Add `emojibase-data` | done |
| T3 Emoji data generator and datasets | done |
| T4 Picker types and scaffold | done |
| T5 Picker logic: loading, search, flag detection, selection | done |
| T6 Picker render | done |
| T7 Picker SCSS | done |
| T8 Picker unit tests | done |
| T9 Editor Emoji tool | done, committed (520b14c4, 5d2f2ca1); parity and recheck in T16 |
| T10 Editor Short URL (`linkTransform`) | done, committed (4ee4380a, 05e30ffe); parity in T16; consumer docs in T15 |
| T11 Editor accessibility extras (unblocked: ADR 0025 accepted) | done (commit 10d2cc7f); Safari.app and React/Vue parity in T16 |
| T12 IME composition at the limit | re-scoped into T16 (decision 2026-12-02, verify only) |
| T13 Editor unit tests for v2 additions | done (commit 4a5adc74); composition specs depend on T16 |
| T14 JSDoc audit (both components) | done (commit 21efe5e9) |
| T15 Complete stories and MDX (both components) | done (commits aaac50e9, f3244b6a) |
| T16 Full QA: browsers, React/Vue parity, screen readers | done (2026-12-03); defects fixed as T35, T39, T40 or logged (T36, T41, T42 closed; follow-up draft); manual checklist done by the user |
| T39 Firefox: keyboard Enter on a Fields menu item inserts the field twice | done (commits 23ab3429, dc5c86ce) |
| T40 Firefox: the picker's scroll area is a Tab stop; the grid keyboard path fails | done (commits b66f91c2, 8cd916c3) |
| T41 Caret after `Esc` from the picker (Chromium offset 0, WebKit and Firefox at the end) and the missing space between two inserted links | closed, no defect (2026-12-03) |
| T42 The first mouse open of the picker after page load often leaves focus on the Emoji button | closed 2026-12-03, no change (decision: do nothing); focus moves late, not lost |
| T17 Bundle verification | done (2026-12-02) |
| T18 Chromatic in all four brand themes | dropped (decision 2026-12-02: cannot run locally); not carried forward (decision 2026-12-04: snapshots need the CI/CD pipeline) |
| T19 Consolidated mutation testing (v1 and v2 units) | deferred to v3 (decision 2026-12-02: resource-heavy, unit coverage already high); in the scope of `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md` (2026-12-04) |
| T20 Editor `--bds-text-editor-max-height` custom property | done (commit ec1b6490) |
| T21 Editor typed-text colour aligned with `bds-text-field` | done (commit 3735b26f; decision 2026-12-02: keep) |
| T22 Editor text-only Fields button look | done, no change needed |
| T23 Relocate the editor and picker into one `bds-text-editor` family folder | done |
| T24 `bds-tab-content` initial active state from the tab's properties | done |
| T25 `bds-search-bar` consumes Escape only when it has something to do (before T9) | done (commits cdc704f5, 4b4401ac, 8d047151, ca645d18) |
| T26 Picker hides emoji the device cannot render | done |
| T27 Forced-colours focus and hover indicators (library-wide) | moved to follow-up draft §8 (decision 2026-12-03) |
| T28 Picker fixes from the unit-test audit (blank labels, tab stop reset, empty picker) | done (2026-12-02) |
| T29 `bds-search-bar` first Escape swallowed after the text is deleted by hand | moved to follow-up draft §9 |
| T30 `bds-search-bar` inner popover events bubble out; Escape `defaultPrevented` in items mode | moved to follow-up draft §9 |
| T31 Link popover stays open when the editor is disabled or read-only | done (commit 5e75f1e0) |
| T34 `bds-text-field` input has no `color` rule and renders black (T21 finding) | moved to follow-up draft §11 |
| T35 `componentOnReady` missing in the wrapper (custom-elements) build breaks `bds-emoji-picker.setFocus()` | done (commits 0bcc5779, 31e5f836) |
| T36 Retry does not recover from a failed emoji data import (all browsers, React and Vue apps) | closed 2026-12-03 (decision: keep Retry and document it): Retry never recovers in the same page, a reload does; docs wording in the polish; a fetch-based loader is follow-up draft §17 |
| T37 Vue refs do not expose Stencil methods (`ref.value.$el` needed); document it | done (commit f3244b6a, the "Call methods from a ref" section) |
| T38 Focus falls to `body` when `disabled` or a `toolbar` change closes the open link popover | done (commits ff1fa16a, e14b2821); decided 2026-12-03: refocus on tool removal only |
| T33 `bds-button-group` keyboard selector treats a disabled button as enabled (FM-TE-60) | moved to follow-up draft §10 |
| T32 `bds-toolbar` roving tabindex missing inside Stencil hosts (editor, card, collapse, dialog) | done (commit 2cf1506d) |

---

### Task 1: Design inputs

**Status:** done

**Recorded decisions (2026-11-24, confirmed by the user):**

- **Picker sign-off:** none exists. The only reference is a screenshot from an existing product (no Figma node), described in Part 7 of the design artifact. T7 proceeds on tokens only, with 6 columns from the screenshot. Panel width and cell size come from tokens and the production picker.
- **Picker structure from the screenshot:** icon tabs first, search below, section heading, grid, vertical scroll. Nine tabs (the dataset groups, minus Component), with Smileys and People kept separate. The empty strip under the grid is padding only.
- **Tab icons:** the library has no matching icons for most categories, so all nine tabs use the category's emoji glyph, for consistency. Smileys 🙂, People 🧑, Animals & nature 🐻, Food & drink 🍔, Travel & places ✈️, Activities ⚽, Objects 💡, Symbols 🔣, Flags 🏁 (a chequered flag, not a regional flag, so it renders on Windows).
- **Plain variant:** the same as Outline except that the border is absent. Hover, Focus, Active and Error follow Outline. Error keeps the danger border in Plain, as the code does today.
- **Counter colour:** danger-coloured when in error, as `bds-text-field`. The Figma grey is dropped. No change needed.
- **`max-height` of the editable:** keep 10 lines as the default and expose it through a custom property with the current value as the fallback. New task T20.
- **Typed-text colour (`--boreal-text-default-darker`):** the editor uses `--boreal-text-default-darker` (Engage `#595d64`), while `bds-text-field` inherits `--boreal-text-default` (Engage `#272a2f`) from the shared field shell. Figma's `#131316` is Engage `ink-90`, which maps to `--boreal-neutral-contrast`, not to a text token. The editor aligns with `bds-text-field`. New task T21.
- **Text-only Fields button:** `"text"` is the Fields button without the icon (text and chevron). `"icon-text"` is icon, text, then chevron, with the standard gap, all from existing `bds-button` tokens. New task T22 verifies the existing implementation against this.
- **Brand themes:** the editor uses tokens only, so no separate Figma pull is needed. T18 (Chromatic) was dropped on 2026-12-02, so the three other themes are only checked by hand in T16.
**Executor:** main thread (no executor)
**Files:** this plan (values recorded under T7)

**Acceptance criteria:**

- Record the signed-off picker design: panel size, cell size, column count, tab icons, heading style, empty and error states. If the sign-off is still missing, the user decides whether T7 proceeds on tokens with the production picker as the reference.
- Pull the editor variants for the three brand themes v1 did not verify. Record any token differences for T16 (T18 was dropped).
- Carried over from v1 (T7 research results): get design answers on these open points and record each one with its source node.
  - Plain frames that are Outline copies: only Default empty, Default populated and Disabled populated are specified for Plain. Confirm the intended Hover, Focus, Active and Error looks.
  - Counter colour: Figma shows it grey when the editor is populated with an error; the component shows it danger-coloured, like `bds-text-field`.
  - `max-height` of the editable: v1 uses 10 lines (about 212px), unapproved.
  - `--boreal-text-default-darker`: `#595d64` in the repo against `#131316` in Figma.
  - Text-only Fields button (`fieldsButton="text"` and `"icon-text"`): no Figma design exists; confirm the look or supply one.
- If any answer changes the component, log it as a new task in this plan.

**Manual test _(required — not waveable)_:** Non-visual task. Pass: values recorded with their sources.

**Commit:** none.

### Task 2: Add `emojibase-data`

**Status:** done (commit 36840c61)
**Executor:** main thread (no executor)
**Files:** `package.json`, `pnpm-lock.yaml`

**Acceptance criteria:**

- Re-fetch the latest version and respect `minimumReleaseAge`.
- Add it as a **dev** dependency. It is never imported at runtime.
- Frozen install, `pnpm peers check`, lockfile in the commit, and `pnpm validate:all` all pass.

**Manual test _(required — not waveable)_:** Pass: build and tests unchanged.

**Commit:** `build(deps): EOA-21589 add emojibase-data for the emoji dataset generator`

### Task 3: Emoji data generator and datasets

**Status:** done (commit 352c13ce; the pre-commit `prettier --write` had reformatted the generated JSON, so `generated/` was added to the package `.prettierignore` and the commit amended). Gzipped: `emoji-en.json` 45,305 B, `emoji-es.json` 38,783 B (over the 20–35 kB estimate; T17 decides whether to trim tags). Input is `data.json`, not `compact.json`, because only `data.json` has `version`. Group names are capitalised by the generator. Run: `pnpm exec tsx src/components/forms/bds-text-editor/bds-emoji-picker/helpers/emojiManifest.ts` from `packages/boreal-web-components`.
**Executor:** @frontend-subagent
**Files:** `helpers/emojiManifest.ts`, `generated/emoji-en.json`, `generated/emoji-es.json` (create); `testing.config.ts` (modify)

**Acceptance criteria:**

- Follow the `flagsManifest.ts` precedent: a Node script run by hand that writes committed output, with the same `eslint-disable stencil/ban-side-effects` header.
- **Input:** `emojibase-data/<locale>/compact.json` and `messages.json` for `en` and `es`.
- **Output:** groups in emojibase order, without "Component" (nine groups: Smileys and People stay separate). Each group has a localised name and its emoji; each emoji has `unicode`, `label`, `tags` and `version`. No skin variants.
- The output is deterministic (byte-identical on a re-run). Record the gzipped size per file (estimate 20–35 kB).
- Exclude the generator and `generated/` from coverage, as for `generatedFlags.ts`.

**Manual test _(required — not waveable)_:** Pass: two runs produce identical files, and both parse with the expected group count.

**Commit:** `feat(web-components): EOA-21589 generate trimmed emoji datasets`

### Task 4: Picker types and scaffold

**Status:** done (commit 5df32856). `TextEditorLocale` does not exist yet; T9 adds the editor's `emojiLocale` prop and reuses `EmojiPickerLocale` from `bds-emoji-picker/types`.
**Executor:** @frontend-subagent
**Files:** `types/IEmojiPicker.ts`, `types.ts`, `index.ts`, `utils/constants.ts`, `bds-emoji-picker.tsx` (create)

**Acceptance criteria:**

- Tag `bds-emoji-picker`, light DOM.
- Props: `locale: 'en' | 'es' = 'en'`, `labels?: EmojiPickerLabels` (JS property, reactive).
- `EmojiPickerLabels` keys: `searchPlaceholder` ("Search emoji"), `noResults` ("No emoji found"), `loadError` ("Emoji couldn't load"), `retry` ("Retry"). The defaults live in `DEFAULT_EMOJI_PICKER_LABELS: Required<EmojiPickerLabels>`, merged as in `bds-date-picker` (ADR 0014).
- Category names come from the dataset's `locale`, not from `labels`.
- Event: `bdsEmojiSelect` → `{ emoji, label }`. Method: `setFocus()`.
- Stub `<Host />`. JSDoc gate applies.
- `TextEditorLocale` in the editor's types reuses this locale type; it is not duplicated.

**Manual test _(required — not waveable)_:** Pass: the build registers the tag, and `components.d.ts` lists the API.

**Commit:** `feat(web-components): EOA-21589 scaffold bds-emoji-picker`

### Task 5: Picker logic

**Status:** done (commit 71321ff6). Not verified: Home/End/Ctrl+Home/End caret movement inside the search input (Playwright key mapping on macOS is unreliable), and a real platform without flag glyphs (the unsupported path was forced with stubs and hid the Flags group from search). Decision (user, 2026-11-24): T5 ships a minimal throwaway render (search bar plus a flat, unstyled grid of emoji buttons driven by the real state) so its manual test can run; T6 replaces it with the final tabs and grid structure.
**Executor:** @frontend-subagent
**Files:** `helpers/emojiData.ts`, `helpers/emojiSearch.ts`, `helpers/flagSupport.ts` (create); `bds-emoji-picker.tsx` (modify)

**Utility discovery:** use `KeyboardController.setGridNavigation` and `rovingTabindex` (`src/utils/a11y/keyboard`), following `bds-calendar-grid`'s grid semantics. Use `createId`. No local arrow-key handling.

**Acceptance criteria:**

- **Loading:**
  - Dynamic `import()` of `generated/emoji-<locale>.json`, cached per locale.
  - States `loading`, `ready` and `error`, with a retry.
  - A `locale` change reloads.
- **Search:**
  - `searchEmoji(groups, query)` matches `label` and `tags`, ignoring case and diacritics (`NFD`).
  - An empty query returns `null`, meaning "show the tabs".
  - Results keep dataset order.
- **Flags:**
  - `supportsFlagEmoji()` compares a canvas drawing of 🇨🇴 with the separate regional letters.
  - Cached; no user-agent sniffing.
  - When unsupported, Flags is removed from the tabs and from results.
- **Selection and focus:** a click, `Enter` or `Space` emits `bdsEmojiSelect`. `setFocus()` focuses the search.

**Manual test _(required — not waveable)_:**

Playground: an en picker and an es picker, each logging `bdsEmojiSelect`.

- [x] Given "heart" (en) and "corazon" or "corazón" (es), then heart emoji are listed. Pass: both locales, with and without accents. Run in Chromium and Playwright WebKit: en 46 results, es 34 for both spellings.
- [x] Given a click on an emoji, then the log shows `{ emoji, label }`. Pass: correct. Also checked Enter and Space with real key presses: exactly one event each.
- [x] Given the network tab, then the JSON is requested only when the picker mounts. Pass: lazy. Verified with pickers created dynamically: no data request at load, one request per locale on mount, none on switching back.

**Commit:** `feat(web-components): EOA-21589 add emoji picker data, search and flag detection`

### Task 6: Picker render

**Status:** done (commit 141dedfa). Added `loading`, `searchResults`, `resultsSingular` and `resultsPlural` to `EmojiPickerLabels`, and a minimal `bds-emoji-picker.scss` (live-region rule only), so T7 modifies that file instead of creating it. Observations for later: the tablist has no accessible name, the heading is an h2, the search bar's Clear button is a tab stop (accepted), and listeners on the picker element itself still see the search field's focus and blur events (they never reach ancestors).

**Decided (user, 2026-11-24):**

- **Grid markup:** the table structure of `bds-calendar-grid`: `<table role="grid">` > `<tbody>` > `<tr role="row">` > `<td role="gridcell">` > native `<button>` (glyph in an `aria-hidden` span). The accessible name is an `aria-label` on the table.
- **Layout (option A):** `bds-tab-group` on top (nine `bds-tab`, emoji glyph, `aria-label` on the host). `bds-tab-group` renders its tab bar and panel slot as one block, so the search cannot sit between them outside the group. The active `bds-tab-content` therefore holds the `bds-search-bar`, then the heading, then the grid. While a query is active the tab bar stays visible and the panel shows the search results under the heading from `labels.searchResults`. Picking a tab clears the query and shows that category. Only the active panel has content, so only one category is rendered at a time.
- **Result announcement:** a visually hidden `aria-live="polite"` region inside the picker says the result count or `noResults`. This replaces "announced through the search bar's status region", which `bds-search-bar` does not render in `mode="search"`.
- **Two new label keys** in `EmojiPickerLabels` and `DEFAULT_EMOJI_PICKER_LABELS`: `loading` ("Loading emoji", used as the spinner label) and `searchResults` ("Search results", the results heading and the results grid name).
- **Clear button:** the search bar's Clear button stays a tab stop before the grid. Accepted as is.
- **Ids:** `createId` for the tab and panel wiring, so several pickers on one page do not share ids.
- **`setFocus()`:** waits for the data to load, then focuses the search field. If loading failed, it focuses the Retry button.

**Acceptance criteria:**

- **Structure:** see the decisions above. A `bds-tab-group` on top; each `bds-tab` has an `aria-label` on its host and the category's emoji glyph as its content, `aria-hidden` (glyphs listed in T1). The active `bds-tab-content` holds the `bds-search-bar` (`mode="search"`, `clearable`), a `bds-typography` heading and the `role="grid"` table of native `<button>` cells (with `aria-label`; the glyph is `aria-hidden`).
- **Search:** an active query replaces the category grid with one results grid (heading from `labels.searchResults`), or the `noResults` label. The result count is announced through the picker's own visually hidden live region.
- **States:** loading shows a `bds-spinner` labelled with `labels.loading`; error shows the `loadError` label and a `bds-button` with the `retry` label. Every string comes from the merged labels.
- **Grid:** 8 columns (changed from 6 on 2026-11-30, see T7), one tab stop per grid. Only one category is rendered at a time, so there is no virtualisation.
- **Layout:** no footer or preview area under the grid; the space in the reference screenshot is padding only.

**Manual test _(required — not waveable)_:**

Playground: T5's scenarios plus a picker inside a `bds-popover`.

- [x] Given arrow keys, `Home` and `End` in the grid, then focus moves cell by cell with one tab stop. Pass: visible focus. Chromium and WebKit; the focus ring is the browser default until T7.
- [x] Given Chrome on Windows (or forced unsupported), then there is no Flags tab. On macOS, Flags shows. Pass: both. Flags present on macOS; forced unsupported with a canvas stub hides the tab. A real Windows device is still unverified (T16).
- [x] Given the JSON request blocked in DevTools, then the error and Retry show, and Retry recovers after unblocking. Pass: recovery. Recovery shows the first panel (after the T24 fix).
- [x] Given the popover scenario, when an emoji is picked, then the host receives `bdsEmojiSelect`. Pass: received. Once per pick; the search field is focused on open.

**Commit:** `feat(web-components): EOA-21589 render bds-emoji-picker`

### Task 7: Picker SCSS

**Status:** done (commit a6d02e54). Values confirmed by the user 2026-11-30 (tokens only; no Figma design). Deviations: a padding and negative-margin recipe on the scroll wrapper so the 3px focus ring is not clipped at the edges (4px padding, `scroll-padding-block` 4px, window still 208px); a wrapper `div` around the spinner; `max-width: 100%` and the primary font on the host. Observations: forced-colours mode removes the focus ring and hover (the `bds-focus-ring` mixin is box-shadow only, library-wide); the grid chains scroll to the page at its end (`overscroll-behavior` not set); tabs are about 24px wide; `scrollbar-gutter: stable` leaves a blank strip on classic-scrollbar platforms. Decision (user, 2026-11-30): the picker has a fixed 304px width (no `max-width: 100%`), so it never squeezes its tabs or cells in a narrow container; consumers use it in a popover with `width="auto"` or a container at least 304px wide. T15 documents the minimum width. The stylesheet follows the `$prefix` convention of `bds-text-editor.scss`.
**Executor:** @frontend-subagent (implementation), @qa-subagent (manual test)
**Files:** `bds-emoji-picker.scss` (modify; created minimally in T6)

**Figma research pass (complete before writing any SCSS):** use T1's recorded values. A row without a recorded value is marked *(pending sign-off)* and uses tokens only.

- [x] Panel — padding, width, scroll-area max height. *(pending sign-off; tokens only)* Revised 2026-11-30 after Safari review (nine 24px tabs were too small): host is `9 × layout-l + 2 × padding-xs` wide (304px: every tab gets a 32px square like the cells), `box-sizing: border-box`, padding `padding-xs`. Only the grid area scrolls: a wrapper with `max-height` of six rows (`6 × layout-l + 5 × gap-3xs` less the end padding, window about 208px), `overflow-y: auto`, `overflow-x: hidden`, `overscroll-behavior: contain`, `scrollbar-gutter: stable`.
- [x] Search row and tab row — spacing only. Tab group fills the host width (`width: 100%`, overriding `max-content`); nine tabs share the row equally (`flex: 1 1 layout-l`, minimum `layout-ml`, no gap, small vertical padding `padding-2xs`); the glyph keeps its natural size and the empty `bds-typography` inside each tab is hidden. Search bar `width: 100%` with `gap-xs` above and below.
- [x] Section heading — default. `bds-typography` as rendered, with `gap-2xs` of space above the grid; no custom colour.
- [x] Grid cell — default, hover, focus-visible, active. Cell is a `layout-l` square button (32px), `radius-xs`, glyph size from the typography tokens, transparent default. Hover: `ui-default-lighter` background. Focus-visible: the Boreal focus ring (`bds-focus-ring`) with `outline: none`; `:focus:not(:focus-visible)` has no ring. Active (pressed): `ui-default-light` background. Native button reset (border, padding, background, font, cursor pointer).
- [x] Cell hover + focus-visible. The focus ring is declared after hover and also applies together with hover, so hover never hides it; the same pair is repeated for each state (modifier rule).
- [x] Empty and error states. No-results text: `text-default-light`, centred, `spacing-xl` of vertical padding. Error: the message in `text-danger-base`, centred, with the Retry button below it at `gap-xs`. Loading: a medium (`md`, 24px) spinner centred with `spacing-xl` of vertical padding.
- [x] Dimensions — cell size and column count; grid width equals search row width. 8 columns of 32px with `gap-3xs` between them (270px, which fits next to a classic scrollbar inside the 288px inner width); the grid, search bar and tab bar all span the host's inner width, and the grid's columns spread to fill it.

**Acceptance criteria:**

- Every row is recorded before the first SCSS line is written.
- Tokens only; no `@use` of the token package.
- Every state has a rule or a "no difference" note.
- Cells reset native button styles. `:focus-visible` shows the Boreal focus ring, and `:focus:not(:focus-visible)` shows no outline.
- The scroll area scrolls vertically only, never horizontally.
- Host styles use the `bds-emoji-picker` element selector.
- Checked against the compiled CSS.

**Manual test _(required — not waveable)_:**
- [x] Given all four themes, then colours come from tokens. Pass: no hard-coded colours. Switched `body[data-theme]` through engage, connect, protect and proximus: hover, pressed, focus ring, no-results and error colours all follow the tokens; the compiled CSS has only `var(--boreal-*)` references.
- [x] Given keyboard navigation, then hover never hides the focus ring. Pass: distinguishable. Chromium and WebKit: with hover and keyboard focus together the ring stays and the grey fill differs from hover alone.

**Commit:** `style(web-components): EOA-21589 style bds-emoji-picker`

### Task 8: Picker unit tests

**Status:** done (commit 40785820). 7 files (6 specs and a shared test-utils), 280 tests, all passing; 100% statements, lines and functions for every picker file, 92% branches overall (unreachable: the `Array.isArray` arm of the JSON module shape under the spec transpile, and optional-chaining guards in `setFocus`); ESLint, Prettier and type-check clean; failure-modes catalog `ai-work/testing/failure-modes/bds-emoji-picker.md` with 26 rows (19 confirmed, 7 pending-decision). Findings logged as T28.
**Executor:** @testing-subagent
**Files:** `bds-emoji-picker/__test__/bds-emoji-picker.basics.spec.ts`, `.search.spec.ts`, `.data.spec.ts`, `.a11y.spec.ts`, `.keyboard.spec.ts` (create)

**Unit tests to cover:**

- **`basics`:** rendering and defaults; `setFocus`; `labels` defaults, partial override and reactive change.
- **`search`:** labels and tags, case and diacritics, `null` for an empty query, order, Flags excluded when unsupported.
- **`data`:** loader states, retry, per-locale cache, locale switch; flag detection with a mocked canvas.
- **`a11y`:** grid, row and cell roles and labels; `aria-hidden` glyphs; tab labels; no-results text.
- **`keyboard`:** grid moves through `KeyboardController`; `Enter` and `Space` select. Also the tab bar: arrow keys switch category (automatic activation) and `Home`/`End` jump to the first and last tab. The picker stops `ArrowLeft`, `ArrowRight`, `Home` and `End` at each panel so they never change the selected tab, while `Escape` and `Tab` still pass through.
- **Failure-modes catalog:** the testing subagent audits the picker's source cold and creates `ai-work/testing/failure-modes/bds-emoji-picker.md` (rows `confirmed` or `pending-decision`; the catalog points at the tests, tests never point at the catalog). `ai-work` is tracked in the private scaffold remote only, so this file is not part of the `origin` commit.
- Assert on rendered DOM. Coverage-phase only (≥ 80%); mutation testing is deferred to v3 (T19).

**Manual test:** N/A. Validated with `pnpm test` and the coverage report.

**Commit:** `test(web-components): EOA-21589 cover bds-emoji-picker`

### Task 9: Editor Emoji tool

**Status:** implemented, specs pass, raw web-component browser QA done on 2026-12-01 (Chromium and WebKit); commits 520b14c4 and 5d2f2ca1. React and Vue parity and a Chromium recheck of the QA fixes move to T16. QA findings fixed: a disabled editor left an empty open popover, focus fell to body after a successful Retry, and the inner popover events reached the editor host. Accepted: Tab out of the picker lands on the editor's Emoji button (Shift+Tab lands in the editor). Open for T16: Retry does not recover in WebKit (failed dynamic import is cached; unconfirmed in Safari.app); the picker has no skin-tone variants, so a real skin-tone pick could not be tested.
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `bds-text-editor.tsx`, `types/ITextEditor.ts` (modify)

**Integration research pass:**
- [ ] `toolbar` parsing from v1 treats `emoji` as valid but renders nothing. It now renders the tool; no default changes (`'emoji,link'`).
- [ ] The shared v1 `insert()` path is reused unchanged.
- [ ] `bds-popover` outside-click with a nested `bds-tab-group` and `bds-search-bar`: confirm that clicks inside the picker do not close the popover.

**Acceptance criteria:**

- New prop `emojiLocale` (the picker's locale type, default `'en'`). JSDoc gate applies.
- New `TextEditorLabels` key `insertEmoji` ("Insert emoji") in `DEFAULT_TEXT_EDITOR_LABELS`.
- A `bds-button` with an icon and `disclosure`, labelled with `insertEmoji`, opens a `bds-popover` with `bds-emoji-picker`, which gets `setFocus()` on open.
- A pick inserts at the preserved cursor through `insert()`, closes the popover and refocuses the editor. `Esc` closes the popover and restores the cursor.
- The button is disabled when no space is left.
- **Keyboard (to decide and verify):**
  - The Emoji button opens with `Enter` or `Space`, and the picker's `setFocus()` runs on open.
  - `Tab` out of the picker: decide whether the popover closes and focus returns to the editor, or focus stays trapped inside until `Esc`. The T6 manual test showed that a plain `Tab` from the grid leaves and closes the popover, so confirm that this is the intended behaviour.
  - After a pick, `Esc` or a close, focus returns to the editor with the caret restored.
  - `Esc` closes the popover from every control in the picker, including the search field (needs T25).

**Manual test _(required — not waveable)_:**
- [x] Given the cursor mid-text, when an emoji is picked, then it is inserted there and focus returns. Pass: caret after the emoji. Verified in Chromium and WebKit on 2026-12-01.
- [x] Given 0 characters left, then the Emoji button is disabled. Pass: disabled. Verified in Chromium and WebKit on 2026-12-01.
- [ ] Given the same scenario through `dev:pack:react` and `dev:pack:vue`, then the behaviour matches. Pass: no divergence. Scheduled in T16 (React and Vue parity), by the user's decision on 2026-12-01; T9 does not close until T16 runs it.

**Commit:** `feat(web-components): EOA-21589 add emoji tool to bds-text-editor`

### Task 10: Editor Short URL (`linkTransform`)

**Status:** implemented; specs pass; lean Chromium browser QA passed on 2026-12-01 (25 of 26 checks; the failing one is pre-existing and logged as T31); commits 4ee4380a and 05e30ffe. React and Vue parity moves to T16 and the consumer docs (how to wire a shortener or backend call) to T15. The failure state was reworked after the first QA: the message stays on one line (the popover grows to fit), "Insert as is" is an inline action in that line, and the default `linkTransformError` text is "Couldn't shorten this link." (user-approved on 2026-12-01). Decisions (user, 2026-12-01): the transformed URL is inserted as plain text without re-sanitising; a padded result is trimmed; overlapping calls are accepted; a submit that meets a non-editable editor closes the popover.
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `bds-text-editor.tsx`, `types/ITextEditor.ts` (modify)

**Integration research pass:**
- [ ] The v1 Link flow (sanitise → too-long check → insert) is extended. The transform runs after sanitising, and the too-long check applies to the transformed URL.
- [ ] Default: without `linkTransform`, the behaviour is exactly as in v1.

**Acceptance criteria:**

- New optional JS property `linkTransform: (url: string) => Promise<string>`. JSDoc gate applies.
- While the transform is pending, the Insert button shows `loading` and further clicks are ignored.
- A rejection shows the `linkTransformError` label ("Couldn't shorten this link. Try again or insert it as is.") and a secondary button with the `insertLinkAsIs` label ("Insert as is") that inserts the sanitised original. Both keys are added to `TextEditorLabels`.
- The too-long error applies to the transformed URL.

**Manual test _(required — not waveable)_:**
- [x] Given a transform resolving to `https://sho.rt/x` after 800 ms, then loading shows and the short URL is inserted. Pass: inserted. Verified in Chromium on 2026-12-01.
- [x] Given a rejecting transform, then the error and "Insert as is" show; "Insert as is" inserts the original. Pass: both. Verified in Chromium on 2026-12-01.
- [ ] Given React and Vue (pack pipelines), then the behaviour matches. Pass: no divergence. Scheduled in T16 (the prop is a function, so React and Vue set it as a property).

**Commit:** `feat(web-components): EOA-21589 add short url support to bds-text-editor`

### Task 11: Editor accessibility extras

**Status:** done (2026-12-01), commit 10d2cc7f. Implemented with `onLimitBlocked` added to `helpers/plugins/limit.ts` and two spec fixtures updated. Manual test passed: Chromium and Playwright WebKit (QA subagent) and VoiceOver (user). Design: one capture-phase `KeyboardController` on the host; `Esc` from a toolbar control returns to the text unless an `[aria-expanded="true"]` element exists in the toolbar. Not covered: a truncated paste does not announce `limitReached`; `insertText` and `insertField` return `false` silently. Not verified: Safari.app, a Spanish singular in WebKit, `bds-modal` as the parent; React and Vue parity moves to T16. Observations: ProseMirror calls `preventDefault` on `Esc` in the text (upstream; the event still bubbles; document in T15); 19 "No accessible name found" warnings from the toolbar's `bds-button` hosts, probably older than T11 (check against the base in T16).
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `bds-text-editor.tsx`, `bds-text-editor.scss` (modify)

**Acceptance criteria:**

- `Alt+F10` from the editable focuses the first enabled toolbar control, through `KeyboardController`.
- **Return path (decided by the user on 2026-12-01, option 3):** both `Esc` and `Alt+F10` return focus from the toolbar to the editable, with the caret restored.
  - `Esc` from any toolbar control returns to the text, except when the control is using Escape itself (an open Fields menu or an open Emoji or Link popover closes first, and focus then goes back to the text through their own close paths). `Alt+F10` again from a toolbar control also returns to the text.
  - Implementation note: check `KeyboardController` and the existing Escape handling in `handleEmojiKeyDown` and `handleLinkKeyDown` so the three paths do not conflict.
  - Unit tests for this belong to T13 (keyboard, return path), not to this task.
- ADR 0025 is accepted. The remaining-characters label is a pair of keys, rendered as `${n} ${word}` (singular for exactly 1, plural otherwise, including 0).
- New `TextEditorLabels` keys: `limitReached` ("Character limit reached"), `remainingCharactersSingular` ("character left") and `remainingCharactersPlural` ("characters left").
- A visually hidden `aria-live="polite"` region announces the remaining-characters label once when crossing to ≤ 20, and `limitReached` when an input is blocked. No per-keystroke announcements.
- Chips keep a visible border under `@media (forced-colors: active)`.

**Manual test _(required — not waveable)_:**
- [ ] Given `Alt+F10` in the text, then focus moves to the first tool. Pass: correct target.
- [ ] Given focus on a toolbar control, when `Esc` or `Alt+F10` is pressed, then focus returns to the text with the caret where it was. Pass: caret restored, and an open Fields menu or popover closes first on `Esc`.
- [ ] Given VoiceOver, when crossing 20 characters left, then the message is announced once. Pass: announced once.
- [ ] Given DevTools forced-colours emulation, then the chip border is visible. Pass: visible.

**Commit:** `feat(web-components): EOA-21589 add text editor keyboard and announcement support`

### Task 12: IME composition at the limit

**Status:** re-scoped into T16 (decision, user, 2026-12-02). No separate implementation task. Reason: the product has no multilingual requirement, the company's languages are non-Asian and RTL is out of scope, so CJK composition is an edge case. The realistic cases are dead keys (accents on Spanish and French layouts) and mobile keyboard composition at the limit, which T16 verifies. CJK is best-effort and untested; T15 states this.
**Executor:** @qa-subagent (verification inside T16), @frontend-subagent (fix only if the check fails)
**Files:** `helpers/plugins/limit.ts` (modify only if needed)

**Acceptance criteria (carried into T16):**

- Chromium: CDP `Input.imeSetComposition` at 2 characters left, with a multi-character composition and its commit.
- macOS Chrome and Safari: at 1 and at 0 characters left, type "é" with Option+E then E.
- Mobile (only when a real device is available): type a word that crosses the limit.
- Pass: no stuck or duplicated composition text, no text lost beyond what the limit blocks, and the value never ends above `charCount`. The `tooLong` validator is the safety net.
- If a check fails, log a new task and fix as follows: allow composition transactions, then trim to the limit at `compositionend` with an `external` transaction.

**Commit:** `fix(web-components): EOA-21589 keep ime composition working at the text editor limit` (only if changed)

### Task 13: Editor unit tests for v2 additions

**Status:** pending, partly done early. The emoji tool and `linkTransform` specs were written during T9 and T10 (not in those tasks' scope; reconciled here on 2026-12-01): `bds-text-editor.emoji.spec.ts`, `bds-text-editor.emoji-reset.spec.ts`, `bds-text-editor.link-transform.spec.ts`, plus the label and a11y additions in `labels.spec.ts` and `a11y.spec.ts`, and catalog rows FM-TE-15 to FM-TE-38 (commits 5d2f2ca1 and 05e30ffe). Remaining scope is listed below.
**Executor:** @testing-subagent
**Files:** extend `bds-text-editor.a11y.spec.ts`, `.plugins.spec.ts` and the component-level value specs (the emoji and link-transform specs above are done)

**Unit tests to cover:**

- **`toolbar` (done in T9 and T10, see the files above):** the emoji tool renders when listed, inserts at the cursor, closes and refocuses, and is disabled at the limit. `linkTransform` success, pending loading, rejection with "Insert as is", and too-long after the transform.
- **`a11y`:** `Alt+F10` target; live-region messages at the threshold and the limit, announced once; new `labels` keys `limitReached` and remaining-characters override correctly (`insertEmoji`, `linkTransformError` and `insertLinkAsIs` are done).
- **`plugins`:** composition handling only if T16's check leads to a change.
- **v1 gap (carried over):** `\r\n` is normalised on every value path at component level. Cover the `value` prop at mount, a later `value` change, `defaultValue`, form reset, `insertText` and paste, each asserting one paragraph break per `\r\n` and the serialised `value` containing `\n` only. The serializer and plugin specs already cover parse and paste in isolation; the component-level paths have no spec.
- **Keyboard:** (the Escape and refocus paths of the Emoji tool are done) the Emoji button opens with `Enter` or `Space`; focus returns to the editor after a pick or `Esc`; the return path from the toolbar (T11).
- **Failure-modes catalog:** extend `ai-work/testing/failure-modes/bds-text-editor.md` for what remains (announcements, composition, keyboard, return path); the emoji tool and `linkTransform` rows exist.
- Coverage-phase only (≥ 80%).

**Manual test:** N/A. Validated with `pnpm test` and the coverage report.

**Commit:** `test(web-components): EOA-21589 cover text editor announcements, composition and keyboard`

### Task 14: JSDoc audit (both components)

**Status:** done (commit 21efe5e9). Only the two component `.tsx` files changed. Per-key JSDoc on the `types/` interfaces was tried and reverted (user decision, 2026-12-02: option 3); the label keys are listed in the `labels` prop description. Left for T15: the live-region announcement rules, the `linkTransform` contract details (overlapping calls, no cancellation, what discards a pending result), the keyboard maps, the `Esc` `defaultPrevented` note, FM-TE-51 and FM-TE-52 (keep as is, document), and which events `insertText` and `insertField` trigger.
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.tsx`, `bds-emoji-picker.tsx` (modify)

**Acceptance criteria:**

- Every member of both components is re-read and meets the JSDoc gate.
- The class-level JSDoc lists the `toolbar` slot.
- No version labels or ticket IDs in consumer-facing text.
- `pnpm check:cem` reflects the API.

**Manual test _(required — not waveable)_:** Pass: lint is clean, and every member has a description in `custom-elements.json`.

**Commit:** `docs(web-components): EOA-21589 audit text editor and emoji picker jsdoc`

### Task 15: Complete stories and MDX (both components)

**Status:** done (commit aaac50e9), with a polish pass planned after T16 (user decision, 2026-12-02). Editor MDX 552 to 616 lines, stories 883 to 1,135 (a trim pass cut 759 to 616 and 1,257 to 1,135; the targets of about 590 and 1,080 were not reached). Open after T16: write the IME/composition sentence (dead keys and mobile keyboards verified, Asian input methods not tested); re-check the React and Vue snippets (the shared `shorten` import, `:link-transform`, `v-model`) through the pack pipelines; verify in a browser the picker `Tab` landing on the Emoji button, toolbar `Home`/`End` and wrapping, chip delete with Backspace and `Esc` `defaultPrevented`; check the `Default` story's Show code for a duplicated `fields` script (`defaultSourceTransform` duplicated it on WithFields and CounterAndLimit, which keep explicit overrides); the `States` Plain column sits on a grey canvas; the picker labels' English defaults are not in the docs; the `Intl.Segmenter` browser floors and the Spanish labels were not reviewed; `development-standards.md` and the `documentation-knowledge` skill were updated for the usage-guidelines pattern (those files are outside `origin`).
**Executor:** @documentation-subagent
**Files:** `apps/boreal-docs/src/stories/forms/bds-text-editor/*` (modify). Decision (user, 2026-12-02): the picker has no docs folder of its own; its stories and its MDX section live under `bds-text-editor` (title `Forms/Text Editor`), as `bds-date-picker` does for `bds-calendar-grid`. Phase 1 proposal accepted with its recommendations for D1 to D8; the usage guidelines use option 1 ("When to use it" and "Avoid when", with inline warning callouts). The documentation subagent loads the `writing-clearly-and-concisely` skill.

**Acceptance criteria:**

- **Editor stories:** every Figma state, the toolbar configurations (Minimal, Extended with emoji and fields, Custom), `linkTransform`, and inside a form.
- **Short URL (`linkTransform`) docs, story and MDX section:**
  - How it works: the editor never shortens or redirects anything. The consumer supplies `linkTransform`, an async function that receives the sanitised URL and returns the URL to insert, normally by calling their own backend or a third-party shortener (for example Bitly) that creates the short link and does the redirecting. The editor inserts the returned string as plain text (it is not re-sanitised and not turned into an anchor), trimmed.
  - A complete example that calls a backend endpoint with `fetch` (POST the URL, read the short URL from the JSON response, throw on a non-2xx status), with the consumer owning authentication, rate limits, timeouts (for example `AbortSignal.timeout`) and CORS. Never put a shortener API secret in the browser; call it through the consumer's own backend.
  - Contract: a rejection, a synchronous throw, or a non-string or blank result shows the failure line "Couldn't shorten this link." with an inline "Insert as is" action; pressing Insert again retries; the too-long check applies to the returned URL; editing the URL, Escape or closing the popover discards a pending call (the call itself cannot be cancelled, and overlapping calls are possible); without `linkTransform` nothing changes.
  - It is a JS property only (no attribute), so React and Vue set it as a property; show both snippets. Document the `linkTransformError` and `insertLinkAsIs` labels.
  - The playground and story use a fake `https://sho.rt/x` that does not resolve; say so.
- **Editor MDX:** the full sections from the design (usage, how to use, value format, counter rules, keyboard map including `Alt+F10`, React and Vue snippets).
- **Picker:** stories in the editor's stories file and an "Emoji picker" section in the editor MDX, for standalone use in a `bds-popover`, `bdsEmojiSelect`, locale, labels (per-story `argTypes` override because `labels` collides with the editor's), and a short contributor note on regenerating the datasets.
- **Picker keyboard map:** arrow keys move cell by cell, `Home`/`End` go to the start and end of the row, `Ctrl+Home`/`Ctrl+End` to the first and last emoji, `Enter` and `Space` pick, the tab bar arrows switch category with `Home`/`End` jumping to the first and last tab, `Esc` and `Tab` as decided in the editor's popover, and the search field's Clear button as a tab stop before the grid.
- **Regenerating the emoji data (contributor note in the picker MDX):** the datasets are generated by hand. After bumping `emojibase-data`, run `pnpm exec tsx src/components/forms/bds-text-editor/bds-emoji-picker/helpers/emojiManifest.ts` from `packages/boreal-web-components`, check the output is committed unformatted (the folder is in `.prettierignore`), and record the new gzipped sizes. New emoji are missing until this is done. Also document that the picker hides emoji the device cannot render, with the limits (a two-form check by emoji version, hidden when canvas reads are blocked is avoided by a control emoji).
- **Editor MDX note:** composition (IME) at the character limit is verified for accent dead keys and mobile keyboards; Asian-language input methods are not tested.
- Every claim is checked against the code.

**Manual test _(required — not waveable)_:** Run `pnpm dev:docs`. Pass: renders without console errors, and the snippets are correct.

**Commit:** `docs(docs): EOA-21589 complete text editor and emoji picker docs`

### Task 16: Full QA — browsers, React/Vue parity, screen readers

**Status:** phases A to D done (2026-12-03). Phases B to D (raw component on port 3334; Chromium, WebKit, Firefox with real key presses; Chromium CDP for composition) passed except: (D1) Firefox inserts a field twice on keyboard Enter in the Fields menu (T39); (D2) Firefox makes the picker's scroll area a Tab stop, so the grid keyboard path fails (T40); (D3) Retry did not recover in Chromium and WebKit after the emoji chunk failed, and a native `import()` of the same URL rejected with no request while a `?x=1` URL loaded, which contradicts the T36 investigation (T36 reopened; Firefox inconclusive, D4); (D5) at the limit the disabled Emoji tool keeps `tabindex="0"` (Tab order still correct, non-blocking); (D6, D7) in Firefox the last item of a scrolling Fields menu sits 6 px past the scroller with its ring cut off, and `:focus-visible` is false on the first ArrowDown item (follow-up draft §14); (D8, D9) the editor container border is 1.2 to 1.3:1 and the focus ring is about 1.8:1 (engage) and 2.0:1 (proximus) against white, both below 3:1 (follow-up draft §15). Passes: the Emoji tool by mouse and keyboard in all three browsers, `Esc` from the search field, a tab and a grid cell, Tab out of the grid, the one-tab-stop toolbar, the disabled first tool, T31 and T38, the link flow, the live region, chip Backspace, `Esc` bubbling with `defaultPrevented` true, picker tabs and accent-insensitive search, `:focus-visible` with real Tab. Composition at the limit (Chromium CDP, 10 characters): a 4-character composition at 2 left is refused whole with no stuck composition, é at 1 left is accepted, ü at 0 left is blocked, with `limitReached` announced; WebKit and Firefox were only approximated with `insertText`. Themes: text contrast 10.5 to 14.4:1 in all four; the picker states were not contrast-measured; toolbar `Home` and `End` with wrapping were not run. The picker keyboard and dead-key checks need the user's real devices. Earlier: in progress. Manual checklist (Safari.app, NVDA and VoiceOver on the picker grid and chips, a real Windows device for flags, dead keys and a real input method on macOS, a mobile keyboard): marked done by the user on 2026-12-03; no results or defects were recorded or reported to the agent. The VoiceOver check of the T11 announcements was recorded earlier (passed). Phase A (2026-12-02, Chromium only): React and Vue parity through the pack apps. Pass in both wrappers: value binding (`value`/`onBdsInput`, `v-model`), typing and app-side updates, form submit with tokens, validation and reset, mouse open of the Emoji tool, pick at the caret, `emojiLocale="es"`, `linkTransform` as a property (success and rejection with "Insert as is"), `Alt+F10`, the live region (React), the link popover closing on `disabled` and when `link` is dropped (React), the standalone picker's `bdsEmojiSelect` and `labels`, and event counts. No snippet correction is needed in the docs MDX. Divergences from the raw component are logged as T35. D4 (the Spanish picker keeps the English search placeholder) is by design: category names follow `locale`, the other texts follow `labels`. Not yet run: WebKit and Firefox (both installed for Playwright), the Vue gaps (no-transform link, `Esc` from the toolbar, live region, `disabled` and `link` close, limit check), the four themes, composition, and the checks that need the user. The scratch pages in `examples/react-testapp/src/App.tsx`, `examples/vue-testapp/src/App.vue` and the two `shorten.ts` files are kept uncommitted (the user stashes them later). 
**Executor:** @qa-subagent
**Files:** none

**Acceptance criteria:**

- Re-run the key scenarios of v1 (T5 and T6) and v2 (T5, T6, T9 to T12):
  - in Chromium, Firefox and WebKit, and in Safari by hand
  - through the raw component and the React and Vue **pack** pipelines
  - including a real `<form>` submit and `v-model`
- NVDA (Windows Chrome and Firefox) and VoiceOver (macOS Safari and Chrome): textbox name and description, chips, announcements, picker grid.
- `:focus-visible` checks use real `Tab` presses.
- **Carried over from v1 (not verified there):**
  - The Fields menu: the standard 3px focus ring on menu items is not clipped by the 4px list padding in Chromium, WebKit and Firefox, including with a scrolling list. `release/current` now has the `bds-dropdown` padding change from EOA-18734, so this can be checked on the real base.
  - The field chip and readonly scenarios in WebKit and Firefox, and the caret after a chip at the end of a line in Firefox.
  - A real OS or mobile IME and Safari.app (the IME part is T12).
  - React and Vue wrappers in a browser through the pack pipelines.
- **Four brand themes (replaces T18):** by hand, switch `body[data-theme]` through engage, connect, protect and proximus and check every editor state and the picker (colours follow the tokens; focus, error and disabled remain visible).
- Defects are logged as new tasks.
- **Carried over from T12 (re-scoped):** the composition-at-the-limit checks listed in T12 (CDP composition in Chromium, dead keys on macOS Chrome and Safari, a mobile device if available).
- **Carried over from T9:** a Chromium recheck of the three T9 fixes (the editor disabled while the emoji popover is open leaves no empty popover; focus lands in the picker's search field after a successful Retry; the inner popover events `bdsClickIn`, `bdsClickOut` and `bdsVisibilityUpdate` never reach the editor host), the WebKit Retry that does not recover after a failed dynamic import (check in Safari.app too), and the React and Vue parity of the Emoji tool.

**Manual test (required):**
- [ ] Given every scenario in each surface and browser, then the behaviour matches. Pass: no divergence, or every divergence is logged.
- [ ] Given each screen reader, then the announcements match the design. Pass: all announced.

**Commit:** none.

### Task 17: Bundle verification

**Status:** done (2026-12-02, no commit). Built with `stencil build` in `packages/boreal-web-components` and compared against a build of the merge-base (2eeb04c7, `release/current`) in a temporary worktree (removed afterwards). Gzipped sizes use Python gzip level 9 on `dist/esm`; `gzip -c` (level 6) gives about 3% more.

| Chunk | Base | Now |
| --- | --- | --- |
| `bds-text-editor.entry.js` (the editor alone: `bundles` in `stencil.config.ts`) | 609,110 B raw, 144,458 B gz | 621,851 B raw, 146,942 B gz (+2,484 B gz) |
| `bds-emoji-picker.entry.js` | none | 23,104 B raw, 6,304 B gz |
| `emoji-en` (lazy, 1,923 emoji) | none | 335,685 B raw, 47,261 B gz |
| `emoji-es` (lazy) | none | 287,965 B raw, 40,269 B gz |
| `bds-toolbar_3.entry.js` | 7,934 B raw, 2,342 B gz | 9,157 B raw, 2,690 B gz (+348 B gz, the roving tabindex re-sync) |

Results: ProseMirror (`EditorView`, `prosemirror`) appears only in the editor chunks (`dist/esm`, `esm-es5`, `cjs`, and the hashed `dist/boreal-web-components` entries). The emoji data appears only in `emoji-en` and `emoji-es`, which the picker loads with `import('./emoji-en-*.js')` and `import('./emoji-es-*.js')` on mount; the picker entry holds none of it. All other chunks together went from 5,147,420 B raw (1,474,500 B gz) to 5,150,862 B raw (1,474,286 B gz), which is +3.4 kB raw and -214 B gz. That net comes from Stencil regrouping components: `BdsSearchBar` split from `BdsButtonGroup`, and `BdsTab`, `BdsTabGroup` and `BdsTabContent` joined `BdsSpinner` (`bds-spinner_4`). The tab group chunks got smaller (33,600 B to 33,258 B raw). Search bar plus button group are +722 B gz as separate chunks. Source changes outside the family: `bds-search-bar` (T25), `bds-toolbar` (T32), `bds-tab-content` (T24) and `Icons.ts` (+3 lines).

Open for T17's decision: the gzipped `emoji-en` and `emoji-es` chunks (47 kB and 40 kB) are above the 20 to 35 kB estimate of T3. Trimming tags is possible if the size matters; no change was made.
**Executor:** main thread (no executor)
**Files:** none

**Acceptance criteria:**

- After `pnpm build`, ProseMirror appears only in the `bds-text-editor` chunks, emoji JSON only in its own lazy chunks, and no other component's chunk grew.
- Record the gzipped sizes.

**Manual test _(required — not waveable)_:** Pass: `grep` for `EditorView` across the other chunks finds nothing, and the sizes are recorded.

**Commit:** none.

### Task 18: Chromatic in all four brand themes

**Status:** dropped (decision, user, 2026-12-02). Chromatic cannot be run locally. The four-theme check of the editor and the picker moves to a manual pass in T16. Not carried forward to the follow-up draft or v3 (decision, user, 2026-12-04): Chromatic snapshots have to run in the CI/CD pipeline, which is not available for this work.
**Executor:** @documentation-subagent (story theme variants), @qa-subagent (review)
**Files:** story files from T15 (modify, if theme variants are needed)

**Acceptance criteria:**

- Chromatic snapshots cover every editor state and the picker in all four brand themes, using the T1 differences.
- Visual diffs are reviewed and accepted, or logged as defects.

**Manual test _(required — not waveable)_:** Pass: the Chromatic build is approved with no unexplained diffs.

**Commit:** `docs(docs): EOA-21589 add brand theme snapshots for text editor and emoji picker` (only if stories changed)

### Task 19: Consolidated mutation testing (v1 and v2 units)

**Status:** deferred to v3 (decision, user, 2026-12-02). It is resource-heavy and the unit coverage is already high (about 99.7% statements on `bds-text-editor.tsx`, 100% on `bds-toolbar.tsx`, 100% on most picker files). Its target scores (>= 90% per unit) are not met or measured in v2. Owned by the v3 ticket `ai-work/tickets/EOA-22368-bds-text-editor-v3-phase-1.md` since 2026-12-04 (moved there from follow-up draft §18).
**Executor:** @testing-subagent
**Files:** one local Stryker config per unit (never pushed); existing spec files when a survivor needs a test

**Acceptance criteria:**

- Load the `mutations-testing` skill.
- Run Stryker on `serializer.ts`, `counter.ts`, `plugins/limit.ts`, `plugins/plain-paste.ts`, `emojiSearch.ts`, `bds-text-editor.tsx` and `bds-emoji-picker.tsx`.
- Score ≥ 90% per unit.
- Survivors are closed by extending the existing spec files. Record the scores.

**Manual test:** N/A. Pass: the reports show ≥ 90% per unit.

**Commit:** `test(web-components): EOA-21589 close mutation testing gaps` (only if specs changed)

### Task 20: Editor `--bds-text-editor-max-height` custom property

**Status:** done (commit ec1b6490). Browser-verified: 212px by default with 30 lines, 120px with `--bds-text-editor-max-height: 120px`, both scroll.
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.scss` (modify)

**Acceptance criteria:**

- `.bds-text-editor__editable` reads `max-height: var(--bds-text-editor-max-height, #{$editable-max-height})`. The fallback is the current 10-line value, so the default does not change.
- The property is documented in the SCSS header next to `--bds-text-editor-radius`.
- Checked against the compiled CSS.

**Manual test _(required — not waveable)_:**
- [ ] Given no custom property, then the editable stops growing at about 212px. Pass: unchanged from before.
- [ ] Given `--bds-text-editor-max-height: 120px` on the host, then the editable stops at 120px and scrolls. Pass: applied.

**Commit:** `feat(web-components): EOA-21589 add max height custom property to bds-text-editor`

### Task 21: Editor typed-text colour aligned with `bds-text-field`

**Status:** done (commit 3735b26f). Decision (user, 2026-12-02): keep. The editor's text and caret use `--boreal-text-default`, equal to the `bds-text-field` shell in all four themes. Finding: the `bds-text-field` `<input>` has no `color` rule and computes `rgb(0,0,0)` in every theme, so the actual typed text differs from the editor's (engage `rgb(39,42,47)`); logged as T34.
**Executor:** @frontend-subagent
**Files:** `bds-text-editor.scss` (modify)

**Acceptance criteria:**

- The typed text and caret colour use `$boreal-text-default`, the token `bds-text-field` inherits from the shared field shell, instead of `$boreal-text-default-darker`.
- Confirm in a live page that the editor and a `bds-text-field` show the same text colour in the default theme.
- Placeholder, disabled and readonly colours are unchanged.

**Manual test _(required — not waveable)_:**
- [ ] Given an editor and a text field side by side with the same text, then the computed text colour is identical. Pass: identical.

**Commit:** `style(web-components): EOA-21589 align text editor text colour with text field`

### Task 22: Editor text-only Fields button look

**Status:** done, no change needed. `renderFieldsTool` already matches: `icon` is icon then chevron, `text` is "Fields" then chevron without the icon, `icon-text` is icon, text, chevron, with a 4px `bds-button` gap in all three (engage, computed layout).
**Executor:** @frontend-subagent, @qa-subagent (manual test)
**Files:** `bds-text-editor.tsx`, `bds-text-editor.scss` (modify only if the look differs)

**Acceptance criteria:**

- `fieldsButton="text"` shows the "Fields" text and the chevron, without the icon. `"icon-text"` shows icon, text, then chevron, with the standard gap. Both use existing `bds-button` tokens only.
- Read the current implementation first. If it already matches, record that and change nothing.

**Manual test _(required — not waveable)_:**
- [ ] Given each `fieldsButton` value (`icon`, `text`, `icon-text`), then the button matches the look above in the default theme. Pass: all three.

**Commit:** `style(web-components): EOA-21589 align text editor fields button variants` (only if changed)

### Task 23: Relocate the editor and picker into one family folder

**Status:** done (commit 93101e02). Decision (user, 2026-11-24): option B, the picker lives with the editor, following the `bds-date-picker` family layout.
**Executor:** main thread (no executor)
**Files:** `packages/boreal-web-components/src/components/forms/bds-text-editor/` (moved), `testing.config.ts`, `.prettierignore`, `apps/boreal-docs/src/stories/forms/bds-text-editor/bds-text-editor.stories.ts`

**Result:**

- `forms/bds-text-editor/bds-text-editor/` holds the editor (`bds-text-editor.tsx`, `.scss`, `types/`, `helpers/`, `utils/`, `__test__/`). `forms/bds-text-editor/bds-emoji-picker/` holds the picker (generator and generated data from T3; T4 onward add the rest).
- Relative paths fixed in `types/enum.ts`, the SCSS `@use` and six spec files. The generator, `testing.config.ts` and `.prettierignore` point at the new picker path. The docs story's `dist/types` import now reads `.../bds-text-editor/bds-text-editor/types/types.js`.
- No change to tag names, public API or `stencil.config.ts` (the bundle is declared by tag).

**Manual test _(required — not waveable)_:**
- [x] Generator re-run: hashes identical to the committed datasets. Pass.
- [x] Full unit suite: 395 suites, 5816 tests pass. Pass.
- [x] `pnpm build` exits 0 and `dist/types/.../bds-text-editor/bds-text-editor/types/` exists. Pass.
- [x] ESLint on the whole family: clean. Pass.

**Commit:** `refactor(web-components): EOA-21589 group bds-text-editor and bds-emoji-picker in one family folder`

### Task 24: `bds-tab-content` initial active state from the tab's properties

**Status:** done (commit c36f6081). Found by the T6 manual test: the first tab's panel is hidden on first load when the tabs are rendered from JSX, and appears only after a click. Cause: `bds-tab-content.componentWillLoad` looks for `bds-tab[name="…"][selected]` as an attribute selector. `bds-tab.name` is not reflected and `selected` reflects only after the tab renders, so a property-rendered tab matches neither.
**Executor:** @frontend-subagent
**Files:** `packages/boreal-web-components/src/components/navigation/bds-tab-group/bds-tab-content/bds-tab-content.tsx` (modify), its spec (create or extend)

**Acceptance criteria:**

- `componentWillLoad` also resolves the initial state from the tab elements' `name` and `selected` properties, keeping the existing attribute-based result for markup that uses attributes.
- Existing behaviour is unchanged for static HTML and for later `bdsTabSelect` events.
- A spec covers: tab rendered with properties only (no attributes) makes the matching panel active; tab with attributes still works; a non-selected tab's panel stays inactive.

**Manual test _(required — not waveable)_:**
- [x] Given a `bds-tab-group` whose tabs are rendered with properties only (the emoji picker), then the first panel is visible on first load. Pass: visible without a click. Chromium and WebKit.
- [x] Given the existing `bds-tab-group` stories, then they still show the selected tab's panel on first load. Pass: unchanged. Storybook stories and static attribute markup checked.

**Commit:** `fix(web-components): EOA-21589 show the initially selected tab panel when tabs are set by property`

### Task 25: `bds-search-bar` consumes Escape only when it has something to do

**Status:** implemented, specs pass (search bar 330 tests, picker 322, `bds-table.toolbar` 48; 16 of 25 new search-bar tests and 3 of 5 new picker tests fail on the old behaviour); commits cdc704f5 and 4b4401ac; follow-up commits 8d047151 (fix: Escape from a suggestion item in items mode closes the list and returns focus to the input) and ca645d18 (specs). Browser-verified on 2026-12-01 in Chromium and WebKit: Escape from a suggestion item, Escape from the input, Escape from the picker's search field closing an enclosing popover, plain and collapsible bars. Not covered: slotted-list mode (catalog row PD-09, pending-decision). Detection of an open suggestions list uses the popover host's `aria-hidden === 'false'` (one render of lag). Found by the T6 manual test: `bds-search-bar` calls `stopPropagation` and `preventDefault` on Escape even when it has nothing to clear, so an enclosing `bds-popover` (the editor's Emoji tool) never sees it and does not close. Proposed fix: consume Escape only when the value or typed text is non-empty, a minimised bar closes, or its own suggestion list is open; otherwise let it bubble. Needs its own spec and a check of the existing search-bar tests. The alternative is for T9 to handle Escape itself in the popover content.

### Task 26: Picker hides emoji the device cannot render

**Status:** done (commit 5c037d90). Detection cost 16-21 ms cold in Chromium and 29-33 ms in WebKit, 16 canvas draws. Found by the user during T6 testing: some emoji render as a black rectangle. Investigation (2026-11-24, macOS 26.7, Chromium 156 and WebKit 27.2): the 9 emoji of emoji version 18 (cracking face, leftwards and rightwards thumb signs, monarch butterfly, pickle, lighthouse, meteor, eraser, net with handle) render as an empty box; versions up to 17 render. A platform can only draw emoji up to the version its font supports, so older Windows and Android devices will lack more. The family emoji look like one generic icon on macOS; that is Apple's own glyph, not a defect.
**Executor:** @frontend-subagent
**Files:** `bds-emoji-picker/helpers/emojiSupport.ts` (create), `bds-emoji-picker/bds-emoji-picker.tsx` (modify), `helpers/flagSupport.ts` (keep or fold in)

**Acceptance criteria:**

- At runtime, per distinct emoji `version`, render a few of that version's emoji on a canvas and treat the version as supported when at least one candidate draws with colour (a missing glyph is black or grey). Candidates are several per version so a naturally grey emoji does not cause a false negative. No user-agent sniffing. Versions older than 11 are always treated as supported.
- **Control emoji:** before any version is tested, draw an emoji every device supports (for example 🙂). If it does not come out coloured, the canvas is unreliable (blocked or noisy reads from privacy modes), so nothing is hidden.
- **Broken sequences:** a candidate that is a multi-part sequence also has to draw at about the width of one emoji (measured against a single-emoji reference). If it is much wider (about 1.5 times or more), the sequence broke apart into its component emoji and counts as not rendered.
- Results are cached per version. When no canvas or 2D context is available, everything is treated as supported.
- Emoji from unsupported versions are removed from the category grids and from search results. A group left empty is dropped, with its tab. The flag check stays as it is.
- Detection runs once per page, after the data loads, and its cost is reported.
- The behaviour is testable with a stubbed canvas (T8 adds the unit tests).

**Manual test _(required — not waveable)_:**
- [x] Given this Mac, then the nine version-18 emoji do not appear in any grid or in search ("pickle" and "cracking face" give no results), and every other emoji still appears. Pass: only those nine are missing. 1,914 shown = 1,923 minus 9, in Chromium and WebKit. "pickle" still returns the cucumber, which carries that tag; the version-18 pickle is hidden. Run by the implementing subagent on an isolated build.
- [x] Given a stubbed canvas that makes versions 15 and above draw as grey boxes, then those emoji are hidden and earlier ones remain. Pass: matches the stub. Total 1,849, matching the dataset counts per group.
- [x] Given a stubbed canvas that returns blank image data (a privacy mode), then nothing is hidden. Pass: all 1,923 shown (flags permitting). Verified; also nothing hidden when `getContext` returns null.
- [x] Given a stub that draws a multi-part sequence as its separate parts side by side, then that version is hidden. Pass: hidden. With versions 12.1, 13.1 and 15.1 doubled in width: total 1,856, those versions hidden.
- [x] Given the full test suite and a build, then they pass. Pass: no regressions. Build exit 0, ESLint and type-check clean, data chunks still lazy. The full unit suite was last run for T24 (5,822 tests); T26 adds no spec yet (T8).

**Commit:** `feat(web-components): EOA-21589 hide emoji the device cannot render`

### Task 27: Forced-colours focus and hover indicators (library-wide)

**Status:** moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §8 (decision, user, 2026-12-03; no Jira ticket yet, so the ID is added to the draft when one exists). Previous status: pending, not scheduled with T1 to T26. Found by the T7 manual test: with `forcedColors: active` the picker's focused cell shows no ring and hover is invisible. The cause is shared by the library: `bds-focus-ring` is a `box-shadow`, which forced-colours mode removes, and nothing in the library has a `@media (forced-colors: active)` fallback. Fixing only the picker would diverge from the other components, so the fix belongs in the shared mixin (for example an `outline` that forced-colours mode keeps) with a review of the components that depend on it. Needs its own plan and the user's decision on scope before any work. The editor's own forced-colours requirement (chip border, T11) is separate and already planned.

### Task 28: Picker fixes from the unit-test audit

**Status:** done (2026-12-02): all three browser checks passed in Chromium and Playwright WebKit. Labels with an `undefined` key keep the English defaults (placeholder, no-results text, "Search results" heading, announcement wording); an empty dataset (the lazy chunk routed to an empty array) and a dataset fully removed by the support filter both show "No emoji found". The empty state renders only that text, with no search field and no live region. Earlier: implemented, specs pass (317 tests, 37 new: 20 of them fail on the old behaviour); commits 17b3dab9 and 898b4ec7; the tab-stop browser test passed on 2026-12-01 (Chromium and WebKit). The follow-up fix 8d047151 (with specs in ca645d18) makes the stop follow mouse and programmatic focus through an `onFocusin` handler on the grid (catalog row FM-EP-27); the same defect in `bds-calendar-grid` is filed as `ai-work/qa/bug-reports/2026-12-01-bds-calendar-grid-bug-001.md`. Decisions (user, 2026-11-30): fix FM-EP-21, FM-EP-22 and FM-EP-24; FM-EP-20 goes to T25; FM-EP-23, FM-EP-25 and FM-EP-26 are accepted as the contract with no code change. Found by the T8 audit (catalog rows FM-EP-20 to FM-EP-26).
**Executor:** @frontend-subagent, then @testing-subagent for the specs
**Files:** `bds-emoji-picker.tsx` (modify), the picker specs (extend)

**Proposed fixes:**

- **FM-EP-21, blank labels:** `labels = { noResults: undefined }` overrides the default through the object spread and blanks the placeholder, the no-results text and the announcement. Merge only the keys that are defined. The same spread pattern is used by `bds-date-picker` and `bds-text-editor` (ADR 0014), so the other two components need a follow-up decision.
- **FM-EP-22, tab stop reset:** with focus on the sixth cell, setting `labels` moves the only `tabindex="0"` back to the first cell while DOM focus stays on the sixth, because the keyboard controller is re-attached on every render. Re-attach only when the grid element or its set of buttons changes.

- **FM-EP-24, empty picker:** when no category remains (an empty dataset, or every emoji hidden by the support filter), show the `noResults` text instead of a blank box.

**Accepted, no code change (catalog rows become `confirmed`):** FM-EP-23 (ancestors are shielded from the search field's focus and blur; a listener on the picker element itself still sees them), FM-EP-25 (the detection thresholds are tuning constants and are not pinned by tests) and FM-EP-26 (a lone combining-mark query returns no results; `bdsInput` always carries a value because only the picker's own search bar fires it). FM-EP-20 is resolved by T25.

**Manual test _(required — not waveable)_:**
- [x] Given `labels` with an `undefined` key, then the English default text shows. Pass: no blank text.
- [x] Given focus on a cell in the grid, when `labels` changes, then the single tab stop stays on the focused cell. Pass: tab stop unchanged. Verified in Chromium and WebKit.
- [x] Given an empty dataset, then the picker shows the no-results text. Pass: visible message.

**Commit:** `fix(web-components): EOA-21589 keep picker labels and grid tab stop stable` (and specs)

---

### Task 29: `bds-search-bar` first Escape swallowed after the text is deleted by hand

**Status:** moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §9 (decision, user, 2026-12-03; no Jira ticket yet, so the ID is added to the draft when one exists). Previous status: pending (needs the user's decision). Found by the T25 browser QA. After typing and then deleting the text by hand, `typedText` is `''` (not `null`), so `clearsQuery` in `listenKeydown` is true and the first Escape is consumed although the field is empty and nothing closes. An enclosing popover needs a second Escape. Pre-existing; the plain bar behaves the same. Proposed fix: treat an empty `typedText` as nothing to clear. The playground steps use the clear button meanwhile.

### Task 30: `bds-search-bar` nested event leak and Escape `defaultPrevented`

**Status:** moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §9 (decision, user, 2026-12-03; no Jira ticket yet, so the ID is added to the draft when one exists). Previous status: pending (needs the user's decision). Found by the T25 browser QA. (a) The inner list popover's `bdsOpen` and `bdsClose` bubble out of the search bar to an enclosing popover, so a consumer listening on the outer popover without checking `event.target` sees them. (b) In items mode, an Escape that bubbles has `defaultPrevented` true; the source is between the input and `bds-text-field`, not the bar's own handlers. A consumer that skips Escape when `defaultPrevented` would ignore it. Both are pre-existing; investigate before deciding.

### Task 31: Link popover stays open when the editor is disabled or read-only

**Status:** done (user approved 2026-12-02; commit 5e75f1e0, with the same fix applied when `link` is dropped from `toolbar`, FM-TE-58). Browser-verified in Chromium. Original report: Found by the T10 browser QA (Chromium, 2026-12-01). With the link popover open, setting `disabled` on the editor leaves the popover open (`aria-hidden="false"`, URL field visible). It also happens with no transform, so it comes from the v1 link flow; the emoji popover got the same fix in T9 (`closeEmojiPicker()`). Proposed fix: close the link popover in `onEditableChange` when it is open, with a spec and a catalog row. Scope is one small method and its tests.

### Task 32: `bds-toolbar` roving tabindex missing inside Stencil hosts

**Status:** done (commit 2cf1506d, 91 toolbar tests, 100% coverage of `bds-toolbar.tsx`; manual test passed in Chromium, tabindex also in WebKit; 20 Storybook stories unchanged). The observer also watches `style` and `class` so an item revealed by CSS joins the set (found by QA). Known gap: an item with its own `visibility:hidden` inside an inherited-hidden toolbar is kept. Decision (user, 2026-12-02): fix it in `bds-toolbar`, not in the editor. Root cause (QA-confirmed, partially): `bds-toolbar` resolves its items once in `componentDidLoad`, and its item filter drops any item whose ancestors compute `visibility:hidden`. Inside a Stencil host that has not hydrated yet (`bds-text-editor`, `bds-card-header`, `bds-collapse-header`, `bds-dialog` header), the inherited `hidden` filters out every item, so no item gets a `tabindex` and each tool is a separate Tab stop. Storybook toolbars sit in plain `div`s, so the filter passes and they work. A toolbar revealed after load also never re-initialises. Pre-existing from v1 (filter added in 590c86f0, EOA-14928). Playground reproduction: the "bds-toolbar: single Tab stop" section in `index.html` (not committed).
**Executor:** @frontend-subagent (fix), @testing-subagent (specs), @qa-subagent (manual test)
**Files:** `src/components/layouts/bds-toolbar/bds-toolbar/bds-toolbar.tsx` and its specs (modify)

**Acceptance criteria:**

- Items hidden only by an inherited `visibility:hidden` from an unhydrated ancestor are not filtered out; items that are genuinely hidden (`display:none` or hidden on themselves) still are.
- The roving tabindex is re-synchronised when the toolbar's items change or appear later (slot or DOM changes, a toolbar revealed after load, a `toolbar` or `fields` change in the editor), keeping exactly one `tabindex="0"` and never moving focus.
- Specs cover the hidden-parent case and the re-sync.

**Manual test _(required — not waveable)_:**
- [x] Given the playground section, then the Tab order is Before, Insert emoji, editable, After and each toolbar has exactly one tabindex 0. Pass: Chromium.
- [x] Given `bds-card-header`, `bds-collapse-header` and `bds-dialog` headers, then each toolbar is one Tab stop. Pass: Chromium.
- [x] Given the 20 Storybook toolbar stories, then they are unchanged. Pass: same tabindex and Tab order as before the fix.
- [x] Given "Add tool" in the playground, then the new tool joins the roving set. Pass: one tabindex 0.

**Commit:** `fix(web-components): EOA-21589 keep bds-toolbar roving tabindex inside unhydrated hosts`

### Task 33: `bds-button-group` keyboard selector treats a disabled button as enabled

**Status:** moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §10 (decision, user, 2026-12-03; no Jira ticket yet, so the ID is added to the draft when one exists). Previous status: pending (needs the user's decision). Found by the T13 audit (catalog row FM-TE-60). `bds-button-group.tsx` passes `items: 'bds-button:not([disabled]) button'` to `setLinearNavigation`. `bds-button` does not reflect `disabled` on its host, so a disabled button's inner `<button disabled>` still matches. This is the selector T32 removed from `bds-toolbar` and the editor (commit c7e5c5ca). Only standalone groups are affected, because a group inside a toolbar skips its own keyboard setup. Proposed fix: the same selector change, with a spec (its keyboard spec builds the same selector in a helper, so it cannot see the defect).

### Task 34: `bds-text-field` input has no `color` rule

**Status:** moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` §11 (decision, user, 2026-12-03; no Jira ticket yet, so the ID is added to the draft when one exists). Previous status: pending (needs the user's decision). Found by the T21 browser check. The `<input class="bds-text-field__control">` has no `color` rule in the shared `form-field-control` mixin, so it renders the browser default `rgb(0,0,0)` in every theme, while the shell colour is `--boreal-text-default`. Proposed fix: `color: inherit` in the shared control mixin, which affects every component that uses it and needs its own review and visual pass (Chromatic).

### Task 35: `componentOnReady` missing in the wrapper build breaks `bds-emoji-picker.setFocus()`

**Status:** done (commits 0bcc5779 fix and 31e5f836 specs; 42 new tests, `componentReady.ts` at 100%). The fix is `whenComponentReady` (awaits `componentOnReady` when it is a function, otherwise polls the `hydrated` class for at most 60 frames and resolves) in the picker's `setFocus()`, plus `focusEmojiPicker` in the editor, which logs a rejected `setFocus` instead of dropping it. Verified in Chromium, WebKit and Firefox through the React and Vue pack apps: `Alt+F10` then `Enter` or `Space` focuses the picker's search field, `Esc` returns to the text, standalone `setFocus()` and the error-state Retry focus. Root cause: T16 phase A saw three divergences in the React and Vue example apps; the investigation (Chromium, packed builds) traced them to one component defect. The wrappers bundle the components from `dist/components` (the `dist-custom-elements` build), where `HTMLElement.prototype.componentOnReady` does not exist; it exists only in the lazy loader build that the raw playground and script-tag consumers use. `bds-emoji-picker.setFocus()` calls `componentOnReady()` six times (`bds-emoji-picker.tsx` lines 148 to 163: the host, the retry button, `bds-tab-content`, `bds-search-bar`, `bds-text-field`) and is the only non-test caller in `src/`. In the wrappers it rejects with `TypeError: this.el.componentOnReady is not a function`, and `setupEmojiPicker` (`bds-text-editor.tsx` 978 to 982) does `void element.setFocus()`, so the failure is silent. Effects: (2) `setFocus()` never moves focus into the picker; (3) because focus never enters the picker, `Esc` reaches the popover's own handler, which restores focus to the Emoji button instead of the text; (1) the popover itself opens fine (phase A inspected the wrong one of the editor's three `bds-popover` elements), so keyboard activation works but focus does not transfer. Unit specs cannot catch it because `newSpecPage` provides `componentOnReady`. Proof: defining `HTMLElement.prototype.componentOnReady` before opening the tool fixed all three in React and Vue, and a minimal page that loads the lazy loader build behaves like raw. Impact: React, Vue and `dist/components` consumers get a popover that opens with no focus transfer (keyboard and screen-reader users must Tab to the search field).
Candidate fixes: (1, recommended) an internal ready helper in the picker that awaits `componentOnReady()` when it is a function and otherwise polls `requestAnimationFrame` until the element has the `hydrated` class, within a bounded frame budget, replacing all six calls; plus a defensive `.catch` on `void element.setFocus()` in `setupEmojiPicker`; (2) drop the waits and retry on the input with a bounded rAF loop; (3) emit `componentOnReady` in the custom-elements build (every component, every consumer; not investigated). Proof needed: specs with `componentOnReady` stubbed `undefined` and present, no unhandled rejection from a failed `setFocus`, `Esc` from the search field returning to the text; browser checks in React and Vue via the pack apps (`Alt+F10` then `Enter` or `Space` focuses the search field, `Esc` returns to the text, standalone `setFocus()`, the Retry path). A guideline note is also worth adding: lazy-only APIs such as `componentOnReady` must not be used in component code.

### Task 36: Retry does not recover from a failed emoji data import

**Status:** closed, not reproducible (investigation 2026-12-03, no code change). Retry recovered every time the chunk was unblocked: Chromium, WebKit and Firefox (Playwright 1.64.1); the raw playground (dev and production lazy builds), the custom-elements build, Vite dev and build, and the real React and Vue example apps; failure modes abort, HTTP 500, HTTP 404 and a 200 with `text/plain`. The loader already clears a rejected entry (`cache.delete` since `71321ff6`) and Retry calls `import()` again. The phase A and T35 re-check observation had two causes: `playwright-cli requests` listed only the failed requests and not the retry, and the apps mount two pickers (a standalone one and the editor's), so only the picker whose Retry was clicked recovers. Two real cases do exist but neither applies to a plain network failure: (1) Chromium keeps a failed response in its HTTP cache when the server sends `Cache-Control: public, max-age=N` on the error (a CDN or static host can do this), and a retry then never reaches the server; (2) WebKit caches a failed module in its module map when a module statically imports the failed URL, which is not the case for the emoji chunk (a leaf). Decision: leave the code as it is and add one sentence to the editor and picker docs in the T15 polish: if the emoji data fails to load, Retry requests it again, and a page reload recovers if a cached error response persists. Candidate fixes rejected for now: a cache-busting query on the retry import (it needs a non-static specifier, which defeats Stencil chunking and consumer bundlers, and it was not tried in Stencil), fetching JSON instead of importing a module (asset-path plumbing, no tree-shaking), and an auto-retry. The note about WebKit not recovering in T5 and T9 does not reproduce with Playwright WebKit; Safari.app stays on the manual checklist. Previous status text: pending (investigate). Found by the T35 re-check. Route the English emoji chunk to a 500, open the picker, remove the route and press Retry: Retry is focused but makes no new request and the picker stays in the error state, in Chromium, WebKit and Firefox, in both example apps. A fresh `import()` of the same URL rejects with no network entry, which points to the browser's module-map caching of a failed dynamic import. T6 and T9 recorded a Chromium recovery on the raw playground, so first reproduce on the raw page (lazy loader build) to see whether the wrapper build is involved. Then decide between a cache-busting retry (for example appending a query string to the import) and documenting "reload to recover".

### Task 37: Vue refs do not expose Stencil methods

**Status:** pending (docs). Found by the T35 re-check. A `ref` on `BdsPopover` or `BdsEmojiPicker` in Vue gives the wrapper's component instance, so `ref.value.setFocus()` and `ref.value.openPopover()` throw "is not a function"; the consumer path is `ref.value.$el.setFocus()` or a query selector. The docs show no Vue method calls today. Add a callout to the editor MDX in the T15 polish pass unless the user wants a wrapper change.

### Task 38: Focus after the link popover is closed by `disabled` or a `toolbar` change

**Status:** done (commits ff1fa16a fix and e14b2821 specs, 53 new tests). Decision (user, 2026-12-03): option 2. When `link` or `emoji` is dropped from `toolbar` and the focus is inside that tool's popover, the editor is refocused (once, after two frames, only while editable); focus elsewhere is not stolen. `disabled` and `readOnly` keep the browser's behaviour (focus drops to `body`, as for a native input), because a disabled editor cannot hold focus. The browser check is part of the T16 pass. Not gated on the popover being open: a hidden popover cannot hold focus, so the case is unreachable in a browser. mock-doc hangs when the picker is removed while `bds-emoji-picker` is unregistered (also on `HEAD`), so the specs register it. Previous status text: pending (decision). Found by the T35 re-check. When the editor becomes disabled, or `link` is dropped from `toolbar`, while the link popover is open (T31, FM-TE-58), focus falls to `body` because the focused link field is removed. Decide whether focus should move to the editor (when it stays editable) or stay as it is.

### Task 39: Firefox inserts a field twice on keyboard Enter in the Fields menu

**Status:** fixed in the working tree (not yet committed; specs in progress). The `bds-toolbar.tsx` change adds a private `activateFocusedItem()` that clicks `document.activeElement` only when `this.resolveItems().includes(active)`. Verified with real key presses in Chromium, WebKit and Firefox: a standalone `bds-toolbar` with a plain `bds-dropdown` gives one `bdsChange` per Enter, the editor's Fields menu inserts one chip on Enter and on a mouse click, Enter and Space still activate a toolbar button, and arrows are unchanged; the control run with the old code gave two chips in Firefox only. Toolbar and editor specs pass (33 suites, 1,701 tests). Original analysis: root cause found 2026-12-03, fix proposed and not applied. A keydown on Enter fires two handlers: `bds-list-menu` clicks the item (correct, one `bdsChange`), and `bds-toolbar`'s `onActivate: () => document.activeElement.click()` clicks `document.activeElement` without checking that it is one of its own items. Firefox keeps focus on the list item until the popover hides, a few milliseconds later, so the toolbar clicks the item again (two clicks 4 ms apart, two chips); Chromium and WebKit have already moved focus to `body`, so the extra click is harmless. A mouse click never reaches `onActivate`. A standalone `bds-toolbar` with a plain `bds-dropdown` shows it too (`bdsChange` x2 in Firefox), so any consumer with a dropdown inside a toolbar is affected. Proposed fix in `bds-toolbar.tsx`: click `document.activeElement` only when `this.resolveItems().includes(active)` (verified temporarily: one insertion in all three browsers, toolbar specs green, then reverted). The same pattern is in `bds-button-group.tsx` line 128 (not affected today, items are buttons only; follow-up draft §10). Specs needed: a keydown on a non-item inside the toolbar does not click, a toolbar item still clicks, and a focus-pinning stub for the dropdown case (mock-doc cannot reproduce Firefox's late blur). Previous status text: pending (investigate, blocking). (investigate, blocking). Found by T16 phase B. In Firefox, pressing Enter on a Fields menu item inserts two chips; a mouse click inserts one, and Chromium and WebKit insert one for both. Likely a duplicated `bdsChange` or an Enter keydown plus click from the list item or `bds-dropdown`; check whether it is the editor's `handleFieldSelect` or the shared dropdown and list-menu (then it goes to the follow-up draft too).

### Task 40: Firefox makes the picker's scroll area a Tab stop

**Status:** fixed in the working tree (not yet committed): `tabindex="-1"` on the scroller in `bds-emoji-picker.tsx` `renderGrid`. Verified in Firefox, Chromium and WebKit with real key presses: Tab goes straight to the first cell, arrows scroll the focused cell into view (`scrollTop` 0 to 324 after 12 ArrowDowns), the wheel scrolls, Space and Enter each insert one emoji and return focus to the editor. Specs needed: the scroller has `tabindex="-1"` and nothing but the roving grid cell is tabbable in the picker. Previous status text: pending (fix, blocking for the picker's keyboard path). (fix, blocking for the picker's keyboard path). Found by T16 phase B. In Firefox the grid scroller (`.bds-emoji-picker__scroll`, `overflow:auto`) is keyboard-focusable: Tab from the search field lands on it, and arrows, Enter and Space do nothing there, so the grid cannot be reached or used from the keyboard. Chromium and WebKit are unaffected. Proposed fix: `tabindex="-1"` on the scroller, with a spec and a Firefox check.

### Task 41: Caret after `Esc` from the picker, and spacing between two links

**Status:** closed, no defect (2026-12-03). (1) The saved caret is restored exactly: `Esc` calls `focusEditorLater()` then ProseMirror's `view.focus()`, which re-applies its own selection, and four ways of placing the caret (Home, ArrowLeft, Meta+ArrowLeft, a mouse click) gave caret-after equal to caret-before in all three browsers. The T16 difference came from the test: on macOS Playwright's Chromium moves the caret to offset 0 on `Home`, while Firefox and WebKit do not move it. (2) No space between two inserted links is the v1 behaviour (plain text insertion with `replaceSelection`, byte-identical helper), so it is by design. Previous status text: pending (check). (check). (1) After `Esc` from the picker's search field, Chromium restored the caret at offset 0 while WebKit and Firefox restored it at the end; check what the saved caret was when the popover opened. (2) A second link inserted right after the first has no separating space ("...xhttps://..."); confirm whether it matches the v1 behaviour on the base before treating it as a defect.

### Task 42: The first mouse open of the picker after page load often leaves focus on the Emoji button

**Status:** closed 2026-12-03, no code change (decision, user: do nothing). Recorded in the follow-up draft as §16 (a delayed first focus, with options A and B as possible improvements). In 288 cold runs (production and dev builds, with and without the T35 behaviour, Chromium, WebKit and Firefox, two pages) focus always ended in the search field, `focus()` ran once and took, and the popover was already open and visible at that moment; extra stress (4x and 20x CPU throttle, 6 parallel processes, a 400 ms network delay) only delayed it. On first open the picker loads a waterfall of lazy chunks and the emoji data (about 200 KB) before it renders the search field, so focus stays on the Emoji button for about 50 to 300 ms locally (70 to 150 ms click to focus on a fast machine) and for seconds on a slow link; a check at a fixed delay of 100 to 200 ms reports "focus on the button". Nothing steals focus back (`bds-popover` restores it only on `Esc` or the header close). Pre-existing: T35 is behaviourally identical. Options: (A, investigator's recommendation) move focus into the picker host at once (`tabindex="-1"` on the host and `host.focus()` in `setupEmojiPicker`), then `setFocus` upgrades to the search field only if focus is still on the trigger or the host; (B) prefetch the data on `pointerenter` or `focusin` of the Emoji button; (C) rejected: waiting for the popover (it is already visible); (D) focus-on-open in `bds-popover` (follow-up draft). Original report:  Found by the T39/T40 investigation (2026-12-03), not caused by that change. In Chromium, the first mouse open after page load failed to focus the picker's search field in 4 of 6 cold runs (and with the T40 change stashed, 4 of 5); a fresh WebKit page failed in some runs; later opens on the same page, keyboard opens and Firefox were fine. The picker is loaded and the popover is open, so it looks like a timing race between the trigger click, the popover becoming visible and `setupEmojiPicker`'s one-shot `focusEmojiPicker` (focus before the popover is visible, or the `whenComponentReady` wait from T35 changing the timing). Measured on the dev build, so check a production build too. Related to T35 and T9 ("focus lands in the search field on open").

## Wrap-up checklist

Open items before the plan can be marked `done` and the PR opened (2026-12-03). The PR draft is `.claude/pr-description.md` (the v1 text is kept in `.claude/pr-description-EOA-18739.md`); its TODO lines need the outcomes below.

1. T39: `bds-toolbar` fix applied in the tree (verify it, then specs and commit). T40: `tabindex="-1"` fix in the tree (specs and commit). T42: investigation running; decide fix or follow-up draft.
2. T36: head-to-head QA of the two Retry protocols, with a Firefox re-check (D4); then fix the Retry sentence in the docs if needed.
3. T15 polish: Storybook verification of the applied edits (Load errors text, Show code of Default, WithFields and CounterAndLimit, the Plain column in States, the labels table, Properties panels, anchors, the Vue snippet in a consumer app); the T38 line; the IME sentence (dead keys and mobile keyboards verified, Asian input methods not tested); drop or verify the toolbar `Home` and `End` claim; then one docs commit.
4. Not run in T16: the readonly chip scenario, the caret after a chip at a line end in Firefox, picker-state contrast, toolbar `Home` and `End` with wrapping.
5. Push the branch (the pre-push hook runs the full suite; repair recipe if `node_modules` breaks: `rm -rf node_modules/.pnpm/node_modules && pnpm install --frozen-lockfile --force`).
6. Review aids: ADRs 0020 to 0023 and 0025 still Proposed; a `stencil-best-practices.md` note that lazy-only APIs (`componentOnReady`) must not be used in component code (follow-up draft §13); a knowledge pass (`sync-knowledge`) to promote the per-subagent notes.
7. Close the plan: status `done` (or the follow-ups re-scoped, which they are: T27, T29, T30, T33, T34 live in `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md`), update `ai-work/plans/INDEX.md`, and stash the four scratch example files (`examples/react-testapp/src/App.tsx`, `examples/vue-testapp/src/App.vue` and the two `shorten.ts`).
8. Manual test plan: `ai-work/qa/test-plans/EOA-21589-bds-text-editor-v2-test-plan.md` (30 cases, web component only: P1 about 55 minutes per browser, P2 about 25 to 30 minutes in Chromium; user-only cases TC-14, TC-26, TC-27 and the Windows part of TC-30). Each case has an anchor in `packages/boreal-web-components/src/index.html` (`#tc-NN`, with an index at the top of the page; the page is never committed). Build from the working tree, since T39 and T40 may be uncommitted when it is run.

**T36 outcome (2026-12-03, QA head-to-head).** The earlier investigation's recovery result did not reproduce. In 40 runs per browser (7 failure injections, 2 removal methods, mouse and Enter, standalone and editor picker, probe first and last), Retry never recovered in Chromium, WebKit or Firefox: `loading` then `error` within about 36 ms, no new request for the chunk, and a native `import()` of the same URL rejected with no request. `?x=1` and the Spanish chunk load. A page reload is the only recovery found. Server headers (`Cache-Control` on the error, `Last-Modified`, Stencil's `no-cache`) made no difference, so the investigation's HTTP-cache and static-dependency explanations do not apply. The loader is correct (it clears the rejected entry and calls `import()` again); the browser keeps the failed module request. Docs wording proposed: "If the emoji fail to load, an alert shows the `loadError` text and a Retry button. Retry does not recover within the same page, because the browser keeps the failed request, so reload the page to load them." Code options: (a) none, document it (QA recommendation); (b) a fetch-based JSON loader that bypasses the module map (needs asset-path plumbing for the lazy and custom-elements builds); (c) a cache-busting dynamic specifier (defeats Stencil and bundler chunking). Retry is therefore a control that does not work after a network failure; decide whether to keep it (documented), relabel it, or take (b) in a follow-up.

**T36 decision (user, 2026-12-03): option 1.** Keep the Retry button as it is and document that it does not recover within the same page (reload the page). A fetch-based JSON loader that bypasses the module map is logged as follow-up draft §17.

**Status 2026-12-03 (after f3244b6a).** All v2 tasks are done or moved: T39, T40 and the docs polish are committed; T36 and T42 are closed with a decision; T27, T29, T30, T33 and T34 moved to the follow-up draft (§8 to §17 hold the later findings). Open before the PR: the manual test plan run (EOA-22218 holds the plan; the user runs the P1 and P2 sets and TC-14, TC-26, TC-27 and the Windows part of TC-30), the push, ADR review, the `componentOnReady` guideline note, the knowledge pass, `INDEX.md`, and stashing the four scratch example files. One note for the scratch files: `examples/vue-testapp/src/App.vue` calls `pickerPopover.value?.openPopover()` and `pickerElement.value?.setFocus()` directly on the template refs; they must use `.value.$el` (as the docs say).

## Closure (2026-12-03)

The plan is closed: every task is done, closed with a decision, dropped, deferred or moved to the local follow-up draft `ai-work/tickets/TBD-bds-text-editor-shared-component-followups.md` (§1 to §18; no Jira ticket yet, the ID goes into the draft when one exists). Confirmed by the user: T18 dropped and T19 deferred (2026-12-02); T27, T29, T30, T33 and T34 moved, T36 and T42 closed, and the test plan added to EOA-22218 (2026-12-03). Pushed to `origin` (`f3244b6a`); pull request 227 targets `develop`. Not part of this plan and still open: the manual test run on EOA-22218, the review of ADRs 0020 to 0023 (accepted on 2026-12-04 after a check against the code; 0025 was already accepted), the `componentOnReady` guideline note (follow-up draft §13), a `sync-knowledge` pass, and stashing the four scratch example files.
