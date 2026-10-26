# TODO

## Now

- [ ] [phase 8] Remove the parts from the loop — D126. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop, removed". First, because
  `auto_loop.py` imports the hook script.
  1. `skills/brainstorming/auto_loop.py`: remove everything for `PART DONE` and
     `HANDOVER.md`: the four part checks (`Run.part()`, `new_part()`), the part 5 stop
     (`long_item()`), the start line "It continues the item after part N.", both
     warnings (`Run.check_hook()`, `orphans()`), the context size read only for them
     (`log_context()`, `Run.context_size()`, the stream's `self.context`) and the import
     of `context_line`. A build that ends with neither a closed item nor
     `AWAITING USER DECISION` counts as it did before phase 8. Keep one build per item
     (D118) and `goal_line()`.
  2. `skills/brainstorming/test_auto_loop.py`: remove those cases; keep every other test
     passing.
  3. `docs/auto-loop-manual.md`: remove parts, `PART DONE`, the part 5 stop, both
     warnings and the `HANDOVER.md` entry, in the manual's own words.
  Run no headless test. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and
  `grep -cE "HANDOVER|PART DONE|context_line|part 5|hook did not fire"` prints 0 for each
  of the three files.

- [ ] [phase 8] Remove the hook and `HANDOVER.md` from the skills — D126. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop, removed" and "Testing". After the
  item above.
  1. `skills/autonomous-development/SKILL.md`, its CRLF line endings kept: the `/goal`
     block word for word as "One item per session" gives it, without `PART DONE`; the
     start reads no `HANDOVER.md`; remove the `HANDOVER.md` reading rule, the
     `Context line:` line and the `HANDOVER.md` part of the close command. Keep one item
     per session and the "Next" line.
  2. `skills/brainstorming/SKILL.md`, its LF line endings kept, step 4, the
     `TODO.md ## Now` bullet: remove the sentence about an item with a section in
     `HANDOVER.md`.
  3. `skills/autonomous-development/move_done.py` and `test_move_done.py`: remove the
     `HANDOVER.md` code and its tests.
  4. Delete `skills/autonomous-development/context_line.py` and `test_context_line.py`.
  5. `~/.claude/settings.json`: remove the `PostToolUse` entry that runs
     `context_line.py`, and the `hooks` key if it is left empty. The owner allowed this
     edit (D126). Leave every other setting as it is.
  6. In `PLAN.md` mark the phase 8 line done when the checks pass.
  A `CHANGELOG.md` line.
  **Done when:** every text check under "Testing" in the design gives its number;
  `python skills/autonomous-development/test_move_done.py` and
  `python skills/brainstorming/test_auto_loop.py` pass; `git ls-files --eol` shows both
  skill files' line endings unchanged.

## Discovered

- [phase 2] [owner] A long `/goal` session that waits more than an hour for the owner writes its
  whole context to the cache again on the next turn. MeshBowl session 16da9ecb,
  2026-10-14: about 390,000 tokens at 16:55 and 409,000 at 21:29, after gaps of 2 and
  4.5 hours, with a context of about 408,000. Measured from the session log.
- [phase 5] [owner] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 6] [owner] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
- [phase 7] [owner] A session that reaches the 5-hour limit is cut mid-work: it fails, its
  changes stay uncommitted, and the run stops in both `--until` modes — auto_loop.py,
  `check()` runs only before a session. The next run refuses to start on the dirty tree
  (`uncommitted changes in tracked files`). The first build of a run has no rise of its
  own and borrows the triage rise. nono-grid, 2026-10-26: the build started at 68% with a
  borrowed 3%, used 32% in 26 minutes, and left 14 changed files; 17 of 464 tests fail.
- [phase 2] A pasted `/goal` line sets no goal: Claude Code sends the pasted block as a
  plain prompt, wrapped in `<pasted_content>`, and no goal evaluator runs in that
  session. Session logs on this machine, 2026-10-26: none of the 108 by-hand sessions
  with a pasted `/goal` line had a meta line "A session-scoped Stop hook is now active"
  before the first reply; all 10 sessions that ran `/goal` as a command had one.
- [phase 7] A headless build that met an unclear rule did not hand it over as D103
  says. It wrote its question into the `## Now` item, added no `[design]` entry and
  committed nothing: not `TODO.md`, and not the 2 modules it had finished with passing
  tests. Its reply ended with `AWAITING USER DECISION`. The loop then failed the
  session ("it left uncommitted changes in TODO.md"), and the next run would refuse to
  start on that tree. Toy of the phase 8 live check, session 3471cd12, 2026-10-26.
  The same session's three `Skill` calls for `autonomous-development` were rejected by
  the settings, so it ran without the skill (`one-item-sessions.md`, "The safety stop, removed", run 1).
