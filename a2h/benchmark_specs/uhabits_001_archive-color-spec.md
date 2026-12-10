# Archive Lifecycle and Selection State

Implement the archive/unarchive workflow behind the habit list selection toolbar.

## Required Behavior

- Long-clicking a habit enters selection mode, visually marks the selected card, and exposes state-appropriate toolbar actions.
- Archiving a selected active habit writes the archived flag to the habit store, exits selection mode, and shows an archive confirmation.
- With archived habits hidden, the archived habit is removed from the visible list; enabling Show archived reveals it with archived styling instead of recreating a separate row. Unarchiving the same habit writes active state back to the store, exits selection mode, shows an unarchive confirmation, and keeps the habit visible as active after reload. Selection state must not leak across archive/unarchive transitions or back navigation.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Do not satisfy this workflow with toast-only state; the list content and persisted archived flag must drive the result.