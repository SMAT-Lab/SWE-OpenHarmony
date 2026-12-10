# Row Overflow Rename Delete Properties Workflow

Implement data-backed operations from the public `Alarms` row-overflow surface. Opening that menu without navigating away is part of the UI shell contract.

## Required Behavior

- `Properties` opens details for the selected row, including `Alarms` and `/storage/emulated/0/Alarms`.
- `Delete` opens confirmation; confirming removes the `Alarms` row while keeping the root list active.
- `Rename` opens a prefilled rename dialog for `Alarms`; replacing the live name and confirming returns to the root folder with the renamed row present and the old row name absent.
- Cut from the `Alarms` row overflow, followed by opening the public `Documents` destination and confirming `PASTE`, removes `Alarms` from the root and places it under `Documents`; that move survives relaunch.
