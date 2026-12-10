# Settings Categories And Preference Persistence

Implement settings category navigation and preference persistence. Settings actions must update local preference state or expose a stable unavailable state without corrupting transaction data.

## Required Behavior

- Theme, language/start-screen, account-list, auto-fill, and transaction-list choices update their own visible summaries and all persist after a shared relaunch.
- Backup/restore and print stay in-app and expose their own stable unavailable summaries without corrupting local data.
- Tapping auto-backup changes the visible summary, tapping it again restores the disabled summary, and the workflow stays on the privacy surface.
- Enabling auto-backup remains visible on the Data settings surface after a natural relaunch.
- Font-size selection uses the real control and selects the exact requested stop instead of reporting a static success string.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
