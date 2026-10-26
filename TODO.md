# TODO

## Now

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
  Status: waits for the `[phase 8] [design]` entry on the check's cost in
  `## Discovered`. The toy project is built: `%TEMP%/one-item-sessions/toy`, commit
  14a450d, 7 modules in one item.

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
- [phase 8] [design] The live check of one item per session costs more than its item
  allows. Blocking question: run it as "Testing" says at a higher cost, or change the
  check so it fits about 300,000 units per run? Already chosen: the line 50,000, an
  item about twice that line, about 300,000 units per run, at most 2 runs
  (`docs/epics/one-item-sessions.md`, "Testing"). Measured 2026-10-26 in the toy
  `%TEMP%/one-item-sessions/toy`: a build starts at about 24,000 tokens after its
  reads, and each module with its tests adds about 4,500. A first run failed on an
  unclear rule of the toy spec (now fixed) and reached no part: 2 modules in 10 calls,
  121,576 units, the 5-hour use from 78% to 81%. Estimates from those numbers: at the
  line 50,000 the item needs about 10 modules, and one run costs about 500,000 units
  (400,000–650,000), about 12 points of the 5-hour use. At a line of 35,000 with about
  5 modules, a run costs about 300,000 units. Either run needs room in the 5-hour
  window: the loop stops at 90%.
- [phase 7] A headless build that met an unclear rule did not hand it over as D103
  says. It wrote its question into the `## Now` item, added no `[design]` entry and
  committed nothing: not `TODO.md`, and not the 2 modules it had finished with passing
  tests. Its reply ended with `AWAITING USER DECISION`. The loop then failed the
  session ("it left uncommitted changes in TODO.md"), and the next run would refuse to
  start on that tree. Toy of the phase 8 live check, session 3471cd12, 2026-10-26.
