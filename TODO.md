# TODO

## Now

- [ ] [phase 9] **The loop has no phase step** (D140) — D140 in
  `docs/epics/decision-log.md`. Design: `docs/epics/loop-order.md`, "The step choice"
  and "The loop never designs a phase".
  1. `skills/brainstorming/auto_loop.py`: `choose_step` loses the `phase` step and its
     `drafts` parameter. Lines 5–7 of the step choice end the run, each with the line
     about `/brainstorming`. Remove all that only a phase session used, as the epic lists.
  2. `skills/brainstorming/judge.py`: remove the `phase` key and what serves it, as the
     epic lists. A design object must hold `entry`.
  3. `skills/brainstorming/auto-design.md`: remove the phase parts, as the epic lists.
  4. `test_auto_loop.py` and `test_judge.py`: remove the phase tests; add the tests "For
     D140" of "Testing".
  5. `docs/auto-loop-manual.md`: the step list, the stop rules, the exit codes and the
     effort text. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** both test files pass, and `phase session`, `next phase`, `phase draft`
  and `AUTO DESIGN nothing` stand nowhere in `auto_loop.py`, `judge.py`, `auto-design.md`
  and `docs/auto-loop-manual.md`.

- [ ] [phase 9] **The loop's new order** (D141, D142, D143) — D141, D142, D143 in
  `docs/epics/decision-log.md`. Design: `docs/epics/loop-order.md`, "The step choice",
  "Blocked items", "Stuck work first" and "A design's finding goes last". Runs after
  "The loop has no phase step".
  1. `skills/brainstorming/auto_loop.py`: the blocked set follows the new rule, and a new
     or changed item no longer clears it; `[phase 999]` items start no build; the design
     choice puts an entry that an open item quotes first; a design session's new entries
     are held, and line 4 of the step choice gives them their turn.
  2. `test_auto_loop.py`: the tests "For D141–D143" of "Testing", and the two cases with
     real text.
  3. `docs/auto-loop-manual.md`: the step list and the part on a build that waits. One
     line pointing to `docs/epics/loop-order.md` under "The step choice" in
     `docs/epics/auto-loop.md`, and under "The step choice" and "Blocked items" in
     `docs/epics/auto-loop-unattended.md`. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, with the two
  cases with real text.

## Discovered

- [phase 7] `phase_number` in `auto_loop.py` reads `[phase 4b]` and `[phase 4c]` as 4, so
  the order in the file decides between them. nono-grid, run of 2026-10-26: the
  `[phase 4c]` design of session 19 ran before the `[phase 4b]` design of session 31.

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
- [phase 7] The run total of units in the report is too low. Report
  `nono-grid-20261026-2149.txt`: 13,042,237 units for 50 sessions. The 51 headless
  session logs of that run (2026-10-26 21:49 to 2026-10-27 12:06, PDT), summed by a
  script with the same weights: 16,922,954 units, so about 3.9 million (23%) are
  missing. The sessions that the 5-hour limit cut (2, 19, 34) and the one that Ctrl+C
  stopped (50) cost 2.2 million units in their logs; whether the count misses them is
  not checked.
- [phase 8] 4 of the 28 builds of that nono-grid run grew past the item size guide of
  about 100,000 tokens of context: 129,000, 147,000, 178,000 and 201,000. The largest,
  the Klein grid pilot (10 subjects with pictures, 112 calls), used 2.37 million units,
  39% of one 5-hour window, and left the item waiting for the owner's look at its
  sheet. Measured from the session logs, 2026-10-27.
- [phase 7] The report's units leave out the calls of helpers. Live check of the review
  effort, 2026-10-27, session f02facd7: the report says 165,899 units, which is the probe
  (17,824) plus the session's two parts (82,485 and 65,591) from their logs. The
  Skeptic helper's own log, `subagents/agent-ac7d28e4608faa8c6.jsonl`, holds 39,639 more
  units, so the true total is about 205,500 (19% missing). `units()` reads only the
  `usage` of the `result` event. Whether this explains the nono-grid gap above is not
  checked.
