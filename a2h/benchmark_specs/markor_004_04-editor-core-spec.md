# Editor Persistence, Search, And Format Workflow

Implement editor persistence, search, format state, and manual save behavior behind the existing editor UI.


## Required Behavior

- Opening a file restores its per-path format state, including the checked Markdown/Plain Text radio state in the format submenu.
- File-local format and word-wrap choices remain scoped to the selected path and do not leak into another seeded document.
- Manual Save writes even one-byte editor content to the backing file.
- Word-wrap toggles are stored per path and are reflected when the file is reopened.
- Switching the editor format to the visible `To-Do` option changes the checked format state and rebuilds the action toolbar with Todo actions.
- The in-editor search panel reports real match counts for the current document content.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
