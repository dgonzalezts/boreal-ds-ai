---
name: playwright-cli-bds-selectors
description: playwright-cli selectors and eval patterns that work against bds-list-menu items and light-DOM bds-text-editor (role=menuitem, not text-is; single-quoted style attribute for quoted font families)
metadata:
  type: reference
---

- In `playwright-cli click`, `bds-list-menu-item:text-is('X')` fails (no match) because the item text lives in a shadow root. Use `role=menuitem[name="X"]` instead; it resolves and clicks.
- `bds-text-editor` renders in light DOM (no shadowRoot). Triggers are `#<id> button[aria-label^="Font:"]` and `button[aria-label^="Size:"]`; the trigger text is the current value or "Default font"/"Default size".
- Selecting text for a menu action: a Range over the text node via `createTreeWalker(SHOW_TEXT)` then `selection.addRange` works and survives clicking the trigger and the menu item.
- Building test HTML with quoted families (`font-family:"Comic Sans MS",cursive`) inside a `style="..."` attribute breaks the attribute. Use single-quoted `style='...'` in the JS string.
- `playwright-cli` snapshot/console/.playwright-cli output lands in the cwd of the command; run it from the repo root and delete `.playwright-cli` at teardown.
- Setting `editor.value` programmatically does not reset the user's caret; place the caret with a Range after a 300 ms wait.

Why: discovered during the EOA-22749 T11 Font/Size re-run. How to apply: use these selectors for any bds-text-editor or bds-list-menu browser check.
