# Article Reader Fetch And Position Workflow

Implement the local business behavior behind Feeder's existing article reader UI. This instance merges reader-side content fetching, in-article navigation, and per-article view-state persistence into one workflow-level task.

## Required Behavior

- Toggling full-text mode keeps the user in the same reader and drives the local full-text fetch state machine, including visible fetching or failure state instead of a silent no-op.
- While a full-text fetch is pending, the reader exposes the fetching state and remains foreground instead of replacing the article with blank content; full-text failure or unavailable-network fallback must be article-scoped and must not blank unrelated article rows. Fetching and failure feedback must expose user-visible text or an accessibility label whose wording semantically identifies loading/fetching or failure/unavailability; no exact diagnostic sentence is required.

## Non-Scored Shell Contract

- The public article fixture contains a real `Jump to related section` HTML anchor and visible `Related section` destination; native in-document anchor scrolling and reader Back reachability are shell preflight, not an implementation score.

## Constraints

- Keep the existing ArkUI layout, toolbar, routes, seeded article data, and back navigation intact.
- Browser, share, AI, translation, and TTS integrations are outside this task unless represented by stable local placeholders.
