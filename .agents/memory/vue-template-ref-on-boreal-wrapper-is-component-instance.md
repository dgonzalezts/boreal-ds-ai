---
name: vue-template-ref-on-boreal-wrapper-is-component-instance
description: "In Vue a template ref on a Boreal wrapper is the Vue component instance, not the custom element. Stencil methods live on ref.value.$el."
---

# Vue template refs on Boreal wrappers point at the component instance

In a Vue template, `ref="x"` on a Boreal wrapper resolves to the Vue component instance. Stencil methods such as `setFocus()` are on the custom element, so call them through `ref.value.$el`.

**Evidence (EOA-21589):** calling `ref.value.setFocus()` failed in the Vue demo while the same code worked in plain HTML.

Related: `vue-vmodel-reads-property-not-event-detail.md`.
