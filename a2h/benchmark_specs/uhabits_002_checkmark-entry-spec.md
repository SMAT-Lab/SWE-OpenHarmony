# Checkmark Entry, Completion, and Statistics

Implement the yes/no habit entry workflow from the list into downstream completion and detail state.

## Required Behavior

- Tapping the checkmark panel when short-toggle mode is disabled opens the entry dialog for the selected habit.
- Choosing YES stores today's entry as completed; enabling the completed-habit filter then hides that habit because the list is derived from stored entry state.
- Choosing NO clears today's completed entry; enabling the completed-habit filter keeps the habit visible as incomplete.
- When skip days or question marks are enabled, the dialog exposes SKIP and ? actions and stores those values without treating them as completed YES entries.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Do not use static checkmark symbols or completion flags; filter and detail surfaces must read the same persisted entry data.
