# Sync And Platform-Gated Local State Workflow

Implement the local, observable parts of Quillpad's sync and platform-gated settings while leaving network, storage, widget, alarm, and share-intent effects disabled in the shell.

## Workflow Requirements

- Color scheme fixed choices change and persist; the platform-gated dynamic `System` choice is not exposed in the shell picker.
- Sync provider changes among Disabled, Nextcloud, and File Storage as a local preference; network effects remain dormant.
- New-notes-syncable toggles between Yes and No as a local setting.
- Clearing credentials removes local credential state without contacting a server.

## Page Constraints

- Do not call external network, storage picker, widget host, alarm, or notification services from the shell.
- The required behavior uses local preference summaries, an unavailable dynamic-color choice, and unchanged app data.
