# Changelog

## 2026-09-29 — Closed items leave `TODO.md` for `TODO_DONE.md`

`TODO.md` now holds open work only. A ticked item is closed, and a script moves it to
`TODO_DONE.md` word for word, newest last. Agents search `TODO_DONE.md` by keyword and
never read it whole. Design: `docs/epics/todo-done-split.md`; decisions D1–D4 in
`docs/epics/decision-log.md`.

- `skills/autonomous-development/move_done.py` moves every ticked item. Before it writes,
  it checks that no byte is lost and that every open item stays as it was. Each line
  keeps its own ending, CRLF or LF. `test_move_done.py` covers the design's ten cases.
- The rule is in the global `CLAUDE.md`, `## Files` and `## Two modes`.
  `autonomous-development` runs the script when it closes a `## Now` item;
  `brainstorming` searches `TODO_DONE.md` before it writes a new one.
- One-time cleanup of the two projects, nothing committed:
  - MeshBowl: 13 items moved. `TODO.md` went from 40.6 KB to 14.3 KB, 65% smaller, and
    stays CRLF. The uncommitted `TODO.md` and `decision-log.md` changes are kept.
  - craftland: 24 items moved. `TODO.md` went from 46.1 KB to 12.0 KB, 74% smaller.
    `## Owed before moving on` and `## Phase 4.5 build order (steps 3–9)` moved whole;
    `## Now` keeps only its intro text.
  - In both, every open item and every `## Discovered` entry is byte-identical, and a
    second run prints `nothing to move`.
- The project copies of `autonomous-development` in MeshBowl and craftland are deleted
  (D2). Every local session uses the global skill; cloud sessions and routines don't
  have it.
- The three rule files were backed up first, to `workflow-backups/2026-09-29/`.
- `~/.claude/TODO.md` was the script's first real use: it moved this item out.
