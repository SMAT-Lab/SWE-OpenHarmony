# Appearance Settings Workflow

Implement appearance preference state. Smart-folder routes and neutral representative rows belong to the public UI shell contract.

## Required Behavior

- Tapping `Follow battery saver` toggles the preference from off to on and updates the row summary.
- Tapping `Use circular icons` toggles the preference from on to off and updates the row summary.
- Tapping `Colorize icons` toggles the preference from off to on and updates the row summary.
- Multiple appearance changes must keep the appearance page active, retain previous row values, and remain visible after returning to the appearance page; each preference remains independent, so toggling circular icons must not reset follow-battery-saver or colorized-icon state.
