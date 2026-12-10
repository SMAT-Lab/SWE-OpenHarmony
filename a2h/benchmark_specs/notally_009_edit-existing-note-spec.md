# Saved Text Note Editing

Implement saved text-note row binding and edit persistence.

## Required Behavior

- Changing the seeded note title and saving updates that same persisted note, preserves its body, and leaves the old title absent after relaunch and reopen.
- Changing the seeded note body and saving preserves its title while storing the new body on the same persisted note after relaunch and reopen.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
