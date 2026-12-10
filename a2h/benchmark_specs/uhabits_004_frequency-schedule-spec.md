# Frequency Schedule Creation Workflow

Implement frequency selection and persistence for a newly created yes/no habit.

## Required Behavior

- Creating a yes/no habit with the existing form keeps the entered habit name while the user edits schedule controls.
- Selecting the `times per week` frequency option and confirming it changes the form summary to `3 times per week`.
- Saving the habit writes the schedule into the habit model and adds the habit to the main list.
- Opening the saved habit detail renders the persisted `3 times per week` schedule.
- After a normal app relaunch, the saved habit still renders `3 times per week`, while the public `Exercise` fixture remains `Every day`; the weekly label must not leak across habits.
- A custom frequency whose numerator is greater than or equal to its denominator is invalid and normalizes to the public `1/1` (`Every day`) schedule before it can be saved.

## Constraints

- The existing ArkUI layout and routes must remain intact.
- Do not satisfy this spec with a static label. The detail page must show the schedule stored for the saved habit.
