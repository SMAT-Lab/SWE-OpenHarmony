# Habit List Filters, Sorting, and Preference Persistence

Implement list filtering and sorting behavior backed by stored habits, entries, positions, and preferences.

## Required Behavior

- Enabling Show archived reveals an archived seeded habit; disabling it hides the same stored row again, and both preference states persist across relaunch.
- When every seeded habit is completed today, disabling Show completed hides completed habits and shows No habits left to do.
- Sorting by name orders every seeded row alphabetically and preserves that mode across relaunch.
- Color sorting follows the public fixture color indices and preserves that mode across relaunch.
- Score sorting is descending by the public fixture score field and preserves that mode across relaunch.
- Status sorting derives completion from today's yes/no entries and numerical targets before placing completed habits ahead of incomplete habits, and persists across relaunch.
- Switching back to manual sort restores the exact stored manual-position order and persists that preference.
- Manual dragging changes persisted position data without losing/duplicating rows, and the new order survives relaunch.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Do not hard-code the visible order; it must come from stored habit rows, public score/color fields, today's entry-derived completion status, and persisted list preferences.
