# Test scope — run each full suite once per item

A build runs only the tests of what it changed while it works, and each full test suite
once, when its work is done. Decisions: D150 and D151 in `decision-log.md`.

## The problem

In circle-draw, test runs took half of every build session's working time, and the share
grew each week. Much of that time went to full suites that ran again and again inside one
item, and to commands that the 10-minute tool limit stopped with no result.

## Measured 2026-11-17

Source: circle-draw's 231 session logs, 2026-10-28 to 2026-11-16, read by scripts. Only
the main session's lines, no helpers. A run's time is from the call to its result;
background runs are not in the times. A "selected" run names a test file, or uses
`-gtest`, `-gselect`, `-k` or `::`; every other run is "full".

- **Share of time.** 121 build sessions: 28.1 h of active work, 14.7 h of it in test runs
  (52%). All sessions by week: 20%, 43%, 60% (week 46, the last full week).
- **The suites grew slow.** Full GUT, by GUT's own clock: 156 tests in 5 s (10-31), 285 in
  37 s (11-07), 371 in 166 s (11-09), 388 in 227 s (11-15). On 11-09 one test of
  `test_math_sums.gd` took 71 s, and the suite made 162,409 asserts. Full pytest: 186
  tests in 313–345 s; its slowest tests build whole levels, 14–35 s each.
- **Repeats.** 1.8 full runs per build session on average. 101 build sessions ran tests;
  full runs per session: 1 in 34 sessions, 2 in 29, 3 in 15, 4 in 7, 5 in 6, 7 in 2, 9 in
  1, none in 7. Of 218 full runs (12.0 h), 124 were not the session's last full run: 5.5 h,
  37% of all test time.
- **Cut runs.** 33 runs ended at the 10-minute limit (4.6 h) with no result. GUT and pytest
  chained in one command: 43 runs, 10 at the limit, 28 more between 5 and 10 minutes.
- **What full runs found.** 25 full runs failed. The output shows the failing file in 8:
  7 in a test file the session itself edited, 1 in another (`test_play_screen.gd`,
  10-31). 17 do not show the file, so this is weak evidence.
- **Tokens.** Test calls: 335 of 6,582 tool calls (5%), and 6% of the context sent again.
  After a run of 5 minutes or more, the next call wrote a median of 631 tokens to the
  cache, so long runs do not lose the cache. The cost is the owner's time, not tokens.
- **Areas.** 105 of 122 build sessions edited no file under `tools/` (Python). Two pytest
  files still read game files: `test_split.py` reads `scripts/play_config.gd`, and
  `test_build_level.py` (line 201) reads `levels/`.

Gain: at most about a third of the test time, from the repeats; not measured. The cut runs
are mostly among those repeats, and the selected runs that replace them cost part of it
back.

## The rule

`/goal` adds this paragraph to `skills/autonomous-development/SKILL.md`, section
Verification, directly after its first paragraph, word for word:

> **Test scope.** While you work, run only the tests of what you changed: the test files
> that name the changed files or what they define. When no test names them, wait for the
> full run. When the work is done, after your last change to code or data, run each full
> test suite of the project once, before the commit. Give each suite its own command with
> the tool's longest time limit; never put two suites in one command. If a suite fails
> because of this item, fix the cause and run every full suite again.

Cost: about 90 words, about 120 tokens in each build session. Calls: about the same, an
estimate — fewer repeated full runs, more small selected runs, and two commands where
there was one chained command.

## What it changes

- A commit is as safe as today: the full suites run after the last change to code or
  data, and again after every fix.
- The full run also checks acceptance criteria that name the full suites; no second run.
- A failure the item did not cause follows the global rules: it goes to `## Discovered`.
  A fix that goes nowhere ends at the skill's Stop rule.
- The skill names no test tool. A project's own test commands win; one command for all
  suites is fine while it finishes within the time limit.

## Ruled out

- Full suites only for the changed area at the end: it needs a list of shared files per
  project, and a missing entry hides a break (the two pytest files above).
- Full suites only at a phase end: a break stays on `main` for many items.
- Both suites at the same time in one command: about 4 minutes less per item in circle-draw,
  but mixed output and a harder rule.
- No tests for an item that changed only `.md` files: in this repo, tests read `SKILL.md`.
- A rule for a suite longer than the time limit: the skill already stops when "the
  environment can't establish correctness".
- Faster circle-draw tests: project work, recorded in circle-draw's `## Discovered`.

## Risks

1. One suite alone needs more than 10 minutes: the agent gets no result and stops by the
   skill's Stop rule. GUT grew from 5 s to 227 s in two weeks; the circle-draw entry
   records it.
2. The agent picks too few tests while it works: it finds its own bug at the end and runs
   the suites again. At most today's cost.
3. A project's own text asks for more tests. circle-draw's `TODO.md` asks that every step
   keeps the full suites passing; a step is one item, so it fits.

## How to check

No check run (it costs a build session). After about 10 circle-draw builds, measure their
session logs the same way and compare with the start: full runs per build session (1.8)
and the test share of active time (60% in week 46). A correct build runs each suite once,
and again after a fix. No measuring script stays in the repo.

## Review

Skeptic review, 2026-11-17: REVISE, ten objections, all verdicts agreed by the owner (D151).
