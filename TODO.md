# TODO

## Now

- [ ] [phase 3] Switch Jev to 1.16 (D220). Design: `docs/epics/auto-triage.md`, "The switch to Jev 1.16".
  1. `skills/brainstorming/judge.py`: `MODEL = "typesafe/jev-1.16"`. Nothing else in the script changes.
  2. `skills/brainstorming/test_judge.py`: the model name in requests and answers becomes 1.16 (`typesafe/jev-1.16`, and the dated answer form `typesafe/jev-1.16-<date>`), in 4 places.
  3. Docs that name the current model: `docs/epics/auto-triage.md` (the line "Jev is TypeSafe's decision model" and the `"model"` line of the request body), and the `judge.py` line in `docs/epics/genre-research.md`. Old records keep their version: `CHANGELOG.md`, the decision log, the measured parts, "The switch to Jev 1.14".
  4. Done when: `python skills/brainstorming/test_judge.py` passes; `judge.py --cases skills/brainstorming/judge_cases.json` and `judge.py --design --cases skills/brainstorming/design_cases.json` both exit 0 (about 53 Jev calls, under one cent); `grep -rn "jev-1.14" skills/ --include=*.py` finds nothing; a `CHANGELOG.md` line. If a live check fails, stop and report its lines; do not change cases, lines, questions or the policy.
  **Status 2026-12-29:** steps 1 to 3 are done, and the unit tests pass. This item waits
  for the owner to run the two live checks of step 4 in their own terminal. A build
  session of the loop has no `OPENROUTER_API_KEY`, on purpose (`auto-loop.md`). Still
  owed after they pass: the `CHANGELOG.md` line and the tick.

- [ ] [phase 15] The lock test passes inside a session of the loop (D221).
  1. `skills/brainstorming/test_auto_loop.py`,
     `test_lock_e_every_worker_environment_names_the_worker`: remove `AUTO_LOOP_WORKER`
     from `os.environ` for the length of this test, before `run_loop`, and restore it
     after (`mock.patch.dict(os.environ)`, then `os.environ.pop("AUTO_LOOP_WORKER", None)`).
     Both checks stay. `auto_loop.py` does not change.
  2. Done when: `python skills/brainstorming/test_auto_loop.py` passes with
     `AUTO_LOOP_WORKER=1` set and with it unset; a `CHANGELOG.md` line.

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
