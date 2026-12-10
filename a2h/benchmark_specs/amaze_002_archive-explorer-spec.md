# Archive Browse Select Extract Workflow

Implement selection and extraction behavior inside the public `sample.zip` archive surface. Reaching that surface and rendering its neutral entries belong to the UI shell contract.

## Required Behavior

- `Select all` updates the archive selection model for all three public entries.
- After `Select all`, archive chrome and the current `archive-folder`, `resume.txt`, and `notes.txt` entries remain visible.
- `Extract selected` opens an archive extraction confirmation for the selected entries.
- `Whole-archive extract` opens the full-archive confirmation path; confirming returns to the parent file-list surface without leaking archive-only entry rows into the root list or changing unrelated root files.
