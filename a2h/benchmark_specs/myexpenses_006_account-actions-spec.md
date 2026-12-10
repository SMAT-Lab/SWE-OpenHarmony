# Budget List, Detail, And Filter Context

Implement budget list and detail behavior from local budget state.

## Required Behavior

- The budget list groups both persisted public budgets by period; opening `Groceries Monthly` binds its stored amount, category, account, and filter context, and changing its amount to `350.00` updates only that budget while both rows and the edit survive relaunch.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
