# Main List Selection Workflow

The HarmonyOS UI shell already exposes the Quillpad note list, context sheet, toolbar overflow, and selection actions. Implement the local state transitions behind the list so one selected note can move through the complete expected lifecycle.

## Workflow Requirements

All selection actions below begin by long-pressing a visible normal note and must mutate the real note record, not only the current view.

- Pin / Unpin updates the note's pinned flag and makes pinned notes float ahead of the active sort order.
- Archive removes the note from All Notes and makes it visible in Archive.
- Delete removes the note from All Notes and makes it visible in Deleted, respecting the configured retention branch.
- Hide removes the note from the visible list until Show hidden notes is enabled.
- Duplicate creates a separate copy whose title and content are independent of the original. Selection overflow actions must be the action source; opening menus alone must not count as completion.

## Page Constraints

- Preserve the aligned list UI, drawer navigation, context sheet, selection toolbar, and back behavior.
- Outcomes must be observable through list membership, ordering, counts, or persisted state after returning to the list.
- Platform-only actions stay disabled unless a local observable outcome is explicitly required.
