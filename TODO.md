# TODO

## Now

- [ ] [phase 1] **Done phases in `PLAN.md` are cut by a script** — D218, D219. Design:
  `docs/epics/plan-cut.md`; build "The script" and "Testing" as written there.
  1. `skills/autonomous-development/cut_plan.py`: new, built like `cut_log.py`.
  2. `skills/autonomous-development/test_cut_plan.py`: the cases 1–8 and 10 of "Testing".
  3. `skills/autonomous-development/move_done.py`: call the cut where `cut_log.cut` is
     called; case 9 in `test_move_done.py`.
  4. `skills/autonomous-development/SKILL.md`, step 8: the one changed sentence of the
     epic, word for word. Change nothing else in the file.
  5. `README.md`: one line for the new script, where `cut_log.py` is named, if it is.
  Done when both test files and `test_cut_log.py` pass; and, after this item is closed
  by the script itself, `wc -l PLAN.md` gives less than 150, every phase heading is
  still there, phase 14 is byte-equal, and a second run of `cut_plan.py` changes
  nothing. Then write the lines and bytes of `PLAN.md`, before and after, under a new
  heading "Result" in the epic, and add a `CHANGELOG.md` line.
- [ ] [phase 14] **14.3 The owner watches one real run** — D202. Design:
  `docs/epics/loop-viewer.md`, "Proof", step 3. After 14.2. It waits for the owner:
  only he sees a real terminal beside a real run. He runs
  `python ~/.claude/skills/brainstorming/watch_loop.py` in the project folder of a
  running loop. Closed when he says that it is good; then mark phase 14 done in
  `PLAN.md`, and add a `CHANGELOG.md` line. What he finds wrong is a finding for
  `## Discovered`.
## Discovered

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
- [phase 16] [owner] [draft] Red-first: this repo has 185 new tests, and 15 of them passed
  on the old code (8%); `outer_audit_tool` has 289, and 32 passed (11%). The owner decides
  whether the build skill gets a red-first rule. Numbers:
  docs/epics/agent-skills-ideas.md, "Result". A session on this entry starts from that
  file.
