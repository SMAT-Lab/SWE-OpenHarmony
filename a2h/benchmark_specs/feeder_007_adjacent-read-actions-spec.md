# Feed-Item Context Read Workflow

Implement row-scoped feed-item context actions that mutate neighboring article read state. This instance merges context-menu reachability, Mark Above, Mark Below, and persistence.

## Required Behavior

- Long-pressing `Cloud computing trends for 2026` opens context actions for that exact row; choosing `Mark Above as Read` marks unread articles above it as read while leaving the selected Cloud article unread.
- Long-pressing `AI breakthrough in language models` binds the context actions to that row; choosing `Mark Below as Read` marks lower unread articles, including `New smartphone features revealed` and `Cloud computing trends for 2026`, while leaving the selected article unread.
- Adjacent read-state changes persist after relaunch and reopening the feed list.

## Constraints

- Keep the existing ArkUI row layout, article order, routes, and context menu labels intact.
- The selected row must not be treated as part of the above/below range.
