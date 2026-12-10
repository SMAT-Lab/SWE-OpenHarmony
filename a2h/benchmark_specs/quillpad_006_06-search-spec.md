# Global Search Scope Workflow

Implement Search as a global query surface over the note model. It must not be limited to the page from which search was opened.

## Workflow Requirements

- Search matches case-insensitively across note title, body/task content, tag names, notebook names, attachment descriptions where present, and normal, archived, or deleted notes regardless of whether Search was opened from All Notes, Archive, or Deleted.
- Entering Search from a tag opens the same Search surface prefilled with that tag name and filters to notes carrying that tag.
- Empty query and no-result query states show distinct indicators.
- Tapping a search result opens that note in the correct editor mode for its state; Back and later empty-query reentry return to the empty Search state instead of replaying stale results.
- Long-pressing a search result opens a context sheet but does not enable multi-select mode.

## Page Constraints

- Search results must be computed from the current app state, including notebook/tag edits performed earlier in the workflow.
- Do not hardcode one example row; search must work across multiple seeded dimensions and note states.
