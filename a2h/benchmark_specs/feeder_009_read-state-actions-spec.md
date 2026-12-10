# Feed Edit/Delete Cascade Workflow

Implement feed edit/delete flows that cascade correctly into article list, search, and saved-state views.

## Required Behavior

- The overflow `Edit feed` path opens either the exact feed editor or a feed-selection dialog when multiple feeds are visible.
- The overflow `Delete feed` path opens a selectable delete-feed dialog over the current visible feed scope; selecting the public `Tech News` fixture exposes an accessible selected/checked state for that exact feed before confirmation. The evaluator does not require a particular status sentence or component hierarchy.
- Confirming deletion removes the selected feed from the local feed store and removes that feed's articles from the unread list.
- Deleted-feed articles must not remain discoverable through local feed-list search. Saved Articles must not show saved rows that belonged to a deleted feed, while articles from other feeds remain available. If the deleted feed is the currently viewed feed, navigation falls back to All Feeds.

## Constraints

- Keep the existing ArkUI overflow menu, dialogs, drawer, and feed-list routes intact.
- Delete must mutate feed/article data and must not be simulated by closing the dialog only.
