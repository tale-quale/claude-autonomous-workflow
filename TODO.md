# TODO

## Now

- [ ] [phase 1] The cost heading of the design review's design names its measured
  reviews — D59 in `docs/epics/decision-log.md`; it builds on D53. In
  `docs/epics/design-review.md`, replace the heading `## Cost (estimates, not
  measured)` with `## Cost (estimates, and two measured reviews)`. Change nothing else.
  **Done when:** the file holds the new heading, a search for `not measured` in it
  finds nothing, and `git status --short` shows no other changed file.

- [ ] [phase 3] The auto triage report says what a confirmation does — D60 in
  `docs/epics/decision-log.md`; it builds on D47–D51. Design:
  `docs/epics/auto-triage.md`.
  1. In `skills/brainstorming/auto-triage.md`, step 6, replace `If the list holds a
     proposal, ask: "Confirm a proposal by its number, or change a route."` with this
     text, word for word, and keep the file's line endings:
     `If the list holds a proposal, say: "A proposal you confirm becomes your decision, and its entry leaves `## Discovered`. A proposal you do not name stays there with `[owner]`." Then ask: "Confirm a proposal by its number, or change a route."`
     Change nothing else in the file.
  2. In `docs/epics/auto-triage.md`, bring the text in line: the copy of step 6 in the
     code block holds the same line as the side file; step 7 of the numbered flow says
     that the report first tells what a confirmation does and what happens to a
     proposal the owner does not name; the last check bullet ("the reply reports each
     decision in one line…") names the two new sentences before the question.

  Run no headless test: the change is report text only.
  **Done when:** step 6 is the same line in both files; a search for `becomes your
  decision` finds it in both; and `python skills/brainstorming/test_judge.py` passes.

## Discovered
