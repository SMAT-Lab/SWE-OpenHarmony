# Settings-Driven Entry Behavior and Maintenance Fallbacks

Implement settings preferences that affect habit entry behavior, database maintenance, and platform-limited export surfaces.

## Required Behavior

- Short-toggle makes the next incomplete habit checkmark update immediately without opening the YES/NO dialog, and that entry persists.
- Enabling skip days persists across a normal app relaunch; the checkmark dialog then includes the `SKIP` action.
- Enabling question marks persists across a normal app relaunch; the checkmark dialog then includes the `?` action.
- Reverse order of days reverses the publicly anchored day cells on the habit list and survives a normal app relaunch.
- First day of the week opens a local weekday picker, updates the selected weekday summary, and preserves that selection across a normal app relaunch.
- Repair database exposes a clear in-app completion or failure result and returns the app to normal list operation without deleting any valid seeded habit, including after relaunch.
- Full-backup export reports a clear in-app success or unavailable/failure result through the local shell abstraction, without launching an unrelated surface or leaking a local path.
- CSV export reports a clear in-app success or unavailable/failure result through the local shell abstraction, without launching an unrelated surface or leaking a local path.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Back navigation returns to the previous reachable surface without losing unrelated local state.
- Settings must be stored as preferences consumed by later list, entry, and detail workflows; static settings rows do not satisfy this task.
