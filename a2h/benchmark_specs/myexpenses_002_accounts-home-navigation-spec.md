# Account Selection, Edit, Create, And Delete

Implement account-level state transitions.

## Required Behavior

- Selecting an account changes the active account, balance, transaction list, and account-scoped actions, while switching back restores the original account context.
- Creating a non-empty account inserts one persisted local account, while an empty label remains on the form and creates no row.
- Editing an account updates that same persisted account instead of inserting a second account.
- Confirmed deletion removes only the selected account, returns to a valid remaining account, refreshes its balance/list, and persists after relaunch.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
