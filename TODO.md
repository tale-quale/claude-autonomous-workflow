# TODO

## Now

- [ ] [phase 14] **14.5 `--watch`: the loop shows the viewer's screen** — D222, D223,
  D224. Design: `docs/epics/loop-viewer.md`, the section "Inside the loop: `--watch`"
  and the `--watch` parts of "Testing". Find them with a search; do not read the file
  whole. Build:
  - `skills/brainstorming/watch_loop.py` (read it whole, about 7,000 tokens): `Viewer`
    takes an optional report path and then follows only that file; a method `show`
    does one look and prints the newest sentence without the quiet read. In
    `test_watch_loop.py`: tests 17 and 18.
  - `skills/brainstorming/auto_loop.py` (about 22,000 tokens; do not read it whole).
    Find with a search and read only `main`, and in `Run`: `say`, `save`, `check_key`,
    `sleep_until`, `pause`, `loop`, and the call of `start_session` that passes
    `self.check_key`. Build the section's parts "How it works", points 1 to 7, and
    "When the viewer fails" whole. The function that makes the viewer loads
    `watch_loop` inside itself, and the tests replace it.
  - `skills/brainstorming/test_auto_loop.py` (about 53,000 tokens; never read it
    whole). Read its helpers, from `def todo` to the end of `run_loop`, and one test of
    `--ask`, found with a search. Add the `--watch` tests of "Testing", all of them.
  - `docs/auto-loop-manual.md`: the option in the list of the loop's options; in the
    part on watching a run, the one-terminal way with its limits (a text selection in
    the classic console holds the loop; `--w` alone is not clear). The usage texts at
    the top of `auto_loop.py` and `watch_loop.py`. `README.md` only where it lists the
    loop's options; find the place with a search for `--ask`.
  Closed when: `python skills/brainstorming/test_watch_loop.py` and
  `python skills/brainstorming/test_auto_loop.py` pass; `python
  skills/brainstorming/auto_loop.py --help` shows `--watch`; one of the new tests shows
  that a run without the option does not load `watch_loop`; `CHANGELOG.md` has a line.
  The item starts no headless `claude` run.
- [ ] [phase 14] **14.6 The owner watches one real run with `--watch`** — D222. Design:
  `docs/epics/loop-viewer.md`, "Proof", point 4. After 14.5. Nothing to build: this item
  waits for the owner. The owner starts one real run with `--watch` in a Windows
  console and says that it is good. Closed on the owner's word.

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
