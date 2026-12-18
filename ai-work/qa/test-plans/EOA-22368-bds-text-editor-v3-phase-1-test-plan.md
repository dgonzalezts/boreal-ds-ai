# Test plan: `bds-text-editor` v3 phase 1 (EOA-22368)

Created: 2026-12-11. Plan: `ai-work/plans/EOA-22368-bds-text-editor-v3-phase-1.md` (T1 to T29). Decision: ADR 0026 (`ai-docs/decisions/0026-text-editor-output-formats-and-whatsapp-value.md`). Predecessors: `ai-work/qa/test-plans/EOA-18739-bds-text-editor-test-plan.md` (v1) and `ai-work/qa/test-plans/EOA-21589-bds-text-editor-v2-test-plan.md` (v2), not repeated here.

Playground: `packages/boreal-web-components/src/index.html` (dev only, never committed). Open the dev server root with an anchor, for example `http://localhost:<port>/#tc-10`. Start the server with `fnm use` and `pnpm dev:components` from the repo root, and restart it after any change to `index.html`.

This plan covers what unit tests cannot prove: real keys, focus, real rendering, the live region, screen readers, forced colours, and browser differences.

---

## Scope

**In:** the `format` prop and default toolbars; each mark tool by mouse, shortcut and toolbar keyboard; pressed state and `aria-pressed`; nested marks, code excluding the other marks and field chips inside formatting; the WhatsApp value on write and read (boundary rules, edge whitespace, line breaks, lists and quotes as plain text, literal markers); form value, reset and programmatic value; copy and paste; counting with markers at the limit; limit refusals and announcements; the unavailable Emoji tool at the limit; disabled and read-only editors; `bds-button` `aria-pressed`, `aria-keyshortcuts` and `aria-disabled`; mark tooltips and unique ids; screen readers (user); forced colours; the four brand themes; dead keys at the limit (user).

**Out, and why:**

- Logic that unit specs already prove: parser rules outside the scenarios, counter, registry, toolbar snapshot, pure format specs, `aria-pressed` observer mechanics (T9, T15, T16, T21).
- The Emoji picker internals, the link flow and the Fields menu beyond what the toolbar touches (v1 and v2 plans).
- Render counts. They need a temporary `console.count('render')` in the source, which this pass does not do. Covered by specs.
- Asian input methods, iOS and mobile browsers: no claim and no test path.
- Floor browsers (Chrome and Edge 79, Firefox 67, Safari 14). Not verifiable in this environment; mark them "not verified" unless the user can run them.
- Chromatic, mutation testing (T21), bundle size (T20), Storybook docs review (T18).

---

## Environment

- **Build:** the working tree, through `pnpm dev:components` (playground).
- **Browsers:** latest Chromium, Firefox and WebKit (Playwright). Real Safari.app is a separate run by the user. Record the version of each browser.
- **Keys:** real key presses only. Mod is Cmd on macOS and Ctrl elsewhere. In Firefox and Safari on macOS, Tab skips buttons unless full keyboard access is on; use Option+Tab or turn that setting on, and record which.
- **Console:** open DevTools with the console for every case. Expected load-time messages are the three playground warnings named in TC-01. Any error is a defect.
- **Reload:** reload the page before each case group unless the case says otherwise.

## Time budget

- P1 set (29 cases): about 80 minutes per browser.
- P2 set (7 cases): about 25 minutes, Chromium only.
- User runs: about 45 minutes per screen reader, and about 10 minutes for dead keys on macOS.

## Pass and fail rules

- **P1 fail in any browser** blocks the release. Record a defect with the browser, the steps and the observed value.
- **P2 fail** is recorded and triaged. It blocks only if the PR lists the case as a release gate.
- **User only** (TC-32, TC-33, TC-36): the user records the result.
- **N-A:** use only when the browser or OS takes the key or device before the editor (for example, the OS takes Cmd+Shift+X). Write the reason.

---

## Cases

Each case lists its priority, type, who runs it, the playground anchor, the preconditions, the numbered steps (each with its expected result), and the post-conditions where they matter.

### Smoke

#### TC-01 · Smoke: the page loads with no unexpected errors

- **Priority:** P1 · **Type:** Functional · **Browsers:** Chromium, Firefox, WebKit · **Who:** any tester · **Anchor:** `index.html#tc-01`
- **Preconditions:** dev server running; console open before the first click.
- **Steps:**
  1. Reload the page and read the console before any click.
     - **Expected:** no error. Three warnings, named in the section: `Unknown toolbar tool "unknown" is ignored.`, `Unknown format "nope" falls back to "text".` and `Toolbar tool "bold" is not available in the "text" format and is ignored.`
  2. Scroll from the top to the bottom.
     - **Expected:** every section has its heading and its editors or buttons.

### Formats and toolbars

#### TC-02 · `format` default, `text` and an unknown value

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-02`
- **Preconditions:** reload. Event log below `tc-02-nope` visible.
- **Test data:** value `Hello first_name, your order order_id ships soon. `
- **Steps:**
  1. In `tc-02-none`, type at the end, insert an emoji, a link and a field.
     - **Expected:** all four insertions work, as in `tc-02-text` and `tc-02-nope`; the link is inserted as its URL in plain text, not as an anchor.
  2. Click "Read state".
     - **Expected:** `format` reads `"text"` for `tc-02-none` (the default) and for `tc-02-text`; `tc-02-nope` reads `"nope"`, with one warning and no other warning.
  3. Type past 60 characters in `tc-02-text`.
     - **Expected:** input stops at 60 and the counter reads 60/60.

#### TC-03 · `format` switched at runtime keeps the value

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-03`
- **Preconditions:** reload. Read `tc-03-editor` readout.
- **Steps:**
  1. Click into `tc-03-editor`, type text, insert a field. Click "Clear log".
     - **Expected:** the log is empty.
  2. Click "Read readout", then "Switch format" five times, typing a letter after each switch.
     - **Expected:** `el.value` is identical after every switch; after the switches and before typing, the log has no `bdsChange`, `bdsInput` or `valueChange` entries; typing then logs `bdsInput` and `valueChange`.

#### TC-04 · Default toolbar per format

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-04`
- **Preconditions:** reload.
- **Steps:**
  1. Click "Read toolbars".
     - **Expected:** one line per editor.
  2. Check `tc-04-text` (format text, no toolbar attribute).
     - **Expected:** Insert emoji and Insert link only.
  3. Check `tc-04-wa` (whatsapp, no toolbar attribute).
     - **Expected:** Insert emoji, Insert link, a separator, then Bold, Italic, Strikethrough and Code, in a group named Formatting.
  4. Check `tc-04-explicit` (toolbar "emoji,link") and `tc-04-order` (toolbar "bold,emoji").
     - **Expected:** `tc-04-explicit` shows Insert emoji and Insert link only; `tc-04-order` shows Bold then Insert emoji, with no separator.

#### TC-05 · `toolbar=""` hides the built-in tools

- **Priority:** P1 · **Type:** UI · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-05`
- **Preconditions:** reload.
- **Steps:**
  1. Inspect `tc-05-whatsapp` (whatsapp, `toolbar=""`).
     - **Expected:** no toolbar buttons and no mark buttons.
  2. Inspect `tc-05-text` (text, `toolbar=""`).
     - **Expected:** no toolbar buttons; selecting and typing leave the (absent) toolbar unchanged.

#### TC-06 · A tool the format does not allow is ignored with one warning

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-06`
- **Preconditions:** reload; read the console.
- **Steps:**
  1. Inspect `tc-06-text` (format text, `toolbar="emoji,link,bold"`).
     - **Expected:** Insert emoji and Insert link only; no Bold button.
  2. Read the console.
     - **Expected:** exactly one warning: `Toolbar tool "bold" is not available in the "text" format and is ignored.`
  3. Inspect `tc-06-whatsapp` (whatsapp, `toolbar="emoji,link"`).
     - **Expected:** the explicit toolbar is honoured: Insert emoji and Insert link only.

### Mark tools

#### TC-07 · Italic, Strikethrough and Code by mouse; code excludes the other marks

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-07`
- **Preconditions:** reload. `tc-07-editor` has the value `one two three four`.
- **Steps:**
  1. Double-click `one`, click Italic.
     - **Expected:** value `_one_ two three four`; Italic pressed.
  2. Double-click `two`, click Strikethrough.
     - **Expected:** value `_one_ ~two~ three four`.
  3. Double-click `three`, click Code.
     - **Expected:** value ``_one_ ~two~ `three` four``; `three` is in a code element with no em or s inside.
  4. Double-click `three` again, click Bold.
     - **Expected:** no change to the value; no bdsInput or valueChange entry; the live region keeps the text of the previous step ("Code on"); Bold is not pressed.
  5. Double-click `one`, click Italic again.
     - **Expected:** value ``one ~two~ `three` four``; Italic unpressed.

#### TC-08 · Mark shortcuts toggle each mark

- **Priority:** P1 · **Type:** Functional · **Browsers:** three; step 6 user (macOS) · **Who:** any tester; user for step 6 · **Anchor:** `index.html#tc-08`
- **Preconditions:** reload. Mod is Cmd on macOS, Ctrl elsewhere.
- **Steps:**
  1. In `tc-08-editor`, double-click `alpha`, press Mod+B. Press Mod+B again.
     - **Expected:** `*alpha* beta gamma delta`, Bold pressed; then back to `alpha beta gamma delta`.
  2. Double-click `beta`, press Mod+I.
     - **Expected:** `alpha _beta_ gamma delta`.
  3. Double-click `gamma`, press Mod+Shift+X.
     - **Expected:** `alpha _beta_ ~gamma~ delta`.
  4. Double-click `delta`, press Mod+E.
     - **Expected:** ``alpha _beta_ ~gamma~ `delta` ``.
  5. In `tc-08-off` (toolbar "emoji,link"), double-click `alpha`, press Mod+B.
     - **Expected:** no change and no event.
  6. User, on macOS: in Chrome and Safari.app, press Cmd+E and Cmd+Shift+X in `tc-08-editor`.
     - **Expected:** the editor applies the mark. If the browser or OS takes the key first, record N-A with the reason.

#### TC-09 · Toolbar keyboard path

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-09`
- **Preconditions:** reload. Editor `tc-09-editor` has the value `keys work`.
- **Steps:**
  1. Double-click `keys` to select it. Press Alt+F10.
     - **Expected:** focus on Insert emoji with its own focus ring; no ring on the editor; the selection still reads `keys`.
  2. Press ArrowRight twice, then End, then Home, then ArrowRight twice.
     - **Expected:** focus on Bold; End goes to Code; Home to Insert emoji.
  3. Press Enter.
     - **Expected:** `*keys* work`; Bold pressed; focus back in the editor with `keys` still selected.
  4. Press Escape, then Shift+Tab.
     - **Expected:** Escape returns focus to the editing area with the caret kept; Shift+Tab lands on Bold, the tool reached last.
  5. Press Alt+F10 to return to the editor, then click at the end of the text.
     - **Expected:** focus in the editing area; value unchanged.
  6. Press Alt+F10, ArrowRight twice, then Space.
     - **Expected:** `keys work`; live region reads "Bold off".
  7. Press Alt+F10, ArrowRight twice to Bold, then Tab.
     - **Expected:** focus leaves the toolbar into the editing area (the toolbar is one Tab stop).
  8. Click at the end of the text, press Alt+F10, then Alt+F10 again.
     - **Expected:** the second press returns focus to the editing area; no text is typed; value unchanged.

#### TC-10 · Pressed state and `aria-pressed`

- **Priority:** P1 · **Type:** UI and Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-10`
- **Preconditions:** reload `tc-10-editor` (whatsapp, value `Hello brave world`).
- **Steps:**
  1. Select `brave`, click Bold.
     - **Expected:** `Hello *brave* world`; the inner Bold button has `aria-pressed="true"`; the host has no `aria-pressed`.
  2. Click inside `brave`, then inside `Hello`.
     - **Expected:** Bold pressed inside `brave`; unpressed inside `Hello`.
  3. Select `brave world` (bold `brave`, plain ` world`), so the selection is mixed.
     - **Expected:** Bold unpressed.
  4. Click Bold.
     - **Expected:** `Hello *brave world*`; Bold pressed; "Bold on" in the live region.
  5. Click Bold again.
     - **Expected:** `Hello brave world`; "Bold off".

#### TC-11 · Field chip and code inside formatting

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-11`
- **Preconditions:** reload.
- **Steps:**
  1. Inspect `tc-11-chip` (value ``*Hello first_name* and `code *x*` ``).
     - **Expected:** the first strong element contains the chip `First name`; the code element reads `code *x*` with no strong or em inside.
  2. Click "Read values".
     - **Expected:** the readout value equals the value in step 1, with `first_name` as the bare token.
  3. In `tc-11-insert` (value `*Hello* world`), put the caret after `He` and insert an emoji, then a link, then a field.
     - **Expected:** no strong element wraps the inserted emoji, link text or field chip (insertions are unformatted, ADR 0026).

#### TC-12 · Write: a line break inside bold

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-12`
- **Preconditions:** reload. Empty `tc-12-editor`.
- **Steps:**
  1. Type `first`, press Enter, type `second`.
     - **Expected:** two paragraphs.
  2. Press Ctrl+A or Cmd+A, then Mod+B.
     - **Expected:** each line in its own strong element; value `*first*\n*second*` (markers closed before the break and reopened after it).
  3. Press Mod+Z once.
     - **Expected:** both lines plain again in one undo.
  4. In `tc-12-edge` (value `~_a_ b~`), inspect the DOM, then click at the end and type `!`.
     - **Expected:** `a` is in nested em and s elements and `b` is in an s element. After typing, the value is `_~a~_ ~b!~`: no marker opens or closes directly against the space.
  5. In `tc-12-nested`, type `x y z`, select all and press Mod+B, select `y z` and press Mod+Shift+X, select `z` and press Mod+I.
     - **Expected:** `x ` is in strong only, `y` in strong and s, `z` in strong, em and s. The value is `*x ~y~ _~z~_*`: no opener is followed by a space and no closer is preceded by one.

#### TC-13 · A mark next to a field chip (limitation)

- **Priority:** P2 · **Type:** Functional · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-13`
- **Preconditions:** reload.
- **Steps:**
  1. In `tc-13-editor`, type `a`, select it, Mod+B. Caret after `a`, insert `First name` through Fields.
     - **Expected:** readout `*a*first_name`.
  2. Click "Load tc-13-editor into tc-13-reload".
     - **Expected:** the reload shows literal text, not a bold `a` next to a chip. This is the documented limit, not a failure.

#### TC-14 · Read: paired, literal and unpaired markers

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-14`
- **Preconditions:** reload.
- **Steps:**
  1. Inspect `tc-14-pairs` (value `Hi *there* _you_ ~old~`).
     - **Expected:** strong `there`, em `you`, s `old`.
  2. Inspect `tc-14-literal` (value `a*b*c my_file_name_v2 https://example.com/my_file_name_v2 * not bold *`).
     - **Expected:** no strong, em or s element; every marker is visible text; the readout equals the value.
  3. Inspect `tc-14-tilde` (value `see ~user and ~tilde~ done`).
     - **Expected:** one s element with `user and ~tilde`; `see ` and ` done` are not struck.

#### TC-15 · Read: lists, quotes and insertText

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-15`
- **Preconditions:** reload. `tc-15-read` is set by script to four lines plus `*bold* line`.
- **Steps:**
  1. Inspect `tc-15-read`.
     - **Expected:** `- item one`, `> quoted line`, `1. item three` and `* not bold *` are plain text; only `bold` is in strong, on the last line; the readout equals the set value.
  2. Click "Insert _hi_ with insertText" under `tc-15-insert`.
     - **Expected:** the editor shows the literal `*hi*` with no strong element; value `*hi*`; bdsInput and valueChange logged.
  3. Reload the page, then click "Set value to _hi_".
     - **Expected:** `hi` in strong; value still `*hi*`.

#### TC-16 · Form value, reset and programmatic value

- **Priority:** P1 · **Type:** Integration · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-16`
- **Preconditions:** reload. `default-value` is `*Hi* there`.
- **Steps:**
  1. Read the editor.
     - **Expected:** `Hi` in strong; value `*Hi* there`.
  2. Click at the end of `there`, type `!`, click Submit.
     - **Expected:** the readout under "Submit readout:" shows `message="*Hi* there!"`; the page does not reload.
  3. Click Reset.
     - **Expected:** value `*Hi* there` again with Hi in strong.
  4. Click "Set value by script", then Submit.
     - **Expected:** the log has one valueChange and no bdsInput or bdsChange for the script change; editor shows `Set _by_ script`; submit reads `message="Set _by_ script"`.

#### TC-17 · Paste WhatsApp-formatted text

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-17`
- **Preconditions:** reload. Copy each text below to the clipboard as shown.
- **Steps:**
  1. Copy `*a* _b_ ~c~`. Paste into `tc-17-a`, then press Cmd+Z once.
     - **Expected:** strong `a`, em `b`, s `c`; readout equals the clipboard text; the log has one bdsInput and one valueChange (bdsChange on blur); one undo removes the paste.
  2. Copy `Hi *there*`. Paste into `tc-17-a2`.
     - **Expected:** `Hi ` plain and `there` in strong.
  3. Copy `*abc*`. Paste into `tc-17-b` (limit 4).
     - **Expected:** value `*abc`, literal; counter 4/4.

#### TC-18 · Copy and paste from an HTML source

- **Priority:** P2 · **Type:** Integration · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-18`
- **Preconditions:** reload.
- **Steps:**
  1. Triple-click the paragraph `Bold source and italic text` above the editors. Copy. Paste into `tc-18-target`.
     - **Expected:** plain `Bold source and italic text`; no strong, em or other element.
  2. Copy the text of `tc-18-copy` (`*Copy me*`). Paste into `tc-18-target` at the end.
     - **Expected:** the clipboard text is `*Copy me*`; pasted into `tc-18-target` it shows `Copy me` in a strong element and the readout is `*Copy me*`.

#### TC-19 · Counting with markers at the limit

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-19`
- **Preconditions:** reload. `tc-19-editor` (limit 12) has value `*abc*`.
- **Steps:**
  1. Read the counter.
     - **Expected:** `5/12`.
  2. Click at the end of the editor, type `xxxxxxxxxx`.
     - **Expected:** typing stops at 12 serialised characters; value `*abcxxxxxxx*` (the bold extends; accepted); counter 12/12.

#### TC-20 · Limit refusals and announcements

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-20`
- **Preconditions:** reload. `tc-20-editor` (limit 6) has value `ab cd`.
- **Steps:**
  1. Select `ab`, click Bold.
     - **Expected:** value `ab cd` unchanged; selection `ab` kept; live region reads "Character limit reached".
  2. Select `ab`, press Mod+B.
     - **Expected:** value unchanged; the live region is cleared and set again (re-announced).

#### TC-21 · Public methods and the Fields menu at the limit

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-21`
- **Preconditions:** reload. `tc-21-editor` is at 12 of 12 with value `Hello world!`.
- **Steps:**
  1. Click "Call insertText('x')".
     - **Expected:** the result reads `insertText -> false`; value unchanged; live region empty.
  2. Click "Call insertField('first_name')".
     - **Expected:** `insertField -> false`; value unchanged; live region still empty.
  3. Open the Fields menu with the mouse.
     - **Expected:** "First name" is disabled, so it cannot be picked. Record it. If it is enabled, a pick leaves the value unchanged and reads "Character limit reached".
  4. Click at the end and type `x`, then `y`.
     - **Expected:** each refusal reads "Character limit reached"; the second refusal clears and sets the message again.

### Unavailable Emoji and disabled editors

#### TC-22 · Unavailable Emoji: reachable and named

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-22`
- **Preconditions:** reload. `tc-22-editor` is at its limit.
- **Steps:**
  1. Click into `tc-22-editor`, press Alt+F10, then ArrowRight and ArrowLeft.
     - **Expected:** focus enters the toolbar on Insert emoji; ArrowRight goes to Link and back, and ArrowLeft from Link returns to Insert emoji.
  2. Read the readout for `tc-22-editor`.
     - **Expected:** Insert emoji has the name "Insert emoji. Character limit reached", `aria-disabled="true"`, `disabled=false`.

#### TC-23 · Unavailable Emoji: inert, live region and focus

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-23`
- **Preconditions:** reload. `tc-23-editor` at the limit.
- **Steps:**
  1. Focus Insert emoji (Alt+F10, arrows). Press Enter, then Space. Click the button with the mouse.
     - **Expected:** no popover opens; value unchanged; `aria-disabled="true"` remains.
  2. Read the live region text, focus Insert emoji, read it again.
     - **Expected:** unchanged by the focus.
  3. Click "Shrink to 5 characters", then focus Insert emoji. Click "Fill to limit".
     - **Expected:** focus stays on Insert emoji through both changes; the name loses the suffix when there is space and regains it at the limit; Enter opens the popover only when there is space.

#### TC-24 · Disabled and read-only editors

- **Priority:** P1 · **Type:** Regression · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-24`
- **Preconditions:** reload.
- **Steps:**
  1. Inspect `tc-24-disabled` (disabled, at the limit).
     - **Expected:** Insert emoji has native `disabled=true`, no `aria-disabled="true"`, the plain name "Insert emoji", and no tabindex; arrow keys skip the toolbar.
  2. Inspect `tc-24-readonly`.
     - **Expected:** no toolbar.

#### TC-25 · `bds-button` `aria-pressed` forwarding

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-25`
- **Preconditions:** reload; the toggle runs every second.
- **Steps:**
  1. Inspect `tc-25-toggle`.
     - **Expected:** no `aria-pressed` on the host; the inner button carries the cycle false, true, mixed.
  2. Click "Stop toggling", then "Start toggling".
     - **Expected:** the value freezes, then resumes.
  3. Click `tc-25-toggle`, press Enter, then Space.
     - **Expected:** each activation logs one `bdsClick` entry.
  4. Click "Move toggle button".
     - **Expected:** the inner button keeps following the cycle.

#### TC-26 · `bds-button` `aria-keyshortcuts`

- **Priority:** P2 · **Type:** Accessibility · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-26`
- **Preconditions:** reload.
- **Steps:**
  1. Wait a second after the page loads, then read the readout for `tc-26-btn` (click "Read").
     - **Expected:** the host has no `aria-keyshortcuts`; the inner button has `Control+B`. The readout written on load can still show the host with `Control+B` because it runs before the component upgrades; ignore it.
  2. Click "Set aria-keyshortcuts to Meta+I after load", then read again.
     - **Expected:** the host now has `Meta+I`; the inner button still has `Control+B` (read once, on load).

#### TC-27 · `bds-button` `aria-disabled`: arrow keys reach it

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-27`
- **Preconditions:** reload.
- **Steps:**
  1. Click the page background, Tab to `tc-27-normal`, press ArrowRight.
     - **Expected:** focus lands on `tc-27-aria`, not `tc-27-native`.
  2. Press ArrowLeft.
     - **Expected:** focus returns to `tc-27-normal`.
  3. Read the readout.
     - **Expected:** among these three buttons, `inner.disabled=true` only for `tc-27-native`; `tc-27-aria` has `aria-disabled="true"`.

#### TC-28 · `bds-button` `aria-disabled`: no click, no submit

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-28`
- **Preconditions:** reload; clear the log.
- **Steps:**
  1. Click `tc-28-aria`, then focus it and press Enter, then Space.
     - **Expected:** no `bdsClick` entry for `tc-28-aria`.
  2. Click `tc-28-normal` once.
     - **Expected:** one entry `bdsClick from tc-28-normal`.
  3. Click `tc-28-submit-aria`, then focus it and press Enter, then Space.
     - **Expected:** the submit counter stays 0; no submit entry.
  4. Click `tc-28-submit-normal`.
     - **Expected:** the counter reads 1; one submit entry.

#### TC-29 · `bds-button` `aria-disabled` look

- **Priority:** P2 · **Type:** UI · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-29`
- **Preconditions:** reload.
- **Steps:**
  1. Hover `tc-29-normal`, then `tc-29-aria`, then press and hold on `tc-29-aria`, release outside.
     - **Expected:** `tc-29-aria` looks disabled, like `tc-29-native`, with no hover or pressed change; `tc-29-normal` changes on hover.
  2. Focus `tc-29-aria` with Tab or ArrowRight.
     - **Expected:** a visible focus ring.

#### TC-30 · `bds-button` `aria-disabled` at runtime, disabled and loading

- **Priority:** P1 · **Type:** Functional · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-30`
- **Preconditions:** reload.
- **Steps:**
  1. Click "Set aria-disabled=false", then click `tc-30-runtime`.
     - **Expected:** one `bdsClick from tc-30-runtime` entry.
  2. Click "Set aria-disabled=true", then click `tc-30-runtime`.
     - **Expected:** no entry; the host has no `aria-disabled` attribute and the inner button has `aria-disabled="true"`.
  3. Click "Remove aria-disabled", then click `tc-30-runtime`.
     - **Expected:** the last value stays (known limit): no entry. Record the readout.
  4. Tab through `tc-30-both`, then compare `tc-30-loading-aria` with `tc-30-loading`.
     - **Expected:** `tc-30-both` is a native disabled button, out of arrow reach; the loading-aria readout matches the loading-only readout apart from the label, and it is not clickable.

### Tooltips

#### TC-31 · Tooltips: text, Escape and unique ids

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** three · **Who:** any tester · **Anchor:** `index.html#tc-31`
- **Preconditions:** reload.
- **Steps:**
  1. Hover Bold in `tc-31-editor`, then move the mouse away.
     - **Expected:** the tooltip shows Bold and the shortcut (⌘B on macOS; Ctrl+B elsewhere); it closes on mouse out.
  2. Hover Bold, press Escape.
     - **Expected:** record whether it closes (known gap: it does not).
  3. Click in `tc-31-editor`, press Alt+F10, ArrowRight twice to Bold. Read the tooltip, press Escape.
     - **Expected:** the focus-opened tooltip closes on Escape.
  4. Hover Bold in `tc-31-editor`, then hover Bold in `tc-31-editor-b`. Click "Read ids".
     - **Expected:** every id starting with `bds-tooltip-content` is distinct; no mark button has `aria-describedby`.

### Accessibility (user runs)

Screen-reader cases are run by the user with a real VoiceOver or NVDA session.

#### TC-32 · Screen reader: mark toggles (VoiceOver and NVDA)

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** VoiceOver (macOS Chrome or Safari), NVDA (Windows Chrome or Firefox) · **Who:** user only · **Anchor:** `index.html#tc-32`
- **Steps:**
  1. Focus Bold in `tc-32-editor`. Read its name, role and state.
     - **Expected:** "Bold, toggle button, not selected" (or the platform equivalent); the shortcut is read as Meta+B on macOS, Control+B elsewhere.
  2. Press Space on Bold with a selected word.
     - **Expected:** "Bold on" (or "Bold off" on the second press) is announced once.
  3. Select a mixed range and press Space.
     - **Expected:** the state change is announced once; the mixed range is pressed as a whole after the change.

#### TC-33 · Screen reader: limit and unavailable Emoji (VoiceOver and NVDA)

- **Priority:** P1 · **Type:** Accessibility · **Browsers:** VoiceOver and NVDA · **Who:** user only · **Anchor:** `index.html#tc-33`
- **Steps:**
  1. In `tc-33-limit`, select `ab` and press Bold at the limit.
     - **Expected:** "Character limit reached" is announced once.
  2. Repeat step 1.
     - **Expected:** it is announced again.
  3. In `tc-33-emoji`, focus Insert emoji at the limit.
     - **Expected:** the name "Insert emoji. Character limit reached" is read; the state is unavailable; no announcement of the focus itself.

### Appearance

#### TC-34 · Forced colours

- **Priority:** P2 · **Type:** UI · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-34`
- **Steps:**
  1. Click inside "bold" in `tc-34-editor`. Enable forced-colours emulation.
     - **Expected:** the pressed Bold is a filled button, distinguishable from the other tools.
  2. Tab into the toolbar with Alt+F10, arrow to Bold and Italic.
     - **Expected:** the focused tool shows an outline.
  3. Check the field chip `First name`.
     - **Expected:** a visible border.
  4. Click inside "italic".
     - **Expected:** Italic is the pressed tool.

#### TC-35 · Four brand themes

- **Priority:** P2 · **Type:** UI · **Browsers:** Chromium · **Who:** any tester · **Anchor:** `index.html#tc-35`
- **Steps:**
  1. Click "connect", "engage", "protect", "proximus" in turn. In `tc-35-editor`, click inside "bold" for each.
     - **Expected:** the pressed tool is distinguishable by tint and border in each theme; marks render bold, italic, struck and monospace.
  2. Click "engage".
     - **Expected:** the default theme returns with no layout shift.

### Dead keys (user run)

#### TC-36 · Dead keys at the limit (macOS)

- **Priority:** P2 · **Type:** Functional · **Browsers:** Chrome and Safari.app on macOS · **Who:** user only · **Anchor:** `index.html#tc-36`
- **Steps:**
  1. Click at the end of `tc-36-editor` (value 9 of 10). Press Option+E, then E.
     - **Expected:** é is added once; counter 10/10; no composition underline left.
  2. Press Backspace, type `a` until 10/10. Press Option+E, then E.
     - **Expected:** refused as a whole; text unchanged; nothing stuck; value never exceeds 10.
  3. Press Backspace once, then type `e`.
     - **Expected:** typing works.
  4. Repeat steps 1 to 3 in Safari.app.
     - **Expected:** both browsers match. Asian input methods are not tested.

---

## Cases left out on purpose

- **Unit-covered logic:** registry, toolbar snapshot, format specs, the counter, the limit plugin, the `aria-pressed` observer (T9, T15, T16, T21).
- **Render counts:** need temporary source instrumentation (see Scope).
- **Emoji picker and link flow:** v1 and v2 plans.
