# Startup, Permission, And Entry State

Implement the startup workflow that connects persisted launch state, bottom navigation, first-run/permission surfaces, and stable entry routing behind the existing Markor shell.


## Required Behavior

- Cold start with the default start-tab preference reaches the real main Notebook surface and selects Notebook; changing the persisted start-tab preference to To-Do makes the next cold start select To-Do instead, while Notebook remains reachable from bottom navigation.
- The Introduction and Storage permission surfaces are reachable from the default entry through More. Completing Introduction routes to Storage permission, whose positive action is labeled `OK`; accepting it returns to Main.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Platform-only integrations should remain disabled or show a stable placeholder unless this spec explicitly requires local behavior.
