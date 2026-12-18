# TBD — bds-toast: sanitise custom content through the fragment path

**Ticket:** TBD (draft, not in Jira; rename this file with the ID once created)
**Source:** EOA-22749, plan task T26 (found in T3, 2026-12-14); decided 2026-12-17 to ship in its own ticket and pull request
**Suggested project:** EOA · component: `bds-toast` · type: Task

## Summary

`DomPurifySanitizer.sanitize`, used only by `bds-toast`, gets a cleaned string back from DOMPurify and sets `template.innerHTML` to it, which serialises and re-parses the sanitised markup (a mutation XSS surface). The new `sanitizeSync` returns nodes instead.

## What is known

- Low severity: DOMPurify documents `innerHTML` with its output as normal use. This is hardening required by the "sanitize untrusted html" guideline.
- Only call site: `ToastService._verifyCustomContent`. The toast public API must not change.
- `sanitize` loads DOMPurify itself and throws only if the module is missing. It does not check `isSupported`, unlike `sanitizeSync`, which throws when DOMPurify reports it is unsupported. DOMPurify is documented to return its input unchanged when unsupported, so that case would fail open (not run in a browser; read the DOMPurify source to confirm before relying on it).
- Checked 2026-12-17: `ToastService._verifyCustomContent` is the only caller of `sanitize`; the other `.sanitize(` calls in the package are the URL sanitizer.
- Files: `src/utils/dom/sanitizer/html/dompurify.ts`, `ToastService.spec.ts`, `dompurify.spec.ts`.

## Scope

**In:**
- Reuse `sanitizeSync` in `sanitize`; no second DOMPurify call site.
- Specs spy on DOMPurify as supported, because Stencil's spec environment reports it as unsupported.

## Acceptance Criteria

- [ ] `bds-toast` custom content gives the same fragment as today for safe content.
- [ ] Unsafe content is removed; unsupported DOMPurify fails closed.
- [ ] Empty or whitespace content gives an empty fragment.

## Open Questions

- What toast consumers see when DOMPurify is unsupported (an error versus an empty toast).
