# Habit Edit Fields

Implement edit-form behavior that persists the editable habit fields exposed by
the HarmonyOS shell.

## Required Behavior

- Saving the edit form persists question and notes to the selected habit, and the detail page renders those values after leaving and reopening the form.
- The saved question is rendered on the selected habit's detail page rather than only retained in the edit form.
- Saved notes remain attached to the same habit after leaving and reopening the edit workflow.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- The grey, non-clickable Reminder and Days labels in the supplied shell are
  platform-gap placeholders and are outside this task; tests must not treat
  them as interactive time/day pickers.
