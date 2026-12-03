---
name: browser-qa-playwright-caret-click-and-host-quirks
description: "Playwright Home moves the caret to offset 0 on macOS Chromium only; a scripted .click() on a bds-button host does not emit bdsClick (click the inner button); the .popover query matches the emoji popover first when both exist."
---

# Playwright quirks in Boreal DS browser QA

- **`Home` key.** On macOS Chromium, `Home` moves the caret to offset 0. WebKit and Firefox do not. Place the caret with arrows, Meta+Arrow or a click.
- **Host click.** A scripted `.click()` on a host `bds-button` does not emit `bdsClick`. Click the inner `button`.
- **Popover selectors.** On the editor playground a `.popover` query matches the emoji popover first when both tools exist. Scope the selector.
- **Zsh.** Unquoted variables do not word-split in zsh; see `agent-shell-zsh-no-wordsplit-and-silent-grep-pipelines.md`.

Related: `playwright-webkit-is-not-safari.md`.
