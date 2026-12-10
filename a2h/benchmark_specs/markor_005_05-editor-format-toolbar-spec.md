# Markdown Editing Transformation Workflow

Implement Markdown/common toolbar actions that mutate editor text.


## Required Behavior

- Bold surrounds only the current selection/current line with Markdown bold markers and preserves neighbouring text.
- Repeating Bold on the same selection toggles the bold markers back off.
- Checkbox toggling changes unchecked and checked Markdown task markers bidirectionally.
- Heading and ordered-list actions mutate only the active line and preserve neighbouring document text.
- Indent/de-indent actions preserve list integrity; if affected ordered-list siblings are renumbered, their numbering remains consecutive.
- Line duplicate, delete, and move actions perform exact line-level text mutations.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
