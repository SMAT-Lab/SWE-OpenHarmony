# Feed-List Bulk Read-State Workflow

Implement bulk read-state actions for Feeder's existing feed list. This instance merges the floating action button and overflow menu paths because both must update the same article read-state store and survive relaunch.

## Required Behavior

- Starting from the seeded unread feed list, the floating mark-all-read action marks every visible unread article as read and removes affected articles from the unread list.
- Relaunching the app without clearing data keeps the articles marked by the floating action out of the unread feed list while preserving saved articles and unrelated feed metadata.
- Choosing `Mark all as read` from the overflow menu clears read state for the same visible unread scope, including `AI breakthrough in language models` and `New smartphone features revealed`.

## Constraints

- Keep the existing ArkUI layout, seeded article order, routes, and portrait phone layout intact.
- Platform/network sync may remain a stable placeholder, but local read-state mutation must be real.
