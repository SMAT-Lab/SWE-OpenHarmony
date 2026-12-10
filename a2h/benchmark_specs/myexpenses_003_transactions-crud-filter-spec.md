# Transaction CRUD, Void/Undelete, And Filter Reload

Implement transaction create/edit/delete/undelete/filter as one workflow.

## Required Behavior

- New Transaction opens the Expense save state and keeps the transaction form bound to local account data.
- Opening the seeded Market transaction enters edit/save state for that same row rather than creating an unrelated row.
- Deleting a transaction opens confirmation and then removes or voids only the selected row; the visible `Undo` action restores that same row.
- Search opens the local filter state and keeps the transaction list/report reload path reachable.
- Relaunching the transaction workflow preserves seeded list data and the local filterable transaction model.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
