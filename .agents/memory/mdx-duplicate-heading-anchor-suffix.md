---
name: mdx-duplicate-heading-anchor-suffix
description: "A duplicated MDX heading gets -1 appended to its generated id, which breaks [x](#x) links. Rename the second heading. Story source transforms and story-level parameters.docs.source can duplicate the Show code fields script."
---

# Duplicate MDX headings change the anchor id

When two headings in an MDX page have the same text, the second gets `-1` appended to its generated id. Any `[x](#x)` link to it then breaks. Rename the second heading.

**Related Storybook source issue (EOA-21589):** a `defaultSourceTransform` together with a story-level `parameters.docs.source` duplicated the `fields` script in the Show code panel. Stories that set an explicit `/* HTML */` source keep one copy.

Related: `storybook-source-snippet-non-primitive-props.md`.
