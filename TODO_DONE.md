# TODO_DONE

Closed items, moved here from TODO.md word for word, newest last. Headings name
the TODO.md section an item came from. This is history, not the current truth:
when it disagrees with the code, docs/epics/ or the decision log, those win.
Search it by keyword and read only the matching item. Never read it whole.

## Now
- [x] **[phase 1]** Closed items leave `TODO.md` for `TODO_DONE.md`, moved by a script
  (D1–D4). Design: `docs/epics/todo-done-split.md`. Build exactly what it says; every
  choice is already made there.
  - back up `CLAUDE.md`, `skills/brainstorming/SKILL.md` and
    `skills/autonomous-development/SKILL.md` into `workflow-backups/2026-09-29/`
    before editing them. Not `backups/`, which belongs to Claude Code
  - new `skills/autonomous-development/move_done.py`, standard library only, as the
    design's sections "Item model", "Moving", "Safety check" and "Writing and output"
    define it: `--dir`, `--dry-run`, exit codes 0 / 1 / 2, and the `TODO_DONE.md`
    header copied verbatim
  - new `skills/autonomous-development/test_move_done.py`: `unittest`, the ten cases in
    the design's "Testing" section, synthetic fixtures only
  - apply the design's "Rule text" section word for word: the two `## Files` bullets
    and the `## Two modes` sentence in `CLAUDE.md`, the `## Start` line and the step 8
    addition in `autonomous-development`, the `### Persistence` sentence in
    `brainstorming`
  - make sure no other session is working in MeshBowl or craftland. Then run the
    script with `--dry-run`, then for real, with `--dir
    C:/Users/taleq/Develop/Python/MeshBowl` and `--dir C:/Users/taleq/Documents/craftland`
  - delete `.claude/skills/autonomous-development/` in both projects, and
    `.claude/skills/` if it is then empty. Commit nothing in either project
  - create `CHANGELOG.md` in `~/.claude` with an entry for this change
  - last: tick this item and run the new script on `~/.claude` itself, its first real
    use. Your loaded skill text predates the change, so do this step on purpose
  **Done when:** `python skills/autonomous-development/test_move_done.py` passes all ten
  cases; the design's rollout acceptance holds in both projects (items moved, sizes,
  MeshBowl still CRLF, the two craftland sections gone, open items and `## Discovered`
  entries byte-identical, a second run prints `nothing to move`, `git status` shows
  nothing else); the three backups exist; and the three rule files match the design's
  rule text word for word.

