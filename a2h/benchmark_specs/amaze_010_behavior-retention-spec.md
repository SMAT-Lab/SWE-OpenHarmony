# Behavior Retention And Archive Destination Settings

Implement behavior-preference state that affects retained paths, retention values, cache defaults, and archive extraction destination.

## Required Behavior

- Tapping `Remember paths` changes the stored preference from enabled to disabled and shows the disabled summary immediately.
- Tapping `Retention days` cycles the value from `30 days` to `60 days` while keeping the behavior page open.
- Tapping `Clear cache` records that default file-opening choices were cleared and shows `Defaults cleared`.
- These updates remain independent through follow-up actions; later cache or retention changes must not erase the remember-paths state.
- Tapping `Archive Extract Folder` updates the selected archive extraction destination to `/Download`.