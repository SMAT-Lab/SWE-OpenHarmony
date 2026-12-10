# Editor Session Continuity Through Details And Open As

Implement the cross-surface and process-relaunch continuity of the public `readme.txt` editor session. The point-level editing and search tools are covered by the text-editor-tools spec; this spec scores only preservation of the current saved file context.

## Required Behavior

- After the public `readme.txt` buffer is edited and saved, both the edited text and its clean saved state survive a normal app force-stop and relaunch.
- `Details` shows properties for `/storage/emulated/0/Alarms/readme.txt`; returning with Back restores the same editor and its clean saved state.
- `Open As` shows `Text`, `Image`, `Video`, `Audio`, `Database`, and `Other`; returning with Back restores the same editor and clean saved state without rebinding it to another file.
