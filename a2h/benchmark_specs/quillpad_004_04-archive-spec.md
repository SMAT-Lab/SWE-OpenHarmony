# Archive Lifecycle And Consistency Workflow

Implement Archive as a real note state, not a separate static list. The workflow spans Archive, All Notes, Deleted, and Search.

## Workflow Requirements

- Unarchive clears the archived flag, removes the note from Archive, returns it to All Notes, and persists after relaunch.
- Delete from Archive moves the note to Deleted under normal retention.
- Hide from Archive suppresses the note unless Show hidden notes is enabled.
- Select All inside Archive selection mode selects every archived row and keeps selection mode active.

## Public Fixture Contract

- A fresh install of the documented `default_notes` fixture contains exactly two visible archived rows: `Old meeting notes` and `Archived reference`.
- `Old meeting notes` is the required seeded lifecycle target for unarchive, delete, and hide scenarios; `Archived reference` is the unrelated second row that makes Select All observable.
- Gold and base start from this same archive fixture. Candidate implementations must mutate the shared store rather than create replacement fixture-only rows.

## Page Constraints

- Archive, All Notes, and Deleted must read from one note store.
- Do not satisfy this task with transient toast messages; the required behavior depends on row membership, editability, persistence, and no-op state stability.
