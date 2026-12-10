# Numerical Entries, Targets, and Detail Statistics

Implement numerical-habit entry and detail behavior backed by stored habit and entry data.

## Required Behavior

- Saving a new value for Walk replaces its seeded panel value, updates its stored target progress/detail data, and persists after relaunch.
- Saving a below-target value for the public AT_MOST Sleep habit makes completion filtering treat Sleep as completed, including after relaunch.
- SKIP persists for Walk and remains incomplete rather than being confused with a successful numeric value.
- UNKNOWN persists for Walk and remains incomplete rather than being confused with a successful numeric value.
- A numerical value and its note persist together for Walk and are restored in the dialog after relaunch.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Do not satisfy this spec with static placeholders. The values must come from the selected numerical habit, target settings, and entry records.
