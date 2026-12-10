# Checklist Creation, Item State, And Reorder

Implement the full checklist editor workflow.

## Required Behavior

- Make List accepts a distinct title and item, Add Item appends the item, and saving inserts one persisted checklist whose title/item remain separate after relaunch and reopen.
- Deleting a saved item removes it from the checklist model and keeps it absent after saving.
- Toggling a saved item updates its checked state and preserves that state after saving and reopening.
- Editing a saved item's text replaces the same item instead of adding a duplicate.
- Pressing Next from an item appends or focuses a new unchecked item without overwriting the previous item.
- Dragging saved items changes their order and preserves that order after saving and reopening.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
