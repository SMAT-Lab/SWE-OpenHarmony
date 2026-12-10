# Saved/Unsaved Cross-Surface Consistency Workflow

Implement saved-state consistency across reader overflow actions, feed-item context actions, filter controls, and the Saved Articles drawer destination.

## Required Behavior

- Saving and then unsaving the current article through the reader overflow flips the shared saved state and restores the `Save article` action.
- Saved Articles shows articles saved from the reader, proving the reader action updates the shared saved-state store.
- Toggling bookmark from a feed-item context menu updates the same saved-state store and persists across relaunch instead of relying on static saved-page content.

## Constraints

- Keep the existing ArkUI reader, list, context menu, filter menu, and drawer routes intact.
- Saved-state changes must be data-backed and shared across surfaces.
