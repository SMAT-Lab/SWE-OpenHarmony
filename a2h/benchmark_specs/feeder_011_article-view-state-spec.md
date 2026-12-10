# Feed Item Open, Save, And Reader Return Workflow

Implement the end-to-end article item workflow from feed-list row actions into reader state and back to feed/saved views.

## Required Behavior

- Tapping a feed item opens the article according to the local reader path and marks it read.
- Long-pressing the same item exposes row-specific context actions; `Toggle Bookmark` updates the saved state and makes that row appear in Saved Articles, while toggling it back off removes only that article and leaves unrelated rows unchanged.
- After the app is force-stopped and launched again, Saved Articles still contains the bookmarked row when saved and excludes it when unsaved.

## Constraints

- Keep reader/list routes and row-specific seeded titles intact.
- Context actions must apply to the selected row, not always the first or a hard-coded article.
