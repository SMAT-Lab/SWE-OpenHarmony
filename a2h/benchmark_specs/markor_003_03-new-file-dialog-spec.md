# Create File And Folder Workflow

Implement the create workflow that connects the notebook FAB, NewFileDialog validation, file/folder writes, no-overwrite integrity, and post-create list refresh.


## Required Behavior

- Confirming a new Markdown filename creates the corresponding empty file on disk.
- Confirming a filename that already exists with non-empty content must not overwrite it.
- Creating a folder from the dialog writes a directory and refreshes the notebook list.
- Cancelling the dialog dismisses it without writing files or folders.
- Saving with no explicit name creates a timestamp-style default name instead of failing silently. Changing file type synchronizes extension/template state before creation.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
