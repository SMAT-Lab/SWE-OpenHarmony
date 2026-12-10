# Label Lifecycle And Filter Consistency

Implement label creation, filtering, rename, and delete propagation. Unique non-empty labels insert one row; empty/duplicate input does not insert another row. Tapping a label opens the exact filtered note list. Delete removes the label from all notes and deletes the entity. Rename replaces the old label on all affected notes, and label-filter/search results reflect the change.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.