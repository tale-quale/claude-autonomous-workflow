# TODO

## Now

- [ ] [phase 8] The context-line hook — D120 in `docs/epics/decision-log.md`. Design:
  `docs/epics/one-item-sessions.md`, "The safety stop".
  1. New `skills/autonomous-development/context_line.py`, standard library only: the
     hook as the design says, with both messages word for word, the first-prompt
     check, the skipped log lines, the marker folder and `GOAL_CONTEXT_LINE`.
  2. New `skills/autonomous-development/test_context_line.py`, `unittest`: the cases
     for `context_line.py` under "Testing", with small sample logs inside the test.
  3. Time 10 calls through `py -3` on a sample log; each must take under 0.2 s. Write
     the number under "Testing" in the design.
  Do not register the hook yet; the skill-texts item does. A `CHANGELOG.md` line.
  **Done when:** `python skills/autonomous-development/test_context_line.py` passes and
  the timing holds.

- [ ] [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.
  Design: `docs/epics/one-item-sessions.md`, "HANDOVER.md".
  1. `skills/autonomous-development/move_done.py`: after the move, remove the section
     of each moved item with the match of the design, delete `HANDOVER.md` when no
     section is left, print one line per change, and print a warning line for a
     section that matches no open item. Every other byte stays.
  2. `skills/autonomous-development/test_move_done.py`: the cases for `move_done.py`
     under "Testing"; the old cases still pass.
  A `CHANGELOG.md` line.
  **Done when:** `python skills/autonomous-development/test_move_done.py` passes.

- [ ] [phase 8] The loop counts parts — D122. Design: `docs/epics/one-item-sessions.md`,
  "The loop". After the context-line item.
  1. `skills/brainstorming/auto_loop.py`: after a build that ends with `PART DONE`, the
     four checks of the design; then `part N of <item> done` as progress and a build
     again; a failed check fails the session with its reason. The line and the marker
     folder come from `context_line.py`: one source.
  2. `skills/brainstorming/test_auto_loop.py`: the part cases for `auto_loop.py` under
     "Testing".
  Run no headless test: the tests use a stand-in for `claude`. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes.

- [ ] [phase 8] The loop's part 5 stop, start line and warnings — D122. Design:
  `docs/epics/one-item-sessions.md`, "The loop". After the item above.
  1. `skills/brainstorming/auto_loop.py`: before a build, an open item at part 5 or more
     that is not blocked stops the run with the summary line of the design; a build's
     start line names the part it continues; the two warnings under "What waits for
     you".
  2. `skills/brainstorming/test_auto_loop.py`: those cases.
  3. `docs/auto-loop-manual.md`: parts, `PART DONE`, the part 5 stop and the warnings,
     in the manual's own words.
  Run no headless test. A `CHANGELOG.md` line.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the manual
  names the part 5 stop and both warnings.

- [ ] [phase 8] The skill texts: one item, the hook, `HANDOVER.md` — D118, D119, D120,
  D121. Design: `docs/epics/one-item-sessions.md`, "One item per session", "Smaller
  items", "The safety stop", "HANDOVER.md". After the four items above, so the hook goes
  live only when the loop knows `PART DONE`.
  1. `skills/autonomous-development/SKILL.md`, its CRLF line endings kept: the hook in
     the frontmatter, started with `py -3`; the new `/goal` block word for word; one
     item per session and the "Next" line; the start reads `HANDOVER.md` as the design
     says; one line that a `Context line:` message comes from the skill's hook and is
     followed; the close command names `HANDOVER.md` when `move_done.py` printed a line
     for it. Nothing else changes.
  2. `skills/brainstorming/SKILL.md`, its LF line endings kept, step 4, the
     `TODO.md ## Now` bullet: the two rules of "Smaller items".
  3. Text checks with `grep -c`, written under "Testing" in the design.
  A `CHANGELOG.md` line.
  **Done when:** the text checks give their numbers; `goal_line()` of
  `skills/brainstorming/auto_loop.py` reads the new block from the real file;
  `python skills/brainstorming/test_auto_loop.py` passes; `git ls-files --eol` shows
  both line endings unchanged.

- [ ] [phase 8] The live check of one item per session — D118–D122. Design:
  `docs/epics/one-item-sessions.md`, "Testing". After all items above. It needs the
  user variable `OPENROUTER_API_KEY`. Expected cost: about 300,000 units per run, at
  most 2 runs.
  1. Build the toy project of "Testing" in the scratch directory, in a new git folder.
  2. From its root, with `GOAL_CONTEXT_LINE=50000`, run this repo's
     `skills/brainstorming/auto_loop.py 3 --until 5h`. Check the report file with
     `grep`; never read a session's output whole. Stop at once if a session reports the
     account's limit, and count it as failed.
  3. If the summary says the hook did not fire, move the hook into
     `~/.claude/settings.json` as the design says, and run once more.
  4. It passes when every condition under "Testing" holds. Write the result there.
  5. In `PLAN.md` mark the phase 8 line done when every condition held.
  If a condition fails in both runs, change no rule text: stop and report.
  **Done when:** every condition holds, written under "Testing".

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
