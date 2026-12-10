# Habit CRUD, Validation, and Persistence

Implement the full habit lifecycle behind the existing uHabits screens. The shell already provides the main list, habit type dialog, edit form, selection toolbar, detail screen, and confirmation dialogs; the missing work is persistent mutation and validation.

## Required Behavior

- An empty yes/no name is rejected without changing unrelated rows; entering a valid name then creates one persisted yes/no habit that remains after relaunch.
- An empty measurable target is rejected without creating a row; entering a valid target/unit then creates one persisted numerical habit whose detail shows those stored fields after relaunch.
- Cancelling an existing-habit edit preserves the original fields, while saving a later name edit updates that same persisted habit without inserting another row.
- Cancelling deletion keeps the selected habit; confirming a later deletion removes that same habit from the persisted store and keeps it absent after relaunch.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- The same persisted habit store must feed list, edit, and detail screens; local-only form state is insufficient.
