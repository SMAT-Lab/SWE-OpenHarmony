# Share-Into Append And Reload Workflow

Implement share-target formatting and destination side effects.


## Required Behavior

- When format-link is enabled for a shared URL, the appended content is converted into Markdown-link form.
- Choosing an existing target file appends the formatted shared content without replacing prior file content, so the result survives reload from storage.
- Choosing QuickNote appends to the existing quicknote file instead of replacing it.
- Choosing To-Do appends a dated todo entry to the existing todo file.
- If clipboard integration is unavailable in the HarmonyOS shell, choosing Clipboard exposes a visible unavailable/unsupported fallback and must not append the draft to QuickNote, To-Do, or a notebook file.

## Non-Scored Shell Contract

- The default-entry path More -> Share into opens a public draft editor that accepts text and returns to Main with Back; scored destination methods reuse this as setup preflight.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
