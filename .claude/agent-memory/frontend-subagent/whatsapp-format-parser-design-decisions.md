---
name: whatsapp-format-parser-design-decisions
description: bds-text-editor whatsapp format (EOA-22368 T11): nearest-closer pairing, code spans first, no \p regex, field = word char; fuzz-verified invariants
metadata:
  type: project
---

`formats/whatsapp.ts` pairs markers opener-first (leftmost opener takes the nearest eligible closer at index >= opener+2), not with a stack: the stack form pairs `see ~user and ~tilde~ done` wrongly (the middle `~` opens), the opener-first form strikes `user and ~tilde` as WhatsApp does. Backtick spans are resolved first and are verbatim (isolated single backticks only, so three backticks stay literal); markers inside them are excluded from every other candidate list. A pair whose content is entirely code stays literal (code excludes bold, so the markers would otherwise vanish).

**Why:** Firefox >= 67 is a declared target and `\p{...}` needs 78, so word/punctuation is an explicit range table (`PUNCTUATION`, all surrogates count as boundary so emoji are boundaries). A field atom counts as a word character at boundaries.

**How to apply:** a 20,000-string fuzz over `* _ ~ \` a b space . {{1}} \n ( 1` showed serialize(parse(serialize(parse(x)))) is always stable, and removing marker characters from input and output gives identical strings (no non-marker character is ever lost). Differences from the input are only nesting-order normalisation, adjacent same-mark merging and code-wrapped marks.
