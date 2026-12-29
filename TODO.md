# TODO

## Now

- [ ] [phase 14] **14.1 The viewer follows a run and prints it** — D202, D203, D204, D205,
  D207. Design: `docs/epics/loop-viewer.md`; read it whole first. Build, without colours
  and without the status line:
  - In `skills/brainstorming/auto_loop.py`, `start_lines` writes `Process id: <N>.` as
    its last sentence, with `console=False`. Read only `start_lines` and `say`; find
    them with a search, and do not read the file whole. `test_auto_loop.py` gets the one
    test of "Testing", last paragraph; find the tests of the start lines with a search.
  - New `skills/brainstorming/watch_loop.py`: "The two sources" whole, "The three
    levels" with the plain header `== Session 4 · build ==` and the bar `|`, "The lines",
    and "How it starts" whole. A warning sentence prints like any report sentence; one
    function tells whether a sentence is a warning, and 14.2 colours by it. Of "How a
    run ends": only the normal end, `RUN ENDED`.
  - New `skills/brainstorming/test_watch_loop.py`: tests 1 to 11 and 15 of "Testing"; of
    test 11 the levels and the function that tells a warning sentence.
  Closed when: `python test_watch_loop.py` and `python test_auto_loop.py` pass; proof
  step 2 of the design holds, and its numbers stand in the commit message; the
  `CHANGELOG.md` has a line.
  Built 2026-12-29; all of these pass. It waits for the `[design]` entry "The 20-line
  rule of the viewer" in `## Discovered`: only `BLIND_LINES` in `watch_loop.py`, its
  check in `read_transcript` and the tests 10b and 10c may still change.
- [ ] [phase 14] **14.2 Colours, the status line and the process check** — D205, D206,
  D207. Design: `docs/epics/loop-viewer.md`, "The colours", "The status line", "How a
  run ends", "The loop's one change". After 14.1. Build in `watch_loop.py`: the ANSI
  start with `ctypes` and its fallback; the colours of the table, the header line and
  the bar `│` in the session's colour; the status line with all its parts and its
  drawing rules; `still running`, also as a line every 5 minutes without a terminal;
  the process check and `LOOP PROCESS IS GONE`. In `test_watch_loop.py`: tests 12, 13,
  14 and 16, and the rest of test 11. In `docs/auto-loop-manual.md`: a short part "Watch
  a run" with the command, what the three levels and the marks mean, and the two
  accepted limits of D205; one line in "FILES" for the process id sentence of the
  report. Closed when: both test files pass; proof step 2 holds again with colours on
  (the output holds ANSI codes with a terminal stand-in, and none without);
  `CHANGELOG.md` has a line.
- [ ] [phase 14] **14.3 The owner watches one real run** — D202. Design:
  `docs/epics/loop-viewer.md`, "Proof", step 3. After 14.2. It waits for the owner:
  only he sees a real terminal beside a real run. He runs
  `python ~/.claude/skills/brainstorming/watch_loop.py` in the project folder of a
  running loop. Closed when he says that it is good; then mark phase 14 done in
  `PLAN.md`, and add a `CHANGELOG.md` line. What he finds wrong is a finding for
  `## Discovered`.

## Discovered

- [phase 14] [design] The 20-line rule of the viewer gives false alarms. Blocking question:
  when does the viewer say that it understands no line of the transcript? The owner
  accepted "20 new whole lines and none of them counted" (D207, point 1). Measured
  2026-12-29 on the 638 loop sessions whose transcript is still there: Claude Code writes
  up to 37 lines, median 26, before the first line that counts. In 363 sessions these are
  20 or more. In 222 of them the first counted line comes more than 1 second after line
  20 (at most 4.5 seconds), so a viewer that looks once a second warns falsely. All 638
  transcripts have a line that counts. Item 14.1 is built with the rule as it was
  accepted, and waits. Files: `docs/epics/loop-viewer.md`, "A blind viewer says so" and
  test 10; `skills/brainstorming/watch_loop.py`, `BLIND_LINES`.
- [phase 8] [owner] [draft] 4 of the 28 builds of that nono-grid run grew past the item size guide of
  about 100,000 tokens of context: 129,000, 147,000, 178,000 and 201,000. The largest,
  the Klein grid pilot (10 subjects with pictures, 112 calls), used 2.37 million units,
  39% of one 5-hour window, and left the item waiting for the owner's look at its
  sheet. Measured from the session logs, 2026-10-27. Audit of 2026-12-20, D167: 36 of
  146 builds grew past 100,000 and used 56% of all build units, 51% with cache reads
  counted at 0. Of 34 long builds, 23 closed an item (68%; normal builds 66%), 17 changed
  more than 4 code files, and 26 ran live tools 5 times or more. The split waits for the
  live check of D162, which adds here whether cache reads count toward the plan limit.
  Live check of 2026-12-20: Reads: unclear — E1 is 1.94 points, under 4. Run C read
  5.1 million tokens and cost 1 point (whole percents); `workflow-audit.md`, "The check's
  result".
  Draft design: `docs/epics/long-builds-entry.md`. A session on this entry starts from
  that file.
- [phase 12] [owner] [draft] The review of role answers in the loop is not built: the
  owner chose roles with no review now (D194, 2026-12-23). It waits for two facts:
  `/review-role-answer` is built in `outer_audit_tool` (its D215), and one real review
  is measured there. The count line of the loop will show how often a role's answer
  changes a design. Draft design: `docs/epics/roles-in-loop.md`, "Later: the review of
  role answers". A session on this entry starts from that file.
- [phase 13] [owner] [draft] Role learning: the owner wants role skills that gain
  knowledge the model lacks and keep it per project (2026-12-23). The direction, its
  open points and the review stand in `docs/epics/role-learning.md`, D187 to D192. It
  waits for the owner's word. A good moment: about 10 lines for one role in
  `docs/business/role-notes.md` of `outer_audit_tool`, where weak answers of the roles
  are collected (D192). A session on this entry starts from the epic file and first sorts
  the collected lines by cause.
