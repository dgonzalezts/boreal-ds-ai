---
name: dynamic-import-failure-retained-by-browser
description: "After a failed dynamic import(), Retry in the same page makes no request and a native import() of the same URL rejects at once. Reload or use a different URL. Playwright requests lists only failed requests."
---

# A failed dynamic `import()` is kept by the browser

After a dynamic `import()` fails (abort, 500, 404 or wrong content type), a Retry in the same page does not re-request the URL. A native `import()` of the same URL rejects immediately. A reload or a different URL (`?x=1`) loads.

**Evidence (EOA-21589, emoji data chunk).** Chromium, WebKit and Firefox all behaved the same, with or without server headers. The loader's own cache-delete is correct. A first investigation reported recovery, but a head-to-head of 40 runs per browser did not reproduce it.

**Trap:** `playwright-cli requests` lists only failed requests, so the successful retry looks absent. Use `page.on('request')` or `performance.getEntriesByType('resource')` to see it.

**Decision:** Retry is kept and documented. The fix is a reload, so the UI tells the user to reload rather than promising a retry.

Related: `stencil-dev-server-stale-lazy-chunk.md` (a stale chunk gives false verification results) and `playwright-webkit-is-not-safari.md`.
