---
name: stencil-mock-doc-no-fragment-queryselectorall
description: Stencil's mock-doc has no DocumentFragment.querySelectorAll, so the bds-text-editor html format's clean/parse cannot run in a newSpecPage spec
metadata:
  type: reference
---

`mock-doc` (the Stencil spec DOM) does not implement `DocumentFragment.querySelectorAll`. The html format's `clean` (and therefore `formatModule.parse`) calls it, so any `newSpecPage` spec that mounts `bds-text-editor` with `format="html"` and then loads, opens Source view, or parses a value fails at mount.

Found while implementing the Source view: a scratch spec of open, edit, return, over-limit refusal and discard failed at mount for this reason and was deleted, so the Source flows had only manual QA.

How to apply: before writing component specs for the html format or Source view, decide between running those specs in a jsdom-style environment, or stubbing `clean` (and checking nothing else in the path needs fragment queries). Pure specs of `clean`/`parse` themselves need the same decision. Related: [[bds-text-editor-pure-format-and-tool-specs]], [[stencil-mock-doc-focus-dispatches-no-focusin]].
