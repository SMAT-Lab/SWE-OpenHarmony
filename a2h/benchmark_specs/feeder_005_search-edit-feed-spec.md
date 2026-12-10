# Feed Discovery, Error Fallback, And Edit Draft Workflow

Implement the local feed discovery flow from Search Feed into Edit Feed. This instance merges search validation, deterministic discovery, unavailable-network fallback, and edit-form draft carryover.

## Required Behavior

- The Search Feed URL field accepts the public deterministic sample input `https://example.com/fixture-feed.html` without leaving an `Invalid URL` error behind.
- Tapping the search action renders the public sample result `Example Fixture Feed` with canonical feed URL `https://example.com/fixture-feed.xml`.
- Tapping `Subscribe` on that result navigates to the Edit Feed form and carries over the discovered feed URL and title when those fields are rendered; returning from Edit Feed must preserve the latest valid draft instead of resetting to an empty placeholder.
- Searching an unavailable or invalid remote feed exposes a visible error card and an `Add anyway` recovery path that opens Edit Feed with the attempted URL preserved; invalid fallback must not overwrite the last valid discovered feed result as a successful subscription.

## Constraints

- Keep the existing Search Feed and Edit Feed ArkUI forms and routes intact.
- The public shell exposes neutral offline HTML/RSS documents for the fixture URLs. Discovery must parse or consume those documents; the shell does not pre-render a result or create a subscription.
- Network access may use the deterministic unavailable-URL fixture; do not report a successful subscription without preserving editable feed data.
