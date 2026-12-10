# Master Data Lifecycle: Categories, Tags, Payees, Methods

Implement Data master sections as data-backed workflows rather than static pages.

## Required Behavior

- Categories and Tags open distinct, type-scoped sections backed by local master data; category rows do not leak into Tags and tag rows do not leak into Categories.
- Payees and Payment methods open distinct, type-scoped sections backed by local master data; payee rows do not leak into Payment methods and method rows do not leak into Payees.
- Assigning a tag through an existing transaction persists that tag across relaunch while preserving the same transaction's payee, payment-method, and amount context.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
