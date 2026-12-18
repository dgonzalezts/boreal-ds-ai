---
name: puppeteer-cdp-force-pseudo-state-measure-existing-dev-server
description: Read-only way to measure live computed styles per hover/focus/active state against an already-running dev server (no new server)
metadata:
  type: reference
---

Pull real per-state computed styles without starting a server: reuse the dev server already listening (check `lsof -iTCP -sTCP:LISTEN`, it served the playground on :3333), launch the package's own `puppeteer` (`packages/boreal-web-components/node_modules/puppeteer`) via `.agents/scripts/with-node.sh node <script>` (plain `fnm use` fails in the Bash tool: no version in dotfiles).

**Why:** a reference pass needs measured values (button widths, row count, pressed+hover vs pressed+focus colours, leak behaviour of page rules) and "do not start dev servers" still allows reading an existing one.

**How to apply:** (1) inject `* { transition: none !important }` first, otherwise `bds-button`'s 0.3s surface transition makes computed reads return mid-transition transparent values; (2) force states with a CDP session: `DOM.getDocument` + `DOM.querySelector`, then `CSS.forcePseudoState {nodeId, forcedPseudoClasses: ['hover','focus','focus-visible']}`; `active` works the same; (3) a bds-button inner `click()` from `page.evaluate` may not open Source; use `page.mouse.click` at the button's rect, and never dispatch two clicks (toggles twice); (4) set `document.body.setAttribute('data-theme', t)` to switch themes (playground default is engage); (5) set an editor's `value` to a fixture with h1-h3/hr/size-mark spans to measure content styles, and append a `<style>` with `h3{margin-top:32px}` to prove page-rule leaks. Scripts used lived in the job tmp dir, not the repo.
