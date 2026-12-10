# Bookmark Management Workflow

Implement bookmark-management state behind the settings and drawer bookmark surfaces.

## Required Behavior

- `Add bookmark` records a new `Downloads` bookmark result while preserving the bookmark settings page.
- `Edit bookmark` renames the existing `Documents` bookmark to `Documents (edited)`, preserves its `/storage/emulated/0/Documents` path, and keeps the surrounding bookmark controls available after reopening the page.
- `Delete bookmark` removes the `Documents` bookmark result from the local bookmark model without falling back to a placeholder page.
- Running add, edit, and delete in sequence must retain all three observable state changes in the same workflow so later actions prove earlier bookmark mutations were not discarded; bookmark changes must be stored as bookmark data, not transient status text, and must not affect unrelated drawer rows.
