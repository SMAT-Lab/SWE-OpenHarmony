# Search Query And Folder Scope Consistency

Implement search as a query-plus-scope workflow.

## Required Behavior

- A non-empty query filters active Notes by stored title, body, checklist item text, and labels.
- Switching away from and back to Notes preserves the query and restores matching active results.
- Deleted scope returns a matching note moved to Deleted, excludes active-only matches for the same query, and preserves that result after relaunch.
- Archived scope returns a matching note moved to Archived, excludes active-only matches for the same query, and preserves that result after relaunch.
- Newly saved local notes are indexed by their title and body rather than only by seeded rows.

## Public Fixtures

- The public shell may provide neutral baseline rows named `Deleted Sample Note` and `Archived Sample Note` in their matching folders so search-scope tests can enter those folders without depending on another scored folder-transition mutation.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
