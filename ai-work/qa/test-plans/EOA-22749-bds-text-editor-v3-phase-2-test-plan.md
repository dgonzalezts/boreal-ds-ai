# Test plan: `bds-text-editor` v3 phase 2, `html` format (EOA-22749)

Created: 2026-12-17. Plan: `ai-work/plans/EOA-22749-bds-text-editor-v3-phase-2.md`. Predecessors, not repeated: `ai-work/qa/test-plans/EOA-22368-bds-text-editor-v3-phase-1-test-plan.md`, `EOA-21589-bds-text-editor-v2-test-plan.md`, `EOA-18739-bds-text-editor-test-plan.md`. Failure modes: `ai-work/testing/failure-modes/bds-text-editor.md`, rows FM-TE-65 to FM-TE-106 (html rows mapped below).

Playground: `packages/boreal-web-components/src/index.html` (dev only, never committed). Open the dev server root with an anchor, for example `http://localhost:<port>/#tc-10`. Start the server with `fnm use` and `pnpm dev:components` from the repo root, and restart it after any change to `index.html`.

This plan covers what unit tests cannot prove: real keys, focus, real rendering, screen readers, forced colours, and browser differences. It is a form for the QA contact: no result is recorded in it.

---

## Scope

**In:** the `html` format loading (lazy chunk, failure, reload), paste, drop and chip drag, cleaning (including tables), every html tool by mouse, shortcut and keyboard (marks, Format, alignment, horizontal line, Font, Size, colors, Source, emoji), Mixed values across blocks, fields as chips inside rich content, the `bds-color-controls` and `bds-color-format` parts without alpha, narrow toolbars, themes, forced colors, and the same flows through the React and Vue wrappers.

**Out, and why:**

- Logic that unit specs already prove: cleaner allow-list and style values, schema, parse and serialize, the table flattener, counter, toolbar snapshot.
- The Emoji picker internals, the link flow and the Fields menu beyond what the toolbar touches (earlier plans).
- Render counts: they need a temporary `console.count('render')` in the source.
- Asian input methods, iOS and mobile browsers: no claim and no test path.
- Floor browsers (Chrome and Edge 79, Firefox 67, Safari 14): not verifiable here; marked "not verified" unless the user runs them.
- Real Office and spreadsheet clipboards, Safari.app: not run in this environment; TC-03 step 4 asks the user to try a spreadsheet.
- Chromatic, mutation testing, bundle size, Storybook docs review.

## Time budget

Estimates at the phase 1 rate (about 2.8 minutes per case), not measured:

- P1 set (24 cases): about 70 minutes per browser (Chromium, Firefox, WebKit).
- P2 set (6 cases): about 20 minutes, Chromium only.
- User runs: about 45 minutes per screen reader (VoiceOver, NVDA), and the forced colors check on Windows High Contrast in TC-26.

---

## Environment

- **Build:** the working tree, through `pnpm dev:components` (playground).
- **Browsers:** latest Chromium, Firefox and WebKit (Playwright). Real Safari.app is a separate run by the user. Record the version of each browser.
- **Keys:** real key presses only. Mod is Cmd on macOS and Ctrl elsewhere. In Firefox and Safari on macOS, Tab skips buttons unless full keyboard access is on; use Option+Tab or turn that setting on, and record which.
- **Console:** open DevTools with the console for every case. Expected load-time entries are the 404s for the `/x` payload image and `favicon.ico`, and one warning that `underline` is ignored in the whatsapp editor (TC-05). Any other error is a defect.
- **Themes:** TC-25 sets `data-theme` on `body` to connect, engage, protect and proximus.
- **Reload:** reload the page before each case group unless the case says otherwise.

---

## Pass and fail rules

- **P1 fail in any browser** blocks the release. Record a defect with the browser, the steps and the observed value.
- **P2 fail** is recorded and triaged. It blocks only if the PR lists the case as a release gate.
- **User only** (TC-26 step 2 and the VoiceOver and NVDA checklist): the user records the result.
- **Record steps** (marked "Expected (record)") note a known behavior; write down what you see, it is not a failure by itself.
- **N-A:** use only when the browser or OS takes the key or device before the editor. Write the reason.

---

## Focus checks (from the task, WCAG 2.2 and APG)

| Check | Case |
| --- | --- |
| Escape from the Format menu returns focus to its trigger | TC-07 step 1 |
| Escape from the Font menu returns focus to its trigger | TC-07 step 3 |
| Choosing a Format item returns focus to the editor | TC-06 step 4 |
| Choosing a Font item returns focus to the editor | TC-07 step 4 |
| Choosing an emoji returns focus to the editor and closes the picker | TC-21 step 1 |
| Arrow keys in the Format menu skip the separator | TC-07 step 2 |
| Colour popover takes focus on open; Tab moves through its swatches (SC 2.4.3) | TC-12 step 1, TC-13 step 2 |
| Emoji picker takes focus on open; Tab moves into it | TC-21 step 2 |
| Colour popover Escape closes and keeps the selection | TC-13 step 1 |
| Emoji popover Escape lands in the editor body (known APG gap, record only) | TC-21 step 3 |

---

## Cases

### TC-01: Load and switch format

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-01`
- **Playground:** section `tc-01`; editors `tc-01-fixture`, `tc-01-switch`
- **Preconditions:** dev server running; console open.
1. Load the page and read the text of `tc-01-fixture`. Expected: the fixture text ("Spring offers for", "Our new plans") is shown.
2. Read the console. Expected: no error.
3. In `tc-01-switch` press text. Expected: one editor; no Bold button.
4. Press whatsapp. Expected: one editor; Bold present.
5. Press html. Expected: one editor; Bold and Format present.
6. Press text, then html, with the value `Hello *world* and {{1}}` and read the readout. Expected (record): `*world*` stays literal; `{{1}}` stays a token.

### TC-02: Pending, failed and reloaded load, toolbar disabled

- **Priority:** P1 · **Type:** Functional (loading) and error handling · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-02`
- **Playground:** section `tc-02`; editors `tc-02-load`, `tc-02-tools`
- **Preconditions:** a route on the DOMPurify chunk `purify.es`; load with `waitUntil: commit`.
1. Hold the request `purify.es-<hash>.js` for 2 s (Network tab, Slow 3G or a route), reload and read `tc-02-load`. Expected: not mounted (no editable area, no raw markup shown).
2. Release the request. Expected: the editor becomes editable and shows its text.
3. Block the request (right-click, Block request URL) and reload. Expected: `tc-02-load` is read-only (`contenteditable=false`); the raw value is shown as text; one `[BorealDS TextEditor]` warning per html editor.
4. Press text, then html, with the request available. Expected: the editor is editable.
5. Remove the block and reload. Expected: the editor is editable.
6. With the request blocked (state of step 3), press "Read toolbar" and read every tool and the Source button of `tc-02-tools`, then click Insert field. Expected: each is disabled and exposes `aria-disabled`; the value is shown as read-only text; no menu opens.

### TC-03: Paste cleaning, limit and tables

- **Priority:** P1 · **Type:** Functional and limits · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-03`
- **Playground:** section `tc-03`; editors `tc-03-editor`, `tc-03-tables`
- **Preconditions:** `format="html"`, empty editor.
1. In `tc-03-editor` (empty, limit 200) select the dashed block `tc-03-source`, copy it (Cmd or Ctrl + C) and paste it. Expected: `strong` and `em` kept (Firefox: use a real clipboard).
2. Read the readout. Expected: no `table`, `img` or `script`; the cell text is kept as paragraph text.
3. Empty the editor, select the 260 characters of `tc-03-long`, copy them and paste. Expected: the visible length is 200.
4. Read the `live` part of the readout. Expected: "Character limit reached" is announced.
5. Select the whole dashed block `tc-03-tables-source`, copy it and paste it into `tc-03-tables`. Expected: the readout shows `<p>cell A cell B</p><p>row2 A row2 B</p>` for the first table (a space between cells, one paragraph per row), never `cell Acell B`; the page counters read `__s52=2` and stay there after every paste.

### TC-04: Drop and chip drag

- **Priority:** P1 · **Type:** Functional and limits · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual (a real pointer drag for the external drag) · **Anchor:** `index.html#tc-04`
- **Playground:** section `tc-04`; editors `tc-04-main`, `tc-04-limit`
- **Preconditions:** scenario loaded; first editor holds a "First name" chip in the heading; a second editor has limit 20.
1. In `tc-04-main` drag the "First name" chip with the mouse from the heading into the paragraph, then to the end of the paragraph. Expected: it stays a chip each time (never the text `{{1}}` in the editor); the readout still holds one `{{1}}`, moved with the drag.
2. Select the whole dashed block `tc-04-source` (drag over it from its first word to its last), press on the selection, hold half a second and drag it into `tc-04-main`. Expected: no `script`, `table` or `letter-spacing` in the readout; the two cells appear as text; the red text is `color:#ff0000`; `{{1}}` becomes a chip and `{{9}}` stays text.
3. In `tc-04-limit` (limit 20) select the line `tc-04-long` and drag it in. Expected: only the characters that fit are inserted; the counter reads 20/20; "Character limit reached" is announced.
4. Drag the long line in again. Expected: nothing is inserted; the message is announced again; the readout is unchanged.
5. Select a paragraph with a chip in `tc-04-main`, copy it (Cmd or Ctrl + C) and paste it; then paste the same copy in `tc-04-plain`. Expected: the chip comes back as a chip; the text field reads `{{1}}`.
- **Notes:** the external drag needs a real pointer drag; synthetic events do not start it.

### TC-05: Mark buttons and shortcuts

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-05`
- **Playground:** section `tc-05`; editors `tc-05-marks-html`, `tc-05-whatsapp`, `tc-05-marks`
- **Preconditions:** selection on each word in turn.
1. In `tc-05-marks-html` select "one" and press Bold. Expected: `<strong>one</strong>`; Bold `aria-pressed="true"` on "one".
2. Repeat for Italic (`em`), Underline (`u`), Strikethrough (`s`) and Code (`code`), one word each. Expected: each element is written; the pressed state follows the cursor.
3. Select "two" and press Mod+I. Expected: `<em>two</em>`.
4. Select "one" and press Mod+B. Expected: `<strong>one</strong>`.
5. Reload with the console open and look at `tc-05-whatsapp` (whatsapp with underline in the toolbar). Expected: one warning naming underline and whatsapp.
6. Look for an Underline button in `tc-05-whatsapp`. Expected: none.

### TC-06: Format menu

- **Priority:** P1 · **Type:** Functional and focus · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-06`
- **Playground:** section `tc-06`; editors `tc-06-editor`
1. Click in `tc-06-editor` and open Format. Expected: items Paragraph, Heading 1, Heading 2, Heading 3, separator, Clear formatting (in that order).
2. Choose Heading 2. Expected: `<h2>` in the value.
3. Read the trigger. Expected: "Format: Heading 2".
4. Read focus. Expected: inside the editor.
5. Select "bold underlined" and choose Clear formatting. Expected: no `strong` or `u` on that text.
6. Check the field `{{1}}` and the paragraph. Expected: both kept.

### TC-07: Menu keyboard and focus

- **Priority:** P1 · **Type:** Focus (APG) and keyboard · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-07`
- **Playground:** section `tc-07`
1. In `tc-06-editor` open Format and press Escape. Expected: focus on the Format trigger.
2. In `tc-06-editor` open Format and press ArrowDown six times, reading the focus line each time. Expected: no separator receives focus.
3. In `tc-10-editor` open Font and press Escape. Expected: focus on the Font trigger.
4. In `tc-10-editor` open Font and choose Tahoma. Expected: focus inside the editor.

### TC-08: Alignment

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-08`
- **Playground:** section `tc-08`; editors `tc-08-editor`
1. In `tc-08-editor` select both paragraphs and press Align center. Expected: `text-align: center` on both; the button is pressed.
2. Centre a word, then press Align left on it. Expected: no `text-align` on that paragraph.

### TC-09: Horizontal line

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-09`
- **Playground:** section `tc-09`; editors `tc-09-editor`
1. Put the cursor in "First paragraph" of `tc-09-editor` and press Horizontal line. Expected: `<hr>` after it.
2. Type "XYZ". Expected: `XYZ` in a paragraph below the rule.

### TC-10: Font and size

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-10`
- **Playground:** section `tc-10`; editors `tc-10-editor`
1. In `tc-10-editor` select "Hello", choose Georgia in Font, then 24px in Size. Expected: `font-family:Georgia,serif` and `font-size:24px` spans, one span per style, round-tripping.

### TC-11: Mixed values

- **Priority:** P2 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-11`
- **Playground:** section `tc-11`; editors `tc-11-blocks`, `tc-11-paragraphs`, `tc-11-georgia`, `tc-11-chip`
1. In `tc-10-editor` select from "Hello" to "world" (styled and plain text). Expected: the Font trigger label reads "Font: Mixed"; no entry is selected.
2. In `tc-11-blocks` put the cursor in the heading, then in the paragraph. Expected: Format "Heading 1", Font "Inter", Size "28px" in the heading; "Paragraph", "Inter", "14px" in the paragraph.
3. Select all in `tc-11-blocks`. Expected: the Format and Size triggers are visibly empty with no entry selected, and their accessible names read "Format: Mixed" and "Size: Mixed"; Font reads "Inter"; Text color and Background color show no color.
4. Select all in `tc-11-paragraphs` (two paragraphs). Expected: nothing reads Mixed.
5. Select all in `tc-11-georgia` (the heading has a Georgia font, the paragraph does not). Expected: the Font trigger is empty and its accessible name reads "Font: Mixed".
6. In `tc-11-chip` select only the coloured chip. Expected: the colour bar and the Font and Size triggers show the chip's style (a chip with no mark reads the paragraph defaults).

### TC-12: Colour apply and remove

- **Priority:** P1 · **Type:** Functional and focus · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-12`
- **Playground:** section `tc-12`; editors `tc-12-editor`
1. In `tc-12-editor` select "coloured" and open Text color. Expected: focus inside the popover.
2. Pick the #2980b9 swatch. Expected: `color:#2980b9` (lowercase six-digit hex); no `rgba(`.
3. Select "this red word", open Text color and press Remove color. Expected: no colour span on it.
4. Select "this highlighted word", open Background color and pick #3498db. Expected: `background-color:#3498db`.

### TC-13: Colour popover keyboard

- **Priority:** P1 · **Type:** Focus (SC 2.4.3) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-13`
- **Playground:** section `tc-13`
1. In `tc-12-editor` select "coloured", open Text color and press Escape. Expected: the popover is closed; the selection is still "coloured"; the focus landing is recorded (editor body in all engines).
2. Open Text color (focus starts in the popover) and press Tab. Expected: the next focus is a swatch inside the popover.

### TC-14: Colour parts and legacy values

- **Priority:** P2 · **Type:** Functional and data · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-14`
- **Playground:** section `tc-14`; editors `tc-14-legacy`, `tc-14-cases`
1. Inspect the second pair of controls (`hide-alpha`). Expected: no opacity slider or input.
2. Inspect the first pair (default props) and the full picker. Expected: opacity present.
3. Read the second pair's heading. Expected: "Colores sugeridos" shown.
4. Read the readout of `tc-14-legacy`. Expected: the value contains `#ddd` as loaded.
5. Click in `tc-14-legacy` and type one character. Expected: the value has `#dddddd`.

### TC-15: Source basics

- **Priority:** P1 · **Type:** Functional and events · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-15`
- **Playground:** section `tc-15`; editors `tc-15-editor`
1. In `tc-15-editor` press Source (the last button). Expected: `aria-pressed="true"`; the text area holds `<strong>bold</strong>`; Bold is disabled.
2. Press Source again with no edit. Expected: no `bdsInput` or `valueChange` across the open and the close (the count line stays empty).

### TC-16: Source edit and security

- **Priority:** P1 · **Type:** Events and security · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-16`
- **Playground:** section `tc-16`; editors `tc-16-editor`, `tc-16-limit`
1. In `tc-16-editor` open Source and change `<strong>` to `<em>` in the text area. Expected: zero events while typing (the count line stays empty).
2. Press Source. Expected: the value has `<em>`; exactly one `bdsInput`.
3. Open Source, type `<script>…</script><table><tr><td>cell</td></tr></table>` (the script body is yours to choose; use `window.__tc16 = 1`) and return. Expected: no `script` in the value; "cell" kept as text.

### TC-17: Source and disabled

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-17`
- **Playground:** section `tc-17`; editors `tc-17-editor`
1. In `tc-17-editor` open Source and press Disable. Expected: Source closed (`aria-pressed` not true); the value is unchanged.

### TC-18: Chips in html

- **Priority:** P1 · **Type:** Functional and data (FM-TE-67) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-18`
- **Playground:** section `tc-18`; editors `tc-18-main`, `tc-18-limit`
1. In `tc-18-main` put the cursor at the end of "Hello", open Insert field and choose First name. Expected: a chip inside `<h1>`; the value is `<h1>…{{1}}</h1>`.
2. Press "Set bold against a chip" (value `<p><strong>a</strong>{{1}} tail</p>`) and read the value, then press "Reload from value". Expected: the value is unchanged after the reload.

### TC-19: Chip tokens and literals

- **Priority:** P1 · **Type:** Data (FM-TE-65) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-19`
- **Playground:** section `tc-19`; editors `tc-19-tricky`, `tc-19-literal`
1. Read the value of `tc-19-tricky`. Expected: `title='{{1}}'` and `font-family: {{1}}` kept; `{{<b>1</b>}}` is not a chip, and the one real token is.
2. In `tc-19-literal` (html format) press "Set value" (`<p>*hi* literal</p>`). Expected: the text shows `*hi*`; no `strong`.

### TC-20: Emoji at the limit

- **Priority:** P1 · **Type:** Limits and a11y (FM-TE-78) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-20`
- **Playground:** section `tc-20`; editors `tc-20-limit`
- **Preconditions:** type 2 characters to reach 10/10.
1. In `tc-20-limit` type 2 characters to reach 10/10, then press "Read toolbar" and read the Insert emoji button. Expected: `aria-disabled="true"`, not native `disabled`, `tabindex 0`.
2. Click Insert emoji. Expected: no picker opens.
- **Known (FM-TE-84):** the host is expected to carry `aria-expanded` and `aria-haspopup` while the inner button has neither; record what you see.

### TC-21: Emoji picker focus

- **Priority:** P1 · **Type:** Focus (known APG gap) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-21`
- **Playground:** section `tc-21`; editors `tc-21-html`
1. In `tc-21-html` open Insert emoji and pick "grinning face". Expected: the emoji is in the value; the picker is closed; focus is in the editor.
2. Open Insert emoji and press Tab. Expected: focus inside the picker.
3. Press Escape. Expected (record): focus on the editor body (known dialog-default gap, not a failure).

### TC-22: Page CSS isolation

- **Priority:** P1 · **Type:** Styles · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-22`
- **Playground:** section `tc-22`; editors `tc-22-editor`
1. The page applies hostile rules to `tc-22-editor` (red h1 with an 11px size, a 40px h2 margin, an h3 with a 32px top margin, a thick red hr). Read the h1 line of the readout. Expected: 28px, not red.
2. Read the h2 line. Expected: 20px.
3. Read the h3 line. Expected: margin-top not 32px.
4. Read the hr line. Expected: border not red.

### TC-23: Chip sizes

- **Priority:** P2 · **Type:** Styles · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-23`
- **Playground:** section `tc-23`
1. Read the chip lines of the readout for `tc-22-editor` (four chips: 8px, 14px bold, 14px and 36px text). Expected: each chip's border radius is at least half its height.

### TC-24: Narrow toolbar

- **Priority:** P1 · **Type:** Layout · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-24`
- **Playground:** section `tc-24`; editors `tc-24-default`, `tc-24-all`
1. Read the first readout: the default toolbar of `tc-22-editor` at 448px (press "Width 448px" in TC-22 if you changed it). Expected: no overflow; three rows.
2. Press Width 300, 320 and 360 and read the readouts of `tc-24-default` and `tc-24-all`. Expected: the toolbar and container overflow values are `0` at each width.
3. At each width look at the row edges and Tab to the first and last toolbar buttons. Expected: no divider sits at the start or end of a row; no horizontal scrollbar; no button or focus ring clipped.

### TC-25: Themes contrast

- **Priority:** P1 · **Type:** Visual and contrast · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-25`
- **Playground:** section `tc-25`
1. Press connect, engage, protect and proximus in turn and read the paragraph colour on white in the readout. Expected: 4.5:1 or better in each theme.

### TC-26: Forced colours

- **Priority:** P1 · **Type:** Visual (forced colours) · **Browsers:** Chromium, Firefox, WebKit (emulation) · **Who:** Manual; the user for Windows High Contrast · **Anchor:** `index.html#tc-26`
- **Playground:** section `tc-26`
1. Emulate forced colours (DevTools, Rendering, Emulate CSS media feature forced-colors) and read the colour bar readout for `tc-12-editor`. Expected: visible (2px tall, non-zero width).
2. User: repeat in Windows High Contrast. Expected: bar and swatch visible; record otherwise.
3. With forced colours emulated, read the hr readout for `tc-22-editor`. Expected: visible.

### TC-27: Menus close when the editor is disabled

- **Priority:** P2 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-27`
- **Playground:** section `tc-27`; editors `tc-27-editor`
- **Preconditions:** editor with the Format, Font, Size and Insert field tools.
1. Open the Format menu of `tc-27-editor`, then set `editor.disabled = true` from the console (or press "Disable in 3 s" first and open the menu within 3 s). Expected: the list closes.
2. Set `editor.disabled = false` (or press Enable). Expected: the list does not reopen.
3. Repeat steps 1 and 2 for the Font, Size and Insert field lists. Expected: each closes on disable and does not reopen.

### TC-28: Observations

- **Priority:** P2 · **Type:** Observation (FM-TE-73, FM-TE-82), record only · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-28`
- **Playground:** section `tc-28`; editors `tc-28-editor`
1. Press "Set all bold", select all in `tc-28-editor` and type X. Expected (record): the result is `<p>X</p>` (plain).
2. Hover Bold for 0.9 s, then press Escape. Expected (record): the tooltip is still open (known gap).

### TC-29: Remove a tool, the value keeps the mark

- **Priority:** P2 · **Type:** Data (FM-TE-90) · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-29`
- **Playground:** section `tc-29`; editors `tc-29-editor`
1. Press "Set toolbar without bold" for `tc-29-editor`. Expected: no Bold button; `strong` still in the value.

### TC-30: Smoke: every scenario loads with no console error

- **Priority:** P1 · **Type:** Regression · **Browsers:** Chromium, Firefox, WebKit · **Who:** Manual · **Anchor:** `index.html#tc-30`
- **Playground:** section `tc-30`
1. Reload the page, read the console before any click, then scroll from the top to the bottom. Expected: no error (the known font warning in Firefox is ignored) and every section has its heading and its editors or buttons.


---

---

## Cases not mapped to a browser case

FM-TE-66 (WhatsApp marker syntax only), FM-TE-68 to FM-TE-72, FM-TE-74 to FM-TE-77 (WhatsApp, format, limit: unit specs), FM-TE-79 to FM-TE-81 (WhatsApp copy and triple-click), FM-TE-83 (unavailable button look, not html-specific), FM-TE-85 and FM-TE-86 (pack and equivalence), FM-TE-87 and FM-TE-88 (lazy load, covered by TC-02), FM-TE-91 to FM-TE-96 (unit specs named in the rows), FM-TE-97, FM-TE-98, FM-TE-60.

---

---

## Not covered by this plan

- Screen reader behaviour: user (checklist below).
- Real Safari.app (WebKit engine only here).
- Floor browsers: Chrome and Edge 79, Firefox 67, Safari 14.
- iOS Safari: no claim, no test path.
- Windows High Contrast: the plan uses browser emulation.

---

---

## VoiceOver and NVDA checklist (for the user to run)

Record each item as pass, fail, or not run, with the reader and version.

Setup: VoiceOver with Safari on macOS; NVDA with Chrome or Edge on Windows. Open the playground at `index.html#tc-06`, `#tc-12`, `#tc-15`, `#tc-18`, `#tc-21`.

VoiceOver (Safari, macOS):

1. Tab to the Format trigger (`#tc-06`). Expected: read as a menu button with the value "Format: Paragraph".
2. Press Enter. Expected: the items Paragraph, Heading 1, Heading 2, Heading 3, Clear formatting are read; the separator is not an item.
3. Press Escape. Expected: focus returns to the Format trigger.
4. Choose Heading 2. Expected: focus returns to the editor; the heading is read at level 2.
5. In `#tc-05`, Tab to Bold and press Space. Expected: announced as a toggle; pressed state read on a bold word and not on plain text.
6. In `#tc-03`, paste past the limit. Expected: "Character limit reached" announced once.
7. In `#tc-10` (Font), open Font. Expected: items read by name; the trigger reads the current value.
8. In `#tc-12`, open Text color. Expected: focus enters the panel; swatches read as "Color #2980b9" and similar; Escape returns focus (record where).
9. In `#tc-15`, press Source. Expected: announced as a toggle, pressed; the textarea is labelled and focused; returning reads the editor text.
10. In `#tc-18`, insert a field into the heading. Expected: the chip reads "Field: First name" inside the heading.
11. In `#tc-21`, pick an emoji. Expected: focus returns to the editor and the emoji is read.
12. In `#tc-20`, move to Insert emoji at the limit. Expected: announced as unavailable (aria-disabled) and reachable with the arrow keys.

NVDA (Windows, Chrome or Edge):

13. Repeat items 1 to 12 in browse and focus mode. Record any missing role or state (menu button, toggle, popover).
14. Record the aria-expanded state of the Format, Font and Size triggers and of the emoji and link buttons. FM-TE-84 predicts it is missing on the inner button.
15. Windows High Contrast (not emulation): `#tc-26` and `#tc-22`. Expected: colour bar, swatch, rule and focus ring visible.

---
