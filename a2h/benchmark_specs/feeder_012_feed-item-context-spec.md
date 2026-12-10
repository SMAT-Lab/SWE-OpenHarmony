# OPML Import/Export And Platform Fallback Workflow

Implement public, verifiable behavior for Feeder's OPML and saved-article import/export controls.

## Required Behavior

- The feed-list overflow exposes `Import feeds from OPML`; tapping it starts the import path, while an unavailable file-picker fallback preserves all persisted local feed identities, every unread article state, and each independently saved article membership across relaunch.
- The feed-list overflow exposes `Export feeds to OPML`; tapping it starts the export path, while an unavailable save-dialog fallback preserves the same local storage records and unrelated article state across relaunch, and must not be reported as a successful OPML write.

## Constraints

- Keep the existing ArkUI overflow menu and feed-list route intact.
- Platform pickers may be unavailable in the benchmark shell, but the fallback must be observable and non-destructive.
- An in-app fallback must expose newly visible text or an accessibility status that semantically identifies cancellation, failure, or unavailability; no exact diagnostic sentence is required.
- Merely leaving Feeder's foreground is not evidence that the OPML path succeeded. Until a public evaluator-platform picker allowlist exists, an unidentified external surface is non-scoreable rather than a business pass.
