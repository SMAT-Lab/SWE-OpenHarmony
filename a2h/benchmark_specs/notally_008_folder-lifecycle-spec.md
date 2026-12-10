# Folder Lifecycle: Archive, Delete, Restore, And Purge

Implement folder transitions across Notes, Archived, and Deleted. Folder changes must update the note store and every folder surface, not only close a menu or show a temporary message.

## Required Behavior

- Deleting a selected note removes it from Notes, moves the same title/content into Deleted, and preserves that folder transition after relaunch.
- Delete all in Deleted permanently removes the moved note and keeps it absent from both Deleted and Notes after relaunch.
- Archiving a selected note removes it from Notes, preserves its title/content in Archived, leaves unrelated Notes intact, and persists after relaunch.
- Delete forever permanently removes the selected Deleted row and must not restore it through back navigation or relaunch.

## Public Fixtures

- The public shell may expose a neutral `Deleted Sample Note` row in Deleted for purge/delete-forever setup. This fixture is only a precondition for Deleted-folder actions and is not evidence that an implementation moves active Notes into Deleted.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
