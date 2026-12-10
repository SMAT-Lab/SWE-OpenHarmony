# Settings-Driven Rendering Workflow

The HarmonyOS shell already renders Settings rows, choice dialogs, the note list, and editor surfaces. Implement preference persistence and make the visible note/editor rendering react to those preferences.

## Workflow Requirements

- Layout mode switches between grid and list and remains active after the list is reopened or the app is relaunched.
- Default note sort changes the All Notes order while pinned notes still remain first.
- Editor font size, default editor mode, show-date, date format, and time format update Settings summaries and affect the editor view where applicable.
- The move checked items preference changes checklist behavior: with movement enabled, checking a task moves it to the completed section; with movement disabled, task order is preserved.
- Each preference must be stored as app state rather than a one-frame UI label.

## Page Constraints

- Preserve the existing Settings layout and dialogs.
- Do not shortcut by hardcoding summary text without updating the backing preference state.
- Tests may relaunch the app to verify persistence.