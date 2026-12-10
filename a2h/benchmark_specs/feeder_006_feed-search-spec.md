# Feed Search And Filter Scope Workflow

Implement scoped feed-list search and filter behavior over the same local article data. This instance merges text search, saved filtering, drawer Saved Articles, and filter-scope consistency.

## Required Behavior

- Opening feed-list search and entering `Cloud` filters visible articles from local title/snippet data so the matching seeded Cloud article remains visible while unrelated seeded articles are removed.
- Changing the query to `AI` changes the result set, proving the search result is not a hard-coded page.
- Opening the filter menu and selecting `Saved` applies a saved-only filter state.
- The Saved filter agrees with the Saved Articles drawer destination instead of using static replacement content.

## Constraints

- Keep the existing ArkUI list, drawer, search bar, filter menu, and seeded data intact.
- Filtering must derive from article state and query text, not from static replacement content.
