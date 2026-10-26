# TODO

## Now

- [ ] [phase 7] The safety rules of the resume, and the manual — D127, D128 in
  `docs/epics/decision-log.md`. Design: `docs/epics/limit-resume.md`, "A cut" (steps 1
  and 4, the reset time in the past, Ctrl+C during the wait). After the item above.
  1. No resume for a build or a triage that is already done; a design or phase session
     goes on.
  2. The week line after the wait: the stop, the failed session, the id and
     `claude --resume <id>` in the stop line.
  3. A reset time in the past: a 5-minute wait, not counted; three in a row fail.
  4. Ctrl+C during the wait of a cut.
  5. The tests of "Testing" for these parts.
  6. `docs/auto-loop-manual.md`: the new `--until week` rule, and how to go on by hand
     after a stop.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and the manual
  states the new rule.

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
