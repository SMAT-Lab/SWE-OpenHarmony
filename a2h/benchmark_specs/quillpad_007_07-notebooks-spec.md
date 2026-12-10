# Notebook Lifecycle, Filter, Validation, And Search Workflow

Implement notebooks as first-class note attributes shared by the notebook management page, drawer, filtered note lists, no-notebook view, and global search.

## Workflow Requirements

- Creating a notebook adds it to the management list and drawer.
- Renaming a notebook updates the management list, drawer row, filtered note view, and the notebook name used by search; the filtered view contains only notes assigned to that notebook.
- Empty and duplicate notebook-name submissions use the same validation path as the management dialog and preserve existing notebooks.
- Deleting a notebook removes the notebook but preserves child notes with their notebook cleared; those notes remain visible in All Notes and belong to the no-notebook/default grouping.
- Searching by notebook name returns notes assigned to that notebook and excludes unrelated notes.

## Page Constraints

- Notebook changes must propagate globally through shared note attributes.
- Do not implement a notebook-only view that diverges from All Notes, drawer, or Search.
