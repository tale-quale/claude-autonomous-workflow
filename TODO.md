# TODO

## Now

- [ ] [phase 7] The review effort in `auto_loop.py` — D131, D132 in
  `docs/epics/decision-log.md`. Design: `docs/epics/review-effort.md`, "The option",
  "The flow", "Lines", "The rules file", "Edge cases", "Testing".
  1. The pre-check of "Testing" first: 2 tiny headless runs in a scratch folder,
     expected 30,000–60,000 units. Write where the effort shows into the epic. If no
     source shows it, stop and hand the question over.
  2. `skills/brainstorming/auto_loop.py`: `--r-effort` with its help text; the prompt
     sentence `Review effort: <level>.` only when it differs from `--b-effort`; the pause
     and the review part with `--effort`, `--resume` and `review it`; the switch line,
     the warning and the run-start line; a cut resumes at the effort of its part; a
     second pause or no session id fails; the units and time of both parts.
  3. `skills/brainstorming/auto-design.md`: step 4 word for word from the epic; the same
     step in the copy of the rules file in `docs/epics/auto-loop.md`.
  4. The unit tests of "Testing"; change the old tests that the new rules break (the
     run-start line, the design prompt).
  Run no other headless test: the tests use a stand-in for `claude`.
  **Done when:** the pre-check is written in the epic,
  `python skills/brainstorming/test_auto_loop.py` passes, and `git ls-files --eol`
  shows the line endings of `auto-design.md` unchanged.

- [ ] [phase 7] The live check of the review effort, and the manual — D131, D132 in
  `docs/epics/decision-log.md`. Design: `docs/epics/review-effort.md`, "Testing", "The
  live check". After the item above. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: the probe and 1 headless session with a review, 150,000–400,000
  units; one run.
  1. Build the toy project of `docs/epics/auto-loop.md`, "Checks", part 5, in the
     scratch directory.
  2. From its root, run this repo's `skills/brainstorming/auto_loop.py` with
     `1 --review 0.01 --b-effort medium --r-effort high`. Check the report file and the
     session log with `grep`; never read a session's output whole. Stop at once if the
     session reports the account's limit, and count it as failed.
  3. It passes when every condition of "The live check" holds. Write the result, the
     cache numbers and the time of each part under "Testing" in the epic.
  4. `docs/auto-loop-manual.md`: `--r-effort` in the usage line and the options, with
     the example `--r-effort high` for a cheaper run; the run-start line with three
     efforts; the switch line and the warning. `docs/epics/auto-loop-unattended.md`:
     `--r-effort` in the command and the option list. `--help` names the same arguments
     and defaults.
  5. A `CHANGELOG.md` entry.
  If the second part does not run at the new effort, change no code: stop and report.
  **Done when:** every condition of "The live check" holds and the manual matches
  `--help`.

- [ ] [phase 7] The report names items by their title — D133, D134 in
  `docs/epics/decision-log.md`. Design: `docs/epics/short-report.md`, all sections.
  1. `skills/brainstorming/auto_loop.py`: the key and title of an item; matching by key
     with counts (closed, new, changed, removed), with `TODO_DONE.md` read before and
     after each session; the `Done:` lines of the final reply; decisions by ID at any
     heading level; no `First in line` at a build's start or in the next-step line.
  2. `skills/autonomous-development/SKILL.md`: the sentence of "The build skill", word
     for word.
  3. The unit tests of "Testing"; change the old tests that print `First in line` or
     full item texts.
  4. `docs/auto-loop-manual.md` as "The manual" says, and a `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes, and
  `git ls-files --eol skills/autonomous-development/SKILL.md` still shows `crlf`.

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
