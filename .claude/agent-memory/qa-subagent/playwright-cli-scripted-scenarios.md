---
name: playwright-cli-scripted-scenarios
description: How to run a whole manual-QA scenario in one playwright-cli call and the zsh/session pitfalls that silently produce empty output
metadata:
  type: reference
---

`playwright-cli -s=<session> run-code "async page => { ... return {...}; }"` executes the function in the browser context and prints the returned value under `### Result`. Keep the script in a file in the scratchpad and pass it as `run-code "$(cat script.js)"`. Parse the result with `awk '/^### Result/{f=1;next} /^### /{f=0} f'`. One call per engine replaces dozens of per-step round trips.

Pitfalls:
- `run-code` needs the `async page => {...}` function form. A bare statement fails with `SyntaxError: Unexpected identifier 'page'`.
- zsh does not word-split an unquoted variable. `P="playwright-cli -s=x"; $P eval ...` runs nothing and prints nothing, so an empty result can hide a failed command. Write the command out in full, or define a shell function inside the same Bash call (functions do not persist across calls).
- A `sed -i` with a multi-line or special-character pattern can fail and short-circuit a `&&` chain. Rewrite the whole helper file with the Write tool instead.
- Toggle triggers are not idempotent across separate calls. A click in one call followed by a click in the next toggles twice and looks like a defect. Track open/closed state explicitly before each click.
- Safari/WebKit does not move focus to a `<button>` on mouse click (`document.activeElement` stays `BODY`). Chromium moves it to the button. Account for this when asserting focus after clicking an external control.
- `:popover-open` in `querySelectorAll` finds managed popovers in light DOM across the whole editor, which is simpler than inspecting host attributes.

**Why:** the T30 run (2026-12-16) hit each of these and wasted several rounds before the cause was clear.
**How to apply:** for any multi-step QA case, write one `async page => {}` script that logs a record per step and returns the array; check the output file for `### Error` before trusting results.
