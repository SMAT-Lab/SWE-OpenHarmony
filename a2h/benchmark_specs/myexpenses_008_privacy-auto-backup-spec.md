# Reports: Distribution And History Aggregation

Implement report aggregation from local transactions. Report rows, totals, and navigation state must be derived from transaction data rather than fixed placeholder labels.

## Required Behavior

- `Recalculate` derives the Distribution rows from the active public transaction fixture; switching to History retains the corresponding income row rather than rendering pre-seeded report output.
- Recalculation aggregates expense transactions into at least two groups, derives every displayed total from the active fixture, and replaces stale rows when the public input fixture changes.
- History keeps income totals and back/forward navigation context consistent when moving through report periods.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
