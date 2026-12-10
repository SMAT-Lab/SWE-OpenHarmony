# Multi-Selection Copy, Pin, Color, And Selection State

Implement the data mutations behind action-mode controls.

## Required Behavior

- Pinning the selected checklist moves it ahead of unpinned notes and preserves that order after relaunch.
- Change color applies the chosen swatch to every selected note and preserves each changed card after relaunch.
- Make a copy creates one distinct persisted row with the original content, preserves the original row, and exits action mode.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
