# Settings Persistence And List Rendering Preferences

Implement settings that persist and affect rendering. View, Theme, Date format, and Text size rows open single-choice dialogs with the current option selected; choosing a different value updates the visible summary and persists after leaving Settings. Max title/items/lines sliders persist integer values; those values apply card rendering caps rather than storing inert settings.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
