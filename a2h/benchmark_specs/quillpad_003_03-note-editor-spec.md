# Editor Content, Markdown, And Checklist Workflow

The HarmonyOS UI shell already exposes the Quillpad editor, markdown toolbar, checklist editor, content field, and editor overflow. Implement editor-side mutations so they are reflected both inside the editor and after returning to list surfaces.

## Workflow Requirements

- Pinning from the editor updates the note's pinned flag and list order.
- Converting between text and checklist preserves item order according to the expected app behavior.
- Markdown toolbar actions mutate the editor content, and markdown enable/disable changes tool visibility rather than only toggling a label.
- Editing the body persists to the note and is visible from the editor after navigation.
- Checklist check/uncheck follows the configured checked-item movement behavior.
- Deleting one identified checklist task removes only that task, persists after leaving and reopening the note, and preserves the relative order of unrelated tasks. The evaluator may use the shell's documented task-row gesture without requiring a particular component hierarchy or pixel threshold.

## Page Constraints

- Preserve the aligned editor layout, markdown toolbar, checklist controls, and overflow menu.
- Text, checklist, and note-attribute changes must share one note model so every page observes the same state.
