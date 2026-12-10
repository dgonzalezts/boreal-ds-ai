---
name: text-editor-toolbar-divider-syntax
description: bds-text-editor toolbar divider is a standalone "|" list entry, so "emoji,link|fields" is an unknown token; plan scenarios must use "emoji,link,|,fields"
metadata:
  type: project
---

The `toolbar` prop of `bds-text-editor` is a comma-separated list. `|` is a divider only when it is its own entry (`emoji,link,|,fields`). `emoji,link|fields` is parsed as one unknown token `link|fields`, so it renders only Emoji and logs `Unknown toolbar tool "link|fields" is ignored.` The same parser exists on `develop` (`parseToolbar`, `.split(',')`), so this is not a regression.

**Why:** Found in EOA-22368 T3 manual QA (2026-12-09). The plan's scenario string `'emoji,link|fields'` expected a divider and a Fields button, but neither renders.

**How to apply:** Write divider scenarios as `emoji,link,|,fields` in playground markup and plan checklists. When a scenario lists `|` inside a token, check the parser before reporting a toolbar bug.
