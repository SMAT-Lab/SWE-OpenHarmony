# Editor Pin Control

Implement the editor toolbar pin control behind the existing Notally text editor UI.

## Required Behavior

- Opening the public long text note exposes the real editor toolbar; Pin changes its visible pin state, keeps its title/body context, moves it ahead of unpinned notes, and survives a normal relaunch, while Unpin reverses and persists the same behavior without leaving the editor flow.

## Constraints
- Keep the existing ArkUI layout, routes, and visible controls intact.
- Use local app state and persistence; static fixture text or generic success strings are insufficient.
- Back/up returns without losing unrelated local state.
