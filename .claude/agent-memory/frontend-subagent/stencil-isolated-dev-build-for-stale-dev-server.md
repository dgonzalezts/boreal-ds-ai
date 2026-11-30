---
name: stencil-isolated-dev-build-for-stale-dev-server
description: When the shared stencil --watch server serves a stale hashed chunk and must not be restarted, verify via a one-off isolated dev build with its own config, cacheDir and output dir served by python http.server
metadata:
  type: reference
---

A temporary `stencil.t26.config.ts` in the package (spreads the base config; `cacheDir: '.stencil-t26'`; a `www` target with `dir: 'www-t26'` and an ABSOLUTE `copy.src`; plus a `dist` target, because `www` alone fails with "declarationMap needs declaration") built with `stencil build --dev --config <file>` (about 8 s) yields friendly-named, fresh chunks. Serve it with `python3 -m http.server <port>` from the output dir and make the Playwright URL overridable. Delete the config and `www-t26`, `dist-t26`, `loader-t26`, `.stencil-t26` afterwards.

**Why:** the shared dev server's hashed `p-*.entry.js` stayed at an old mtime while only the friendly-named file updated (EOA-21589 T26), so the browser ran old code; restarting the server was not allowed.

**How to apply:** check `performance.getEntriesByType('resource')` first; if the loaded hashed file lacks a marker present in the friendly one, use this instead of restarting. Related: [[stencil-dev-server-stale-chunk-symptom-catalog]].
