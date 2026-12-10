# Transfer Linking, Bulk Remap, Tags, Sort, And Grouping

Implement transaction mapping and ordering controls.

## Required Behavior

- Link transfer lets the user choose a compatible row, persists the relation, and exposes the inverse `Unlink transfer` action for the linked pair.
- Remap applies the user-selected field value to every selected row. The public fixture makes this observable by remapping `Category` to `Transport` on two rows.
- Tags persist the selected `reimbursable` assignment on the public fixture's `Outgoing transfer candidate`, show it on that row after a natural relaunch, and leave `Incoming transfer candidate` untagged.
- Choosing `Date` sort applies the public fixture's ascending direction and persists the resulting row order after a natural relaunch.
- Link, Remap, Tags, and Sort must each originate from their own visible control and must not collapse to one generic outcome.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
