# TODO

## Now

- [ ] [phase 7] A cut session that is done but has no `result` line — D146 in
  `docs/epics/decision-log.md`. Design: `docs/epics/limit-resume.md`, "What the run
  does", step 1. Today `settle` crashes in `reply_lines(None)` and the run dies.
  1. In `auto_loop.py`, make `reply_lines` take `None` as an empty reply. `done_lines`
     no longer needs its own `or {}`.
  2. In `test_auto_loop.py`, `test_20_the_safety_rules_of_a_cut`, add two subtests: a
     build and a triage that the limit cuts, done, with no `result` line. Each ends with
     no resume and the usual end line ("cut 1 time by the 5-hour limit: 1 item closed",
     or "1 entry handled" for the triage),
     and the run ends with code 0.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and both new
  subtests fail without the change.

## Discovered

- [phase 7] A part that the limit cuts resumes with the `/goal` line. If an answered part
  of `--ask` is cut before the model reads the answer, nothing checked that the answer
  stays in the session. Read from the code 2026-11-01; `test_59` covers only the order
  of the prompts.
- [phase 7] The live check of `--ask` used a toy item that said "make no `[design]`
  entry". A build that hands over as the skill says (a `[design]` entry, `TODO.md`
  committed) was not tried with a plain answer. Session 6eb9532b, 2026-11-01.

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
