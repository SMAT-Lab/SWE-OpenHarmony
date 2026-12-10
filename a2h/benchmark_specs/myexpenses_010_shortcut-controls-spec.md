# First Account Controls: Currency And Advanced Options

Implement concrete first-account setup controls.

## Required Behavior

- Currency opens a local picker containing US Dollar and Euro instead of a generic outcome.
- Returning from the currency picker preserves the entered account label and keeps both Currency and More options reachable.
- More options expands account type, grouping, and exclusion fields without opening or reusing the currency picker.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
