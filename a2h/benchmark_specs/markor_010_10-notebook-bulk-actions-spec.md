# Notebook Selection Edge Cases

Implement the two notebook selection edge cases not covered by the broader file-lifecycle workflow. The shell already renders row selection, delete confirmation, and virtual-folder controls; the missing work is their state-preserving behavior.


## Required Behavior

- Cancelling the delete confirmation keeps the selected file and leaves the filesystem unchanged.
- Long-pressing the notebook FAB cycles through the virtual folder view without corrupting the previous real folder state.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
