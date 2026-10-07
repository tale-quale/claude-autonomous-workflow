# TODO

## Now

- [ ] [phase 3] The docstring of `judge.py` names the real place of its design — D70
  in `docs/epics/decision-log.md`. In `skills/brainstorming/judge.py`, replace the
  docstring line `Design: ~/.claude/docs/epics/auto-triage.md.` with
  `Design: docs/epics/auto-triage.md in the workflow repo.` Change nothing else, and
  keep the file's line endings.
  **Done when:** a search for `~/.claude/docs` in `skills/brainstorming/` finds
  nothing, `python skills/brainstorming/test_judge.py` passes, and `git status --short`
  shows no other changed file.

- [ ] [phase 3] The rules say how the JSON reaches `judge.py` — D71 in
  `docs/epics/decision-log.md`; it builds on D50 and D66. Designs:
  `docs/epics/auto-triage.md` and `docs/epics/auto-loop.md`. `judge.py` stays as it is.
  1. In `skills/brainstorming/auto-triage.md`, step 4, replace `with a JSON list on
     standard input, one object per proposal:` with this text, word for word:
     `with a JSON list on standard input, by a pipe or a heredoc and never by `< file`, one object per proposal:`
  2. In `skills/brainstorming/auto-design.md`, step 3, replace `with a JSON list of one
     object on standard input:` with this text, word for word:
     `with a JSON list of one object on standard input, by a pipe or a heredoc and never by `< file`:`
  3. Bring the two copies in line: step 4 in the code block of
     `docs/epics/auto-triage.md`, "The skill texts", and step 3 in
     `docs/epics/auto-loop.md`, "The rules file". Each copy holds the same line as its
     side file.
  4. In `docs/epics/auto-triage.md`, "Edge cases", add one bullet with the measured
     fact: on the owner's PC `python` is the pyenv-win batch shim, and `python judge.py
     < file` delivers 0 bytes, so the script answers `bad input: not JSON` with exit
     code 2; a pipe and a heredoc deliver the input. Measured 2026-10-07 in Git Bash
     with a file of 669 bytes. Name D71.

  Change nothing else in the four files, and keep their line endings. Run no headless
  test: the change is rules text only.
  **Done when:** steps 1 and 2 are the same line in a side file and in its copy; a
  search for `never by` finds it in the four files; `python
  skills/brainstorming/test_judge.py` and `python skills/brainstorming/test_auto_loop.py`
  pass.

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
