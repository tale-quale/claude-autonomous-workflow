# TODO

## Now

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
