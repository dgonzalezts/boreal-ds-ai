---
name: bds-text-editor-html-format-spec-seams
description: Seams and mock-doc artifacts for unit-testing the bds-text-editor html format, Source view, colour/alignment tools (lazy load, stubbed sanitizer, pending/failed states)
metadata:
  type: project
---

Real DOMPurify is unsupported in mock-doc (`sanitizeSync` throws "HTML handler is not supported in this environment"), so specs that mount an html editor must stub the cleaner.

- **Cleaner stub:** `jest.spyOn(cleanModule, 'createHtmlCleaner')` returning `html => template.innerHTML` fragment (mock-doc `<template>.content` parses fine with ProseMirror `DOMParser`). Lives in `__test__/bds-text-editor.html.test-utils.ts` (`useStubbedHtmlClean`, `mountHtmlEditor`); reuse it, do not re-roll per spec. `jest.mock` is not hoisted in Stencil's Jest, but `spyOn` on a TS-compiled `export function` works.
- **Pending/failed load, order-independent:** the html factory is module-cached, so only the first load per file is observable. Spy `formatsModule.resolveLoadedFormat` (return undefined) and `formatsModule.loadFormatModule` (gate promise / `mockRejectedValueOnce`). Registry retry/sharing is tested apart with `jest.isolateModules` + `jest.requireActual` (`formats/__test__/html-loading.spec.ts`).
- **Real `BdsButton` host has no `label` attribute:** find rendered tools by inner `button[aria-label]` (`pressRenderedTool`). Registered `bds-textarea` exposes `.label`/`.value` as properties.
- **Textarea focus:** spy on `Object.getPrototypeOf(document.createElement('textarea')).focus` to assert Source focus hand-offs.
- **Unset Font trigger reads "Font: undefined"** in mock-doc (no `fontFamily` in `getComputedStyle`); environment artifact.
- **Format switch reinterprets the value string** (html to whatsapp/text leaves markup as literal text); marks serialize in schema order (`<u><strong>`), not press order; a disabled editor disables ALL toolbar buttons including Source.
- **Pure vnode specs:** `tools/__test__/render-context.test-utils.ts` (`renderTool`, `recordingContext`, `setPlatform` via `jest.spyOn(navigator, 'platform', 'get')`); `PopoverToolController` in pure specs needs `refresh`/`dismiss` spied (`refresh` calls `forceUpdate`).
- **Console noise:** real-toolbar keyboard tests log "Icon-only button detected"; use `suppressConsoleInfo()`.
- `npx stencil test ... --coverageReporters=text` alone fails ("coverageReporters.forEach is not a function"); pass the flag twice (e.g. `text` and `json-summary`).

Promotion candidates for `.agents/memory/`: the `createHtmlCleaner` seam plus the `formatsModule` spy and `isolateModules` pattern for lazily loaded formats. See [[stencil-no-native-mutationobserver-functional-double-needed]] for the related missing-observer limits.
