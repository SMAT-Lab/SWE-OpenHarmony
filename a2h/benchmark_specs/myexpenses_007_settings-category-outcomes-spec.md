# Templates And Planned Instances

Implement templates and planner as one scheduled-transaction workflow. Template and planner surfaces must read and mutate local scheduled-transaction state rather than rendering static rows.

## Required Behavior

- Opening the public planned instance binds its template identity and status; marking it completed updates that same row and persists after relaunch.
- Opening the public template binds its default amount and action; editing the amount updates that template and persists after relaunch.

## Constraints
- Keep the portrait phone UI shell and existing navigation controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Platform-only integrations may stay disabled or show a stable unavailable state unless explicitly required.
