# Trash Restore And Delete-Forever Workflow

Implement Deleted/Trash as a real lifecycle state with confirmation, restore, permanent deletion, and retention display.

## Workflow Requirements

- Empty bin requires confirmation; Yes permanently removes all deleted notes and No leaves them unchanged.
- The retention indicator reflects the configured deletion-time preference.
- Opening a deleted note shows the view-only editor with no editable normal-editor affordances; its Restore action clears the deletion flag, returns the note to its prior visible list, and persists after relaunch.
- Delete permanently hard-deletes the selected note, does not move it elsewhere, and remains irreversible after relaunch.
- Hide in Deleted suppresses the row while preserving deleted state.
- Select All inside Deleted selection mode selects every deleted row.

## Page Constraints

- Trash operations must mutate shared note state; count changes and row membership are the primary behavior check.
- Restore and permanent deletion must survive a natural relaunch without fixture reinjection.
