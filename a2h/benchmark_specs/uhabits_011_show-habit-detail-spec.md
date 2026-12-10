# Yes/No Detail Statistics and Habit-Scoped Data

Implement yes/no habit detail behavior backed by stored habit fields and entry history.

## Required Behavior

- Editing Exercise question and notes updates that same habit's detail fields and overview context, and the values survive relaunch and reopen.
- The detail page derives recorded-entry count, score, and best-streak values from Exercise history. Adding the public missing entry increases the count and best streak, changes the score, and survives relaunch.
- After mutating Exercise, opening Walk still renders Walk's own question, description, target progress, and history instead of reusing Exercise data.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Do not use generic static statistic panels; detail values must be derived from the selected habit and its entry history.
