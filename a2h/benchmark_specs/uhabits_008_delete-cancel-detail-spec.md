# Detail History, Edit Binding, and Deletion

Implement the action workflow behind the uHabits detail screen. The shell already renders the detail route, history card, overflow menu, edit route, and delete confirmation; the missing work is binding those actions to the selected habit and its entry history.

## Required Behavior

- Tapping the history card opens the history editor dialog for the selected habit, not a generic calendar.
- Changes made from the history editor update only the selected habit's entry history, survive a normal app relaunch, and remain visible when that habit's history editor is reopened.
- Choosing Edit from the detail menu opens the existing-habit edit form bound to the same habit, not the create form. Deleting from the habit detail screen removes the habit after confirmation, returns to the list, and the deleted habit remains absent after the list is reloaded.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Do not implement detail actions as standalone toasts; they must target the currently opened habit.
