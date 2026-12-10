# Backup Attachment Strategy Preference

Implement the local backup attachment strategy preference while keeping unavailable platform I/O controls as public shell infrastructure.

## Workflow Requirements

- Selecting `Skip attachments` immediately replaces the public `Backup everything` summary.
- The selected backup attachment strategy persists after a natural relaunch and return to Settings.
- The strategy can be changed back to `Backup everything`; the reversal persists without changing the public deletion-retention preference or seeded notes.

## Non-Scored Shell Contract

- Create backup and Restore rows remain visible but are exposed as disabled controls while no document picker is integrated; local notes remain unchanged.
- Export actions in Archive and Deleted are exposed as disabled controls while preserving each note's lifecycle state.
- Editor media actions that need platform services, such as attach files, record audio, and take a photo, are visibly disabled and do not synthesize attachments.

## Page Constraints

- Do not simulate successful backup/import/export without an actual platform picker.
- Local preferences are still in scope; unavailable I/O effects are not.
