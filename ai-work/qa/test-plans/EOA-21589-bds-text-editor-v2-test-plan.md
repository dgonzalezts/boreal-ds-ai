# Test plan: `bds-text-editor` v2 and `bds-emoji-picker` (EOA-21589)

Created: 2026-12-03. Plan: `ai-work/plans/EOA-21589-bds-text-editor-v2.md` (T16 phases A to D). Predecessor: `ai-work/qa/test-plans/EOA-18739-bds-text-editor-test-plan.md` (v1, not repeated here).

Playground: `packages/boreal-web-components/src/index.html` (dev only, never committed). Open the dev server root with the anchor, for example `http://localhost:<port>/#tc-02`. The index at the top of the page links to every case.

This plan covers what unit tests cannot prove: real keys, focus, popovers, real rendering, browser differences, screen readers.

---

## Summary

- **30 cases:** 21 P1 (every browser) and 9 P2 (Chromium, once).
- **User only:** TC-14 (dead keys), TC-26 and TC-27 (VoiceOver and NVDA), and the Windows part of TC-30.
- **Time:** the P1 set takes about 55 minutes per browser. The P2 set takes about 25 to 30 minutes in Chromium.

| Group | Cases | P1 | P2 | User only |
| --- | --- | --- | --- | --- |
| Smoke | TC-01 | 1 | 0 | none |
| Editor | TC-02 to TC-14 | 10 | 3 | TC-14 |
| Picker | TC-15 to TC-23 | 6 | 3 | none |
| Toolbar and keyboard | TC-24, TC-25 | 2 | 0 | none |
| Accessibility | TC-26 to TC-28 | 2 | 1 | TC-26, TC-27 |
| Themes | TC-29 | 0 | 1 | none |
| Devices | TC-30 | 0 | 1 | Windows part |
| **Total** | **30** | **21** | **9** | **3 cases and one part** |

---

## Read first: fixes and known behaviour

Build from the working tree (or from the commit that contains the fixes below).

| Fix | State on 2026-12-03 | Cases | Before the fix | After the fix |
| --- | --- | --- | --- | --- |
| T39: Enter on a Fields menu item inserts the field twice in Firefox | Fixed in `bds-toolbar.tsx` (commit `23ab3429`) | TC-12 (Firefox) | The value reads `Hello {name}{name}` (fail) | One `{name}` (pass) |
| T40: the picker's scroll area is a Tab stop in Firefox | Fixed (`tabindex="-1"`, commit `b66f91c2`) | TC-15 (Firefox) | Tab stops on the scroll area; arrows and Enter do nothing (fail) | The first Tab goes to the first emoji cell (pass) |
| T36: Retry after a failed emoji download | Not fixed. In Chromium, WebKit and Firefox the browser keeps the failed request, so Retry does not recover in the same page; a reload does. The docs say so. | TC-20 | n/a | The picker stays in the error state after Retry; a reload loads it (expected, record it) |
| T42: the first mouse open after page load | Closed, no change. Focus reaches the search field once the lazy chunks and the data have loaded (about 50 to 300 ms locally). | TC-21 | n/a | The search field has focus within 2 seconds (pass) |

Committed fixes that these cases rely on (no action): T32 (TC-24), T38 (TC-07), T25 (TC-04, TC-18), T11 (TC-13, TC-25, TC-26, TC-28), T9 (TC-02 to TC-05).

Known issues that are not failures of this plan (record them, do not fail the case):

- Forced colours: the picker's focus ring and hover disappear (follow-up draft §8). TC-28 checks only the chip.
- The editor's border (1.2 to 1.3:1) and focus ring (about 1.8 to 2.0:1) are below WCAG 3:1 (follow-up draft §15). TC-29 records the ratio. It does not fail.
- Text-field and search-bar follow-ups (T29, T30, T33, T34) are out of scope. Their playground scenarios stay on the page but are not cases.

---

## Scope

**In:** keyboard and focus in the editor, toolbar and emoji picker; the Emoji tool end to end; the link flow with `linkTransform`; the Fields menu keyboard pick; picker grid and tab keyboard; popover behaviour; announcements (screen-reader subsection); forced colours; the four brand themes; dead keys and IME at the limit; device support (Flags).

**Out, and why:**

- Logic that unit specs already prove: search matching and accents, data loader states and cache, flag detection, label merging, ARIA roles and counts, link validation messages, `linkTransform` states without focus, `\r\n` normalisation.
- v1 cases (EOA-18739 plan). The toolbar visibility matrix is covered there and by the T32 specs.
- Asian input methods (CJK), iOS and mobile browsers: no claim and no test path.
- Chromatic (T18, dropped), mutation testing (T19, deferred), bundle size (T17, not a manual case).
- Picker and editor documentation review (T15 polish).

---

## Environment

- **Build:** the working tree. Start the playground with `fnm use` and `pnpm dev:components` from the repo root (or the port in use). Restart the server after any change to `index.html`; it does not hot-reload.
- **Browsers:** latest Chromium, Firefox and WebKit (Playwright). Real Safari.app is a separate run, marked "Safari.app" in the tables and done by the user. Record the version of each browser.
- **Keys:** use real key presses only. Focus rings in `:focus-visible` need a real `Tab`. In Firefox and Safari on macOS, `Tab` skips buttons unless full keyboard access is on. Use `Option+Tab` or turn that setting on, and record which you used.
- **Console:** open DevTools with the console for every case. Expected messages: the `Locale: bad` warning (only after pressing that button, TC-22); `bds-button` accessible-name warnings (known, out of scope, v1 T14). Any other error is a defect.
- **Two pickers on one page:** the playground has several pickers and editors. Use the scenario named in each case, not the first one on the page.

## Time budget

- The P1 set (21 cases) takes about 55 minutes per browser.
- The P2 set (9 cases, run once in Chromium) adds about 25 to 30 minutes.
- Run the P1 set in Chromium, Firefox and WebKit. Run the P2 set in the Chromium session so the page stays the same.

## Pass and fail rules

- **P1 fail in any browser** blocks the release. Record a defect with the browser, the steps and the observed value.
- **P2 fail** is recorded and triaged. It blocks only if the case is listed as a release gate in the PR.
- **User only** (TC-14, TC-26, TC-27, Windows part of TC-30): the tester cannot run these. The user records the result in the results table.
- **N-A:** use only when the browser or OS cannot perform the key or device (for example, the OS takes `Ctrl+Home`). Write the reason.

---

## Run order

Tick each case as you finish it. Run the P1 set first in each browser. Then run the P2 set in Chromium.

| Done | Order | ID | Case | Priority | Browsers | Who |
| --- | --- | --- | --- | --- | --- | --- |
| [ ] | 1 | TC-01 | Pickers load and render (smoke) | P1 | All three | Tester |
| [ ] | 2 | TC-02 | Emoji tool: mouse pick at the caret | P1 | All three | Tester |
| [ ] | 3 | TC-03 | Emoji tool: keyboard path | P1 | All three | Tester |
| [ ] | 4 | TC-04 | Escape from the picker returns to the text | P1 | All three | Tester |
| [ ] | 5 | TC-05 | Tab leaves the picker and closes it | P1 | All three | Tester |
| [ ] | 6 | TC-06 | Limit disables the Emoji tool | P1 | All three | Tester |
| [ ] | 7 | TC-07 | Tool removed while its popover has focus (T38) | P1 | All three | Tester |
| [ ] | 8 | TC-08 | Link: transform resolves | P1 | All three | Tester |
| [ ] | 9 | TC-09 | Link: transform rejects, "Insert as is" | P1 | All three | Tester |
| [ ] | 10 | TC-12 | Fields menu keyboard pick inserts one chip (T39) | P1 | All three | Tester |
| [ ] | 11 | TC-13 | Escape closes tool popovers first | P1 | All three | Tester |
| [ ] | 12 | TC-15 | Picker grid keyboard (T40) | P1 | All three | Tester |
| [ ] | 13 | TC-16 | Picker tabs: arrows, Home and End | P1 | All three | Tester |
| [ ] | 14 | TC-17 | Picker in a popover | P1 | All three | Tester |
| [ ] | 15 | TC-18 | Popover Escape and focus return | P1 | All three | Tester |
| [ ] | 16 | TC-19 | Picker width in a narrow box | P1 | All three | Tester |
| [ ] | 17 | TC-23 | Shared table CSS after bds-table loads | P1 | All three | Tester |
| [ ] | 18 | TC-24 | Toolbar is one Tab stop | P1 | All three | Tester |
| [ ] | 19 | TC-25 | Alt+F10 and the return path | P1 | All three | Tester |
| [ ] | 20 | TC-26 | Screen reader: editor announcements | P1 | VoiceOver, NVDA | User only |
| [ ] | 21 | TC-27 | Screen reader: picker grid and results | P1 | VoiceOver, NVDA | User only |
| [ ] | 22 | TC-10 | Link: transform never resolves (P2) | P2 | Chromium | Tester |
| [ ] | 23 | TC-11 | Link: result too long (P2) | P2 | Chromium | Tester |
| [ ] | 24 | TC-14 | Dead keys and IME at the limit (P2) | P2 | Chrome, Safari.app (macOS) | User only |
| [ ] | 25 | TC-20 | Error state, setFocus and Retry | P2 | Chromium | Tester |
| [ ] | 26 | TC-21 | First mouse open focus | P2 | Chromium | Tester |
| [ ] | 27 | TC-22 | Spanish picker and locale | P2 | Chromium | Tester |
| [ ] | 28 | TC-28 | Forced colours: chip border | P2 | Chromium | Tester |
| [ ] | 29 | TC-29 | Four brand themes | P2 | Chromium | Tester |
| [ ] | 30 | TC-30 | Flags: device support | P2 | Chromium; Windows device (user) | Tester and user |

Every case appears once.

## Results template

Copy this table into the test run record. Use Pass, Fail or N-A. Put the reason or the value in Notes.

| ID | Chromium | Firefox | WebKit | Safari.app (user) | Notes |
| --- | --- | --- | --- | --- | --- |
| TC-01 | | | | | |
| TC-02 | | | | | |
| TC-03 | | | | | |
| TC-04 | | | | | |
| TC-05 | | | | | |
| TC-06 | | | | | |
| TC-07 | | | | | |
| TC-08 | | | | | |
| TC-09 | | | | | |
| TC-10 | | | | | |
| TC-11 | | | | | |
| TC-12 | | | | | |
| TC-13 | | | | | |
| TC-14 | | | | | |
| TC-15 | | | | | |
| TC-16 | | | | | |
| TC-17 | | | | | |
| TC-18 | | | | | |
| TC-19 | | | | | |
| TC-20 | | | | | |
| TC-21 | | | | | |
| TC-22 | | | | | |
| TC-23 | | | | | |
| TC-24 | | | | | |
| TC-25 | | | | | |
| TC-26 | | | | | |
| TC-27 | | | | | |
| TC-28 | | | | | |
| TC-29 | | | | | |
| TC-30 | | | | | |

---

## Cases

Each case lists its priority, the browsers that must run it, the playground anchor, the preconditions, the numbered steps, and the expected result.

### Smoke

#### TC-01 · Pickers load and render

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-01`
- **Preconditions:** Dev server running. DevTools open on the Network tab (filter "emoji") and the Console.
- **Steps:**
  1. Reload the page. Note when the emoji data files load.
  2. Scroll to the English picker. Check the tabs and the grid.
  3. Check the Spanish picker below it.
  4. Read the console.
- **Expected:** The emoji data (`emoji-en`, `emoji-es`) loads when each picker mounts, not with the main bundle. The English picker shows nine tabs with a glyph each (eight on Windows; Flags appears on macOS) and a grid. The Spanish tab names are in Spanish. The console has no uncaught error.

### Editor

#### TC-02 · Emoji tool: mouse pick inserts at the caret

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-02`
- **Preconditions:** The editor "Message" in "Insert at the caret" has the value `Hello world`. Its event log is visible.
- **Steps:**
  1. Click between `Hello ` and `world`.
  2. Click the Emoji button.
  3. Click an emoji in the grid.
  4. Type `x`, check it follows the emoji, then press Backspace.
  5. Click outside the editor.
- **Expected:** After step 2, the popover opens under the button and the search field has focus. After step 3, the emoji is inserted at the caret, the popover closes, the editor has focus, and the caret sits right after the emoji. After step 5, the log reads `bdsFocus x1`, `bdsInput x1`, `valueChange x1`, and `bdsChange x1`.

#### TC-03 · Emoji tool: keyboard path

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-03`
- **Preconditions:** The editor "Keyboard" in the Emoji tool section, value `Keyboard test `.
- **Steps:**
  1. Click at the end of the text. Press `Alt+F10`.
  2. Press `ArrowRight` once (focus moves to Link), then `ArrowLeft` once (focus returns to Emoji).
  3. Press `Enter` on the Emoji button.
  4. Type `smile`. Press `Tab` until an emoji cell has focus (the Clear button and the tab bar come first). Press `Space`.
  5. Click at the end of the text again, press `Alt+F10`, press `Space` to open the popover, then press `Enter` on an emoji.
- **Expected:** After step 1, focus is on the Emoji button, with its own focus ring and no ring on the editor. Step 2 moves focus to the Link button and back. After step 3, the popover opens and the search field has focus. After step 4, exactly one emoji is inserted at the caret, the popover closes, and focus returns to the editor. After step 5, the same result: one emoji, no duplicate.

#### TC-04 · Escape from the picker returns focus and caret to the text

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-04`
- **Preconditions:** The editor "Message" in "Escape, Tab and clicks inside the picker" (the same editor as TC-02, value from TC-02).
- **Steps:**
  1. Click at a known caret position in the text. Open the Emoji popover. With the search field empty, press `Escape`.
  2. Reopen. Click a category tab. Press `Escape`.
  3. Reopen. Press `Tab` until an emoji cell has focus. Press `Escape`.
  4. Reopen. Type `smile`. Press `Escape` once, then again.
  5. After each close, type `X` and check where it appears. Remove it with Backspace.
- **Expected:** Every close returns focus to the editable text with the caret at the saved position (the `X` appears there). In step 4, the first `Escape` clears the query and the popover stays open; the second closes it and returns focus to the text.

#### TC-05 · Tab leaves the picker and closes it

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-05`
- **Preconditions:** The editor from TC-04.
- **Steps:**
  1. Open the Emoji popover. Press `Tab` from the search field until focus leaves the picker.
  2. Reopen. Press `Shift+Tab` from the search field until focus leaves the picker going backwards.
- **Expected:** Step 1: the popover closes and focus lands on the Emoji button (the editor's own button, not the text and not `body`). Step 2: the popover closes and focus lands in the editable text.

#### TC-06 · Limit disables the Emoji tool

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-06`
- **Preconditions:** The limited editor in "No space left, lazy data, and event isolation" (limit 12, value `Short`). Its event log is visible.
- **Steps:**
  1. Click at the end of the text and type seven letters until the counter reads 12/12.
  2. Try to click the Emoji button.
  3. Press `Backspace` once (11/12). Open the Emoji popover, search, and pick one emoji. It has one space to fit.
  4. Read the event log.
- **Expected:** At 12/12 the Emoji button is disabled and does not open. After one Backspace it is enabled. After the pick, the counter reads 12/12 and the button is disabled again. The log shows only editor events (`bdsFocus`, `bdsInput`, `valueChange`, `bdsChange`). No `bdsOpen` or `bdsClose` appears from the popover.

#### TC-07 · Tool removed or editor disabled while its popover has focus

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-07`
- **Preconditions:** The editor "Props" in "Disabled, read-only, toolbar and locale" (value `Try me`, default toolbar with Emoji and Link). Open the DevTools console.
- **Steps:**
  1. Click the text, press `Alt+F10`, press `Enter` to open the Emoji popover. Check that the search field has focus.
  2. In the console, run `document.getElementById('x-editor-props').toolbar = 'link'`. Do not use the mouse; the button press would move focus first.
  3. Check focus with `document.activeElement` (it should be the editable area, `.bds-text-editor__editable`). Then run `document.getElementById('x-editor-props').toolbar = 'emoji,link'`.
  4. Open the Emoji popover again, with focus in its search field. In the console, run `document.getElementById('x-editor-props').disabled = true`. Then run `document.getElementById('x-editor-props').disabled = false`.
- **Expected:** Step 2: the Emoji button and popover go away without a console error. Step 3: focus is in the editor, not on `body` (T38, option 2). Step 4: the popover closes. Focus goes to `body`, which is the designed behaviour for a disabled editor. Record the actual focus target.

#### TC-08 · Link: transform resolves

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-08`
- **Preconditions:** The "Short URL" editor (value `See: `, toolbar Link). Its "Transform:" line is visible.
- **Steps:**
  1. Press "Resolves after 800 ms". Click the end of the text. Open the Link tool.
  2. Type `https://example.com/a/very/long/path`. Press Insert.
  3. Press Insert again (or `Enter` in the URL field) during the loading state.
  4. Wait for the result.
- **Expected:** During the wait, the Insert button shows loading and ignores the second action. The transform runs once (the log shows one call). After about 0.8 s, `https://sho.rt/x` is inserted at the caret as plain text, the popover closes, and focus is in the editor.

#### TC-09 · Link: transform rejects, then "Insert as is"

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-09`
- **Preconditions:** The "Short URL" editor.
- **Steps:**
  1. Press "Rejects". Open the Link tool, type `https://example.com/rejects`, press Insert.
  2. Check the message and focus.
  3. Press "Insert as is".
  4. Reopen the Link tool, type a URL, press Insert (not "Insert as is").
- **Expected:** Step 2: the text "Couldn't shorten this link." and an "Insert as is" action appear. Focus stays in the link form. Nothing is inserted yet. Step 3: the original sanitised URL is inserted and the popover closes. Step 4: the transform is called again (the log shows a second call), which is a retry.

#### TC-10 · Link: transform never resolves, then Escape or an edit

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-10`
- **Preconditions:** The "Short URL" editor.
- **Steps:**
  1. Press "Never resolves". Open the Link tool, type a URL, press Insert. Wait for the loading state.
  2. Press `Escape`. Wait five seconds and read the text.
  3. Reopen, type a URL, press Insert. Then edit the URL field (type one character). Wait five seconds.
  4. Press "Never resolves" again, press Insert, then run `document.getElementById('x-editor-short').disabled = true` in the console. Wait five seconds. Run `document.getElementById('x-editor-short').disabled = false`.
- **Expected:** Nothing is inserted at any time after Escape, an edit, or disabling. After the edit, the Insert button works again. Record any late insertion as a defect.

#### TC-11 · Link: result too long

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-11`
- **Preconditions:** The "Short URL" editor. If earlier cases inserted text, reload the page so the value is `See: `.
- **Steps:**
  1. Press "Long result". Open the Link tool, type `https://example.com/x`, press Insert.
- **Expected:** The message says the link is too long for the space left. There is no "Insert as is" action. Nothing is inserted. The limit (20) is applied to the returned URL (39 characters), not to the typed one.

#### TC-12 · Fields menu: keyboard pick inserts one chip

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-12`
- **Preconditions:** The new editor "Fields" with toolbar Fields and Link, value `Hello `. The log shows its value after each change. Reload the page first.
- **Steps:**
  1. Click at the end of the text. Press `Alt+F10`. Focus is on the Fields button.
  2. Press `Enter` to open the Fields menu. Press `ArrowDown` until Name is focused. Press `Enter`.
  3. Read the log. Press `Backspace` right after the chip.
  4. Click at the end of the text. Press `Alt+F10`, then `Enter`. Press `ArrowDown` once so City is focused, then `Enter`. Type `x` after the chip.
  5. Click the Fields button with the mouse and choose Name.
- **Expected:** Step 2: exactly one `{name}` chip is added at the caret, and the log reads `Hello {name}`. In Firefox on the current working tree the value must not read `Hello {name}{name}`. Step 3: the whole chip is removed in one press and the log reads `Hello `. Step 4: one `{city}` chip, the caret sits after it, and `x` follows it on the same line (the editor stays one line tall). This is the Firefox line-end caret check. Step 5: one more chip, mouse path unchanged.
- **Before T39 was in the tree (HEAD):** Firefox step 2 adds two chips. Record it as a fail.

#### TC-13 · Escape closes an open tool popover first

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-13`
- **Preconditions:** The editor "Main" in "Alt+F10 and the return path" (toolbar Emoji, Link, Fields).
- **Steps:**
  1. Click in the text. Press `Alt+F10` (focus on Emoji). Press `ArrowRight` twice to reach Fields. Press `Enter` to open the Fields menu. Press `Escape`. Then press `Escape` again.
  2. Click in the text. Press `Alt+F10`, then `Enter` to open the Emoji popover. Press `Escape`.
  3. Click in the text. Press `Alt+F10`, then `ArrowRight` once to reach Link. Press `Enter`. Press `Escape`.
- **Expected:** Step 1: the first `Escape` closes the menu and focus stays on the Fields button; the second returns focus to the text. Step 2: the popover closes and focus returns to the text. Step 3: the link form closes and focus returns to the text. In each case the caret is where it was.

#### TC-14 · Dead keys and a real IME at 1 and 0 characters left

- **Priority:** P2 · **Browsers:** Chrome on macOS; Safari.app (user) · **Anchor:** `index.html#tc-14` · **User only.**
- **Preconditions:** The new editor "Dead keys" (limit 10, value `123456789`, so 1 character left). A macOS keyboard with a US or Spanish layout.
- **Steps:**
  1. Click at the end of the text. Press `Option+E`, then `E` (types `é`).
  2. Press `Backspace`, then type `a` until the counter reads 10/10. Press `Option+E`, then `E` again.
  3. Press `Backspace` once. Type `e` to confirm typing works.
  4. Repeat steps 1 to 3 in Safari.app.
- **Expected:** Step 1: `é` is added once and the counter reads 10/10. No composition is stuck (no underline left after the commit). Step 2: at 0 left, the composed character is refused as a whole and the text does not change. Nothing is stuck, and the value never passes 10 characters. Step 3: typing works again. Both browsers match. Asian input methods are not tested (see Scope).

### Picker

#### TC-15 · Grid keyboard: one tab stop, arrows, Enter and Space

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-15`
- **Preconditions:** The English picker in "Keyboard in the search field and the grid" (the one below "Event boundary"). Its "Live region" and "Host events" lines are visible.
- **Steps:**
  1. Click the search field. Press `Tab`.
  2. Press `ArrowRight`, `ArrowDown`, `Home`, `End`, `Ctrl+Home` and `Ctrl+End`.
  3. Press `Enter` on a cell. Press `Tab` to leave the grid, then `Shift+Tab` back to it. Press `Space` on another cell.
- **Expected:** Step 1: focus reaches the grid in one stop (after the tab bar, and after Clear when the field has text). In Firefox, no stop lands on the scroll area. Step 2: arrows move cell by cell; `Home` and `End` go to the row start and end; `Ctrl+Home` and `Ctrl+End` go to the first and last emoji; the selected tab does not change. Step 3: each activation logs exactly one `bdsEmojiSelect`. If the OS takes `Ctrl+Home` or `Ctrl+End`, mark N-A with the reason.

#### TC-16 · Tabs: arrows switch category, Home and End, query clears

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-16`
- **Preconditions:** The English picker in "Tabs and panel".
- **Steps:**
  1. Press `Tab` until focus is on the selected category tab.
  2. Press `ArrowRight`, then `ArrowLeft`.
  3. Press `End`, then `Home`.
  4. Type `heart` in the search field. Click another tab.
- **Expected:** Step 1: the tab bar is one stop. Step 2: each arrow switches category at once and the heading changes (automatic activation). Step 3: `End` goes to the last tab (Flags on macOS), `Home` to the first. Step 4: the query clears and the clicked category shows.

#### TC-17 · Picker in a popover: open, click inside, pick, repeat the trigger

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-17`
- **Preconditions:** "Popover with a picker inside". The host log line is visible.
- **Steps:**
  1. Click "Open emoji picker". Check focus.
  2. Click inside the picker: a tab, the search field, the Clear button (after typing), a cell.
  3. Pick an emoji with the mouse.
  4. Open the popover again. Click the trigger a second time while the popover is open. Then open it again and click outside.
- **Expected:** Step 1: the popover opens under the button and the search field has focus. Step 2: the popover never closes. Step 3: the host log shows `bdsEmojiSelect` once and the popover closes. Step 4: the second trigger click closes or toggles the popover once and does not open a second one. The selection count does not change. Clicking outside closes it. Record any flicker or double open as a defect.

#### TC-18 · Popover Escape closes it and returns focus to the trigger

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-18`
- **Preconditions:** "Escape from a search field inside a popover" (trigger "Open emoji picker (bottom)").
- **Steps:**
  1. Open the popover. Click the empty search field. Press `Escape`.
  2. Reopen. Type `sm`. Press `Escape`. Press `Escape` again.
  3. Reopen. Press `Tab` to a tab, press `Escape`. Reopen. Press `Tab` to a grid cell, press `Escape`.
  4. After each close, check `document.activeElement`.
- **Expected:** Step 1: the popover closes; focus is on the trigger. Step 2: the first `Escape` clears the text and the popover stays open; the second closes it; focus is on the trigger. Step 3: both closes work; focus is on the trigger. Step 4: focus is on the trigger every time.

#### TC-19 · Picker keeps its width in a narrow box

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-19`
- **Preconditions:** "Picker in a smaller container" (the 180 px box).
- **Steps:**
  1. Check the picker's width (DevTools: select the element and read its box, or `document.getElementById('x-picker-narrow').getBoundingClientRect().width` in the console).
  2. Scroll the box sideways. Check the grid has eight columns on one row.
  3. Check that the page itself does not scroll sideways.
- **Expected:** The picker is about 304 px wide and scrolls sideways inside the box. Tabs and cells are not squeezed. The grid has eight columns. The page does not scroll sideways.

#### TC-20 · Error state: setFocus moves focus to Retry; Retry after unblock

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-20`
- **Preconditions:** DevTools Network. Block requests matching `**/build/emoji-e*` (not `bds-emoji-picker.entry.js`).
- **Steps:**
  1. Reload. Wait for the error text and Retry in the English picker.
  2. Press "setFocus" under the English picker.
  3. Unblock the requests. Press Retry. Wait 3 seconds.
  4. Reload the page.
- **Expected:** Step 1: the spinner, then the error text and Retry; no tabs or search field. Step 2: Retry takes focus. Step 3: the picker stays in the error state and Retry makes no new request (known: the browser keeps the failed request; record "recovered" if it loads, which would be new). Step 4: the picker loads.

#### TC-21 · First mouse open after page load

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-21`
- **Preconditions:** A fresh page load of the editor "Message" in "Insert at the caret".
- **Steps:**
  1. Reload. Click the text. Click the Emoji button once with the mouse.
  2. Wait until the picker shows its tabs, then up to 2 seconds. Check where focus is (`document.activeElement`).
  3. Repeat steps 1 and 2 five times with a fresh reload each time.
- **Expected:** In every run the search field has focus within 2 seconds. Focus may stay on the Emoji button for a moment on the first open while the picker loads (about 50 to 300 ms locally, longer on a slow network). It fails only if the button still has focus after 2 seconds. Record the build used (dev or production).

#### TC-22 · Spanish picker: names, accents, selection, bad locale

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-22`
- **Preconditions:** "Spanish picker: search with and without accents, selection". The editor props in "Disabled, read-only, toolbar and locale".
- **Steps:**
  1. Hover or focus each tab. Read the names.
  2. Type `corazon` in the search field, then `corazón`.
  3. Click an emoji. Read the log.
  4. In "Props" editor, press "Locale: es", open the Emoji popover, check the emoji names, then press "Locale: bad" and check the console.
- **Expected:** Step 1: tab names are Spanish. Step 2: both spellings list the heart emoji. Step 3: the log shows the Spanish label once. Step 4: Spanish emoji names; the picker's own placeholder stays English (by design, unless `labels` is set). `Locale: bad` falls back to English and warns once in the console.

#### TC-23 · Shared `<table>` CSS: picker cells unchanged after bds-table loads

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-23`
- **Preconditions:** The picker grid renders `<table role="grid">`, as `bds-table` does. The check needs both components in one session. Do not reload between steps.
- **Steps:**
  1. Wait until the picker shows its tabs. Press "Measure picker cell". Read the baseline.
  2. Press "Mount bds-table". Wait two seconds. Press "Measure picker cell".
  3. Press "Mount a second picker". Wait until its tabs show. Press "Measure second picker cell".
  4. Check the bds-table header and cells look normal (visual only).
- **Expected:** Steps 2 and 3 read "Same as baseline: yes". A "NO" means `bds-table`'s unscoped CSS leaked into the picker (see `.agents/memory/stencil-light-dom-unscoped-selector-leak.md`). That is a P1 defect.

### Toolbar and keyboard

#### TC-24 · Toolbar is one Tab stop; focus ring per tool

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-24`
- **Preconditions:** "Tab order through a toolbar". Its "Tab order" and "Tab stops" lines are visible.
- **Steps:**
  1. Click "Before". Press `Tab` until focus leaves the demo (`Option+Tab` in Safari or in Firefox on macOS without full keyboard access). Read "Tab order".
  2. Read "Tab stops".
  3. Focus the first tool. Press `ArrowRight`, then `ArrowLeft`, in both toolbars.
  4. Press "Add tool". Read "Tab stops" again.
  5. With real `Tab` presses only, check focus rings: each tool shows its own ring, with no ring on the toolbar container; the text area shows the container ring and no outline of its own.
- **Expected:** Step 1: the order is Before, Insert emoji, the text, After. The toolbar is one stop. Step 2: in each toolbar exactly one tool has `tabindex` 0 and the rest have -1. Step 3: arrows move between tools and wrap. Step 4: the new tool joins the set; still one `tabindex` 0. Step 5: as stated. The editor's text area is the editable region, with the container ring shown around the whole field.

#### TC-25 · Alt+F10 and the return path with the caret

- **Priority:** P1 · **Browsers:** Chromium, Firefox, WebKit · **Anchor:** `index.html#tc-25`
- **Preconditions:** The editor "Main" in "Alt+F10 and the return path". The disabled and read-only editors are below it.
- **Steps:**
  1. Click in the middle of `Hello`. Press `Alt+F10`. Press `ArrowRight` a few times.
  2. Press `Escape`. Type `Z`. Remove it with Backspace.
  3. Click in the middle of `Hello` again. Press `Alt+F10`, then `Alt+F10` again (instead of Escape). Type `Z`, then remove it.
  4. Click in the disabled editor. Press `Alt+F10`. Click in the read-only editor. Press `Alt+F10`.
- **Expected:** Step 1: focus moves to the first enabled tool (Emoji); arrows move across the tools. Steps 2 and 3: `Z` appears at the original caret both times. Step 4: nothing happens. The disabled editor cannot take focus.

### Accessibility

Screen-reader cases run with the user's screen reader. The tester can run them only with a real VoiceOver or NVDA session. The user records the result.

#### TC-26 · Editor announcements (VoiceOver, NVDA)

- **Priority:** P1 · **Browsers:** VoiceOver (macOS Safari and Chrome), NVDA (Windows Firefox and Chrome) · **Anchor:** `index.html#tc-26` · **User only.**
- **Preconditions:** Screen reader on (VoiceOver: Cmd+F5). The editor "Main" (limit 40) and the editors in "Announcements".
- **Steps:**
  1. In the "Main" editor, type until 21 characters are left, then one more. Note what is announced.
  2. At 20 left, type more. Note what is announced.
  3. Delete back above 20 and type down again.
  4. Keep typing at the limit.
  5. In "Español" repeat steps 1 to 4.
  6. In "No count" and "Initial low", check nothing is announced for typing or on load.
- **Expected:** At 20 left the editor says "20 characters left" once, and stays quiet on the next keystrokes. At 1 left it says "1 character left". At the limit it says "Character limit reached" once. Crossing 20 again re-arms the message. "Español" uses the three Spanish labels. "No count" is never announced. "Initial low" (15 left) says nothing on load.

#### TC-27 · Picker grid and results (VoiceOver, NVDA)

- **Priority:** P1 · **Browsers:** VoiceOver (macOS Safari and Chrome), NVDA (Windows Firefox and Chrome) · **Anchor:** `index.html#tc-27` · **User only.**
- **Preconditions:** Screen reader on. The English picker in "Search in the panel".
- **Steps:**
  1. Move focus to the search field. Type `heart`.
  2. Move through the grid with the arrow keys. Listen to the cell names.
  3. Type `zzzz` to reach the no-results text.
  4. Find the Clear button and read its name.
- **Expected:** Step 1: the result count is announced once (for example "46 results"). Step 2: each cell reads its emoji name (for example "red heart"). The grid is named "Search results". Step 3: "No emoji found" is announced. Step 4: the Clear button has a name.

#### TC-28 · Forced colours: chip border

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-28`
- **Preconditions:** DevTools, Rendering panel: "Emulate CSS media feature forced-colors" set to `active`.
- **Steps:**
  1. In the "Main" editor, insert a Name chip with the Fields menu. Click the chip.
  2. Check the chip's border and outline.
- **Expected:** The chip has a visible border that separates it from the text. The selected chip shows a Highlight outline. The picker's focus ring is known to disappear in forced colours (follow-up §8); do not fail the case for that.

### Themes

#### TC-29 · Four brand themes, one compact check each

- **Priority:** P2 · **Browsers:** Chromium · **Anchor:** `index.html#tc-29`
- **Preconditions:** "Themes" scenario (the four theme buttons and the picker below them).
- **Steps:**
  1. For each theme (connect, engage, protect, proximus), press its button.
  2. In the picker, hover a cell, click the search field and press `Tab` into the grid (focus ring), then type `zzzz` (no-results text).
  3. Check the editor text, border and focus ring visually. Take one screenshot per theme.
- **Expected:** Colours follow the theme. Text contrast is 10.5 to 14.4:1 in all four themes (T16). Record the editor border and focus ring ratio against white for each theme (expected about 1.2 to 1.3:1 and 1.8 to 2.0:1, follow-up §15). These are recorded, not failed.

### Devices

#### TC-30 · Flags: device support

- **Priority:** P2 · **Browsers:** Chromium; Windows Chrome and Firefox (user only) · **Anchor:** `index.html#tc-30`
- **Preconditions:** "Device simulations without a page reload" (the four simulation buttons).
- **Steps:**
  1. Press "noflags". Count the tabs. Search `flag`.
  2. Press "blankcanvas", then "nocanvas". Count the tabs.
  3. Press "normal". Read the readout.
  4. User only, on a Windows device: open the picker in Chrome and in Firefox. Check the Flags tab.
- **Expected:** Steps 1 and 2: noflags shows no Flags tab and no flags in search; blankcanvas and nocanvas hide nothing (all tabs present). Step 3: the readout lists the mode, tab count, Flags, and total emoji. Step 4: Windows shows no Flags tab where flag emoji are not drawn; macOS shows it.

---

## Cases left out on purpose

- **Unit-covered logic** (see Scope): search, loaders, flag detection, label merge, ARIA, counts, link validation, `linkTransform` states, `\r\n`.
- **Shared follow-ups** (T27, T29, T30, T33, T34): they live in the local follow-up draft, not this plan. Their scenarios stay on the page. The search-bar Escape scenarios ("Escape from a suggestion item", "Escape in a standalone search bar") are reference only.
- **Late mount, locale-switch query, empty picker, labels with undefined values, tab stop follows focus:** covered by unit specs. The T28 checks passed in Chromium and WebKit. Not repeated.
- **Wrapper keydown propagation** (playground scenario with Alt+F10 in `Wrapper`): observational, not a case.
- **Framework wrappers (React and Vue)** are out of scope for this plan and were verified separately.
- **Mobile, touch and iOS:** no testing path and no claim.
- **Asian input methods:** not tested (documented in the editor docs).
- **v1 toolbar visibility matrix:** covered by the v1 plan and the T32 specs.
- **T41:** closed; no defect.

---

## Next steps after the run

- Log each defect with `.agents/skills/qa-test-planner/scripts/create_bug_report.sh ai-work/qa`.
- Update the playground index if a case changes anchor.
- Report the TC-20 and TC-21 results and the TC-29 ratios to the plan (T36, T42, §15).
