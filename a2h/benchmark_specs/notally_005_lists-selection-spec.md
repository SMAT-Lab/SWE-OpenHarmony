# Note Label Assignment From List And Editor

Implement note-label assignment across selected-note action mode and editor label picker.

## Required Behavior

- Selected-note action mode opens the label picker; unchecking Work removes only that note from the Work-filtered list and persists across relaunch.
- The editor toolbar opens the picker without replacing the editor with the static Labels page, and Back restores the same title, body, and toolbar context.
- Adding and selecting a unique label inside the editor picker persists both label and assignment, and its filtered list contains only the assigned note.
- Assigning Work to the public checklist is scoped to that checklist, preserves both note bodies/items, and remains visible through the Work filter after relaunch.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
