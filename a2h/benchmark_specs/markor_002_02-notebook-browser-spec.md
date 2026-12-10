# Notebook File Lifecycle Workflow

Implement the notebook workflow over the seeded file tree. This instance merges browsing, selection, delete, rename, favourite, sort, search, and move behavior into one file-backed business task.


## Required Behavior

- Confirming delete removes the selected file from both filesystem and visible list.
- Renaming a selected file writes the new path, preserves file content, removes the old path, and refreshes the visible list.
- Adding a file to favourites persists across reload and appears in the Favourites virtual folder.
- Sorting the folder reorders the visible rows and preserves the selected folder-local order.
- Searching within the folder returns only matching files.
- Select-all must mark every visible row and report an exact selected/total count; clear-selection must empty the selection or leave selection mode.
- Moving a selected file into a destination folder removes it from the source list and writes it at the destination path. Every filesystem mutation must survive leaving and re-entering the notebook route.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
