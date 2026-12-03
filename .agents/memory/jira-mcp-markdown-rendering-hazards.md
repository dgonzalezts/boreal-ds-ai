---
name: jira-mcp-markdown-rendering-hazards
description: "Jira MCP markdown: plain KEY-123 tokens auto-link to /browse (escape the hyphen as TC\\-01); inline code with braces or asterisks breaks; nested numbered lists under bullets do not render; comments cannot be deleted; check output with expand=renderedFields."
---

# Jira MCP markdown rendering hazards

Verified through `expand=renderedFields` (EOA-21589):

- **Auto-links.** Any plain `[A-Z]+-\d+` token (`TC-01`, `UTF-16`) becomes a `/browse/<KEY>` link. Escape the hyphen as `TC\-01` to render plain text. Backticks also prevent it but change the format.
- **Code spans.** Inline code containing `{`, `}` or `*` breaks. Write `{{...}}` and bold as plain text with `\{ \} \*`. Keep spaces outside a code span: spaces just inside make adjacent spans merge.
- **Lists.** A numbered list nested under a bullet does not render as a list. Flatten it.
- **Length.** A description of about 38k characters was accepted; the 32k limit did not apply.
- **Deletes.** There is no comment-delete tool. Edit the comment to a pointer line.
- **Large bodies.** The code-mode sandbox can fetch `http://localhost:<port>`. Serve the markdown with `python3 -m http.server`, and do not clean up the server in the same parallel call as the fetch.
