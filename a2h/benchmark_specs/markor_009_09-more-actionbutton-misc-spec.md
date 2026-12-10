# Platform Unavailable State

Implement explicit unavailable-state handling for Android-only or HarmonyOS-platform-dependent Markor features. The shell already renders core notebook, editor, settings, and permission surfaces; the missing work is to avoid exposing broken platform actions and to show stable permission/unavailable UI where the port cannot perform Android-specific integration.


## Required Behavior

- The storage-permission gate reached through More exposes the positive label `OK`; leaving through its unavailable Exit action fails closed on the same gate, does not route to a fake editor success state, and does not mutate the public notebook fixture.
- Platform-only editor share/export actions such as PDF/image/calendar are hidden or disabled in the shell.
- Platform-only notebook actions such as desktop shortcut creation are hidden in selection mode while file-backed actions remain available.
- Platform-only settings controls such as storage-permission request, disallow screenshots, and special launcher aliases are absent or disabled instead of mutating fake preferences.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Any unavailable feature must fail closed: no synthetic "handled" marker, no success toast as the only outcome, and no unrelated file/preference mutation.
