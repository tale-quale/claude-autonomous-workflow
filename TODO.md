# TODO

## Now

- [ ] [phase 4] A run never overwrites the report of another run — D72 in
  `docs/epics/decision-log.md`; it builds on D69. Design: `docs/epics/auto-loop.md`,
  "The report".
  1. In `skills/brainstorming/auto_loop.py`, `Run.save()`: when the file
     `<project folder>-<stamp>.txt` already exists in the reports folder, take
     `<project folder>-<stamp>-2.txt`, then `-3`, and so on — the first name that does
     not exist. The line `saved:` names the file that was written. `stamp()` stays as
     it is.
  2. In `skills/brainstorming/test_auto_loop.py`, add a test: two runs with the same
     stamp leave two files, the second one ends in `-2.txt`, and the first file still
     holds the lines of the first run.
  3. In `docs/epics/auto-loop.md`, bring the text in line: the bullet about the file's
     name under "The report", and the line about the time in the name under "Built
     2026-10-07: details that this design left open". Both say that a name that exists
     gets `-2`, `-3` and so on (D72).

  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes with the old
  tests and the new one.

- [ ] [phase 4] The rules of a design session say that "nothing changes" gets no
  review — D73 in `docs/epics/decision-log.md`; it builds on D64 and D68. Design:
  `docs/epics/auto-loop.md`, "A decision of the model".
  1. In `skills/brainstorming/auto-design.md`, step 4, replace `On `review`, write the
     design to its epic file and run` with this text, word for word:
     `A decision that changes nothing gets no review: go on with step 6. Otherwise, on `review`, write the design to its epic file and run`
     Change nothing else in the file, and keep its line endings.
  2. In `docs/epics/auto-loop.md`, "The rules file", bring the copy of step 4 in line:
     it holds the same line as the side file.

  Run no headless test: the change is one sentence of rules text.
  **Done when:** step 4 is the same line in both files; a search for `gets no review:`
  finds it in both; and `python skills/brainstorming/test_auto_loop.py` passes.

## Discovered
