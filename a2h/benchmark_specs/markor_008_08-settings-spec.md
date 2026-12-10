# Settings Preference And Downstream Rendering Workflow

Implement settings writes and downstream preference/rendering effects.


## Required Behavior

- Selecting a notebook folder updates the visible notebook-folder summary.
- The selected notebook folder is persisted to the settings preference backing store and the settings route remains stable after the picker closes.
- Selecting a theme persists the chosen theme value so a relaunch observes the new preference.
- Selecting the Solarized color preset updates the visible preset summary and keeps that choice separate from theme selection.
- Toggling the highlight master switch persists and updates the rendered switch state after relaunch.
- Enabling preview-first changes the downstream editor open mode for Markdown files.

## Non-Scored Shell Contract

- Backup settings and Restore settings remain visible but disabled with the public `Unavailable on this platform` summary when no document picker is available; using either fallback must not navigate away from Settings or mutate unrelated preferences.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
