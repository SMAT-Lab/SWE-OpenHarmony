# Text Note Creation And Reopen Persistence

Implement text-note creation, save, and reopen persistence.

## Required Behavior

- Take Note opens title/body fields, and saving a non-empty note inserts one local note rather than a static placeholder row.
- After a non-empty note has been saved and reopened, saving a new empty note creates no phantom row and preserves that saved note plus unrelated notes.
- Reopening a saved note loads the same note id and preserves the saved title/body pair.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
