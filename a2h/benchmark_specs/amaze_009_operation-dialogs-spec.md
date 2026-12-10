# Local File Create And Directory Persistence Workflow

Implement local file creation and cancellation outcomes while preserving directory state.

## Required Behavior

- From the public `Alarms` folder, confirming `CREATE` adds `new-file.txt`, returns to that destination folder surface, and records a completed create operation.
- From the public `Alarms` folder, cancelling the file dialog closes it, returns to the same folder without showing a `new-file.txt` row, and does not report create completion.

## Non-Scored Shell Contract

- The expanded speed dial on a folder surface opens `New File` with the neutral default `new-file.txt` name.
- Choosing `Folder` opens the empty `New Folder` validation surface; no successful folder outcome is pre-seeded.
