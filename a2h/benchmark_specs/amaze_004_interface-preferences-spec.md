# Interface Display Preferences Workflow

Implement local interface-display preference state for list visibility, thumbnails, and row size display.

## Required Behavior

- Tapping `Show Hidden Files and Folders` toggles the stored preference from disabled to enabled and shows the enabled summary immediately.
- Tapping `Show Thumbnails` toggles thumbnail loading from enabled to disabled without changing unrelated rows.
- Tapping `Show Sizes` toggles visible size display from enabled to disabled without navigating away.
- Follow-up preference changes must preserve earlier row state on the same interface settings surface and after reopening the interface settings route. The hidden-files preference must be stored in the same local settings model used by the file-list shell; implementations should not handle it as a transient toast-only action.
