# Todo.txt Edit, Sort, And Archive Workflow

Implement Todo.txt state mutations over the seeded todo file. The shell already renders the Todo tab, task rows, toolbar actions, priority/project/due dialogs, sort controls, and archive action; the missing work is todo.txt parsing and persistence.


## Required Behavior

- Toggle done adds completion prefix/date and toggles back to the exact original active task text, including priority/project/context tokens.
- Choosing a priority writes that priority into the task, and clearing priority removes it.
- Context selection filters to configured extra contexts when the source-device contract requires extras-only behavior.
- Project selection is built from the union of file-derived and extra configured projects and writes the selected project token back to the task.
- Due-date selection writes a due date and clearing it removes the due token.
- Sorting reorders tasks and persists the selected sort order.
- Archiving moves completed tasks out of the active todo file into `done.txt`.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
