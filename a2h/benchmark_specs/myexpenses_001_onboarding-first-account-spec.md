# Onboarding Setup, Privacy, And First Account

Implement the first-run path from preferences through creation of the initial local account. Currency and advanced-option behavior is scored separately by the first-account-controls spec.

## Required Behavior

- Theme opens a local picker, applies the chosen visible theme state, closes the picker cleanly, and leaves `Next` usable.
- Font size selects the exact requested stop rather than merely cycling, and leaves `Next` usable.
- `Next` opens Privacy, where auto-backup changes visible local state and a second tap restores the original state.
- The first-account step exposes an editable label and opening balance; its distinct local `Restore` fallback stays in-app, while `Get started` creates that account, opens empty home, and preserves it across a normal relaunch.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
