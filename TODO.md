# TODO

## Now

## Discovered

- [phase 3] The docstring of `judge.py` names its design at
  `~/.claude/docs/epics/auto-triage.md` — skills/brainstorming/judge.py, the line
  "Design:". The folder `~/.claude/docs/epics` does not exist; the file lies in
  `docs/epics/` of the workflow repo. Seen while adding the design mode.
- [phase 3] `python judge.py < file` gives the script an empty standard input on this
  PC, and it answers `bad input: not JSON` with exit code 2. `python` is the pyenv-win
  batch shim; a pipe and a heredoc deliver the input, and so does `python.exe` called
  directly. Measured 2026-10-07 in Git Bash with a file of 669 bytes: 0 bytes arrived.
- [phase 4] The report file of a run is named by the minute the run started,
  `<project folder>-<YYYYMMDD-HHMM>.txt` — skills/brainstorming/auto_loop.py, `stamp()`
  and `Run.save()`. A second run that starts in the same minute overwrites the file of
  the first. Seen in the dry run of 2026-10-07: three runs with a stand-in for `claude`
  left one file.
- [phase 4] A design session reviewed a decision that changes nothing — the live run
  of 2026-10-07, `docs/epics/auto-loop.md`, "Checks", part 5. `judge.py` answered
  `review 0.14` at the review line 0.01; the session started one helper, wrote the
  objections into the log and reported `AUTO DESIGN parked`. The design says that a
  `parked` decision gets no review; `skills/brainstorming/auto-design.md` has no step
  that says so.
