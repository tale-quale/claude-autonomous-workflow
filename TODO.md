# TODO

## Now

- [ ] [phase 4] The design mode of `judge.py` — D63, D64, D67, D68 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "The check: the
  design mode of `judge.py`" and "Checks", parts 1 and 2. Build exactly what it says;
  every choice is made there.
  1. In `skills/brainstorming/judge.py`, add the three forms with `--design`: the
     input with `entry` or `phase`, the request with the three questions and no
     `policy`, the rule with `WAIT_LIMIT = 0.6` and `DEFAULT_REVIEW = 0.70`, and the
     output. The mark `[draft]` leaves an entry's text. The three old forms keep their
     behavior. LF, standard library only.
  2. Write `skills/brainstorming/design_cases.json`: the 35 cases of "The live check".
     18 take their texts from `judge_cases.json`; 17 are in the design, word for word.
  3. Add the 10 tests of part 1 to `skills/brainstorming/test_judge.py`.
  4. Run the live check of part 2 once. It needs the user variable
     `OPENROUTER_API_KEY`. Without the key, do not tick this item: report that it
     waits for the owner to set the variable. If the check fails, change no case, no
     question and no limit: stop and report the lines.
  **Done when:** `python skills/brainstorming/test_judge.py` passes with the old and
  the new tests, and the live check of part 2 exits with code 0. Its lines go into the
  design, under "Measured".
- [ ] [phase 4] The loop script and the rules file — D62, D65, D66, D68, D69 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "How a run works",
  "The four sessions", "The rules file", "The script" and "Checks", parts 3 and 4.
  After the design mode item. Build exactly what it says; every choice is made there.
  1. Write `skills/brainstorming/auto-design.md` word for word, LF.
  2. Write `skills/brainstorming/auto_loop.py` and
     `skills/brainstorming/test_auto_loop.py`, LF, standard library only. Starting a
     session and running git are one function each, and the tests replace both. No
     test starts a session.
  3. Run the text checks of part 4.
  4. `README.md`: one short part, "The auto loop" — the command line to copy, the
     limit of sessions, what ends a run, where the owner finds what waits for him, and
     where the summary of a run is saved. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes with the 13
  tests of part 3; the text checks of part 4 pass; and `python
  skills/brainstorming/auto_loop.py 0` prints one line, exits with code 2 and starts
  no session.
- [ ] [phase 4] The live run of the auto loop — D62–D69 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop.md`, "Checks", part 5.
  After the loop script item. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: one run with 2 headless sessions, 250,000–450,000 units; one more run
  only for a permission problem, as on 2026-10-05.
  1. Build the toy project of part 5 in the scratch directory.
  2. From the root of the toy project, run this repo's
     `skills/brainstorming/auto_loop.py` with `2 --review 0.01`, and save the output
     to a file. Check that file with `grep`; never read a session's output whole.
     Stop at once if a session reports the account's limit, and count it as failed.
  3. Write the result into the design, under part 5: the report lines, the cost of
     each session, and which conditions held. Put the units of session 2 into "Cost".
  4. In `PLAN.md` mark the phase 4 line done when every condition held.
  If session 2 asks a question or refuses to decide, change no rules file, no skill
  text and not the global `CLAUDE.md`: stop and report.
  **Done when:** every condition of part 5 holds.

## Discovered
