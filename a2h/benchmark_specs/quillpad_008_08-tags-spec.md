# Tag Lifecycle And Note Propagation Workflow

Implement tags as shared note attributes across tag management, tag assignment, note chips, search prefill, and sorted tag lists.

## Workflow Requirements

- Creating and renaming tags updates the Tags list without disrupting existing tags.
- Tapping a tag in management mode opens global Search prefilled with that tag and lists only notes carrying it.
- Opening Tags from a note editor enters assignment mode; tapping a tag toggles membership and updates both the assignment row and the note chip after returning.
- Deleting a tag removes the tag row and cascades by removing that tag association from notes while preserving the notes.
- Tag sort order changes visible ordering and persists when Tags is reopened.

## Page Constraints

- Management mode and assignment mode must share the same tag model.
- Tag deletion must not delete notes.
- Search prefill must use the current tag name after rename.