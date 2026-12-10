# Reader Read-State Persistence Workflow

Implement the read/unread state transition that spans feed-list opening, the article reader overflow menu, and the unread feed list.

## Required Behavior

- Opening a seeded article from the feed list marks that article read and the reader overflow offers `Mark as unread`.
- Choosing `Mark as unread` updates the current article state, keeps the user in the reader, and makes the reopened overflow menu offer `Mark as read` instead of `Mark as unread`.
- Returning to the feed list after marking unread shows the same article again in the unread list.
- Relaunching the app without clearing data preserves that unread state; the read/unread reversal must be scoped to the selected article and must not change unrelated articles' read-state or ordering.

## Constraints

- Keep the existing ArkUI reader/list navigation intact.
- Menu-label changes must reflect real article read state, not only a temporary string swap.
