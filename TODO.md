# TODO

## Now

- [ ] [phase 14] **14.3 The owner watches one real run** — D202. Design:
  `docs/epics/loop-viewer.md`, "Proof", step 3. After 14.2. It waits for the owner:
  only he sees a real terminal beside a real run. He runs
  `python ~/.claude/skills/brainstorming/watch_loop.py` in the project folder of a
  running loop. Closed when he says that it is good; then mark phase 14 done in
  `PLAN.md`, and add a `CHANGELOG.md` line. What he finds wrong is a finding for
  `## Discovered`.
- [ ] [phase 15] **15.1 The hook of the loop lock** — D209, D210, D212, D213. Design:
  `docs/epics/loop-lock.md`; read it whole first. In this order:
  1. "Proof", step 1: the one or two headless runs with `--settings` and a temp file.
     Start them from PowerShell. Note which command form starts the hook; the later
     steps and 15.2 use it. If neither form works, stop and report.
  2. New `skills/brainstorming/loop_lock.sh` and `skills/brainstorming/loop_lock.py`:
     "The hook" whole.
  3. New `skills/brainstorming/test_loop_lock.py`: tests 1 to 5 of "Testing".
  Do not touch `~/.claude/settings.json` and `auto_loop.py`; 15.2 does.
  Closed when: `python test_loop_lock.py` passes; the result of step 1 and the command
  form stand in the commit message; `CHANGELOG.md` has a line.
- [ ] [phase 15] **15.2 The loop makes the lock, and the hook is installed** — D211,
  D213. Design: `docs/epics/loop-lock.md`, "The lock file", "The loop's own sessions",
  "Install", "Proof". After 15.1. Build:
  - In `skills/brainstorming/auto_loop.py`: the project folder by the walk up, the
    lock with its thread, the delete at the end, the report sentence when there is no
    lock, and `AUTO_LOOP_WORKER=1` for every `claude` process the loop starts. Find
    the places with a search for `Popen` and `environ`; do not read the file whole.
  - In `test_auto_loop.py`: the tests of "Testing", last paragraph.
  - "Proof", step 3: the two headless runs, started from PowerShell.
  - Then the hook entry in `~/.claude/settings.json`, with the command form of 15.1;
    read the file first and change nothing else in it. `README.md` and
    `docs/auto-loop-manual.md` as "Install" says.
  Closed when: both test files pass; proof step 3 holds, and its two results stand in
  the commit message; a new manual session lists no hook error; `PLAN.md` marks phase
  15 done; `CHANGELOG.md` has a line.

- [ ] [phase 16] **16.1 The red-first measurement** — D216, D217. Design:
  `docs/epics/agent-skills-ideas.md`, Part 3; read that part, and no other part. Build:
  - New `docs/epics/red-first-measure.py`, as "The script" to "Per commit" say. It
    takes a project folder and the kind of run (`unittest` or `pytest`) as arguments
    and prints the counts and the list of "The result". It writes only into temp
    folders and never into a project.
  - Run it once on this repo and once on
    `C:/Users/taleq/Develop/Cybersecurity/outer_audit_tool`. Give each run its own
    command with the tool's longest time limit.
  - Write the two results into "Result" of the epic, in place of its one line. For a
    project that was not measured, write the reason.
  - Append one entry to `## Discovered`: `[phase 16] [owner] [draft] Red-first: <the
    count of new tests and of those that passed on the old code, per project>. The
    owner decides whether the build skill gets a red-first rule. Numbers:
    docs/epics/agent-skills-ideas.md, "Result". A session on this entry starts from
    that file.`
  Change no skill file and no `CLAUDE.md`. No headless run.
  Closed when: the script is committed; "Result" holds, per project, the counts or the
  reason; for each measured project the five result counts and the renamed count add
  up to its count of new test functions; the `## Discovered` entry is there; `PLAN.md`
  marks phase 16 done; `CHANGELOG.md` has a line.

## Discovered

- [phase 1] [owner] `PLAN.md` has 153 lines before phase 16 and about 163 with it. The global
  `CLAUDE.md` says under 150. Counted 2026-12-29.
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
