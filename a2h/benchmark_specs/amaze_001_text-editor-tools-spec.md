# Text File Editor Tools

Implement the editing, saving, search navigation, and monospace behavior inside the public `readme.txt` editor surface; default-entry reachability and editor chrome belong to the UI shell contract, while cross-surface and process-relaunch continuity are covered separately.

The workflow remains scoped to the current editor; unrelated files and cross-surface state are outside this spec.

## Required Behavior

- Editing the public buffer changes its observable text value and exposes an unsaved or modified state.
- `Save` writes the edited buffer to the local file reference, clears the modified state, and keeps the same editor surface and edited text available.
- `Find` opens an in-editor search overlay only after the action is invoked.
- Searching the public `resume` fixture text and pressing `Next result` advances to a different match without leaving the editor.
- `Monospace font` changes the editor font mode without leaving the editor and exposes the control's selected state through accessibility metadata.
