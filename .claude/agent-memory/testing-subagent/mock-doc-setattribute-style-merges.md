---
name: mock-doc-setattribute-style-merges
description: mock-doc's setAttribute('style', ...) merges into existing properties instead of replacing, so style-rewriting code (bds-text-editor html clean) needs a replacing shim in specs; fragment.querySelectorAll does work on template.content
metadata:
  type: reference
---

In mock-doc, `element.setAttribute('style', v)` merges the declarations into the element's current style (`color:red;font-size:20px` then `setAttribute('style','color:#ff0000')` reads back `color: #ff0000; font-size: 20px;`); only `removeAttribute('style')` clears. Code that rewrites a style from a filtered set (`createHtmlCleaner` in `bds-text-editor/formats/html/clean.ts`) therefore looks like it keeps rejected properties.

How to apply: use `useReplacingStyleWrites()` from `formats/html/__test__/clean.test-utils.ts` (spies the mock element prototype `setAttribute`, removing `style` first; fetch the original with `Reflect.get<Element, 'setAttribute'>(...)` to satisfy `unbound-method`). Read results with `declarationsOf(element)` since mock-doc re-serialises as `prop: value;`.

Corrects [[stencil-mock-doc-no-fragment-queryselectorall]] for plain specs: `template.content.querySelectorAll` works here (the 2026-12 probe cleaned a fragment fine); the corpus runs in plain specs with an identity sanitizer (`{ sanitizeSync: html => fragmentOf(html) }`). Only the payload `null bytes in tag names` throws in mock-doc's HTML parser.
