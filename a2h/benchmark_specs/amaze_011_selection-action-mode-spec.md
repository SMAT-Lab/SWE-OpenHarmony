# Selection Action Mode Copy Cut Workflow

Implement the selection model and staged copy/cut operation state behind the main file-list action mode.

## Required Behavior

- Long-pressing a root-list folder enters selection mode with exactly one selected item.
- Choosing `All` from the selection-criteria control selects every visible root-list item and updates the selected-item count to the number of visible items.
- Choosing `Folders` filters the selected set to visible folder rows and updates the selected-item count accordingly.
- Copying the selected `Alarms` row stages a paste operation, exposes `PASTE` and `CANCEL`, and cancelling keeps the root list unchanged.
- Cutting the selected `Alarms` row, opening the public `Documents` destination, and confirming `PASTE` removes `Alarms` from the root and places it under `Documents`; that move survives relaunch.
