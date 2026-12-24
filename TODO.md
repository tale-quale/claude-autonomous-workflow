# TODO

## Now

- [ ] [phase 12] The live check of the roles rule — D198. Design:
  `docs/epics/roles-in-loop.md`, "The live check". After the item above.
  1. Build the toy with its three additions, and commit them in the toy's git folder.
  2. Run it once, as "The run" says. The owner agreed to the cost, about 150,000 to
     250,000 units.
  3. Write the result into the epic under "The live check's result": the five
     conditions, the session's units and its tokens by type.
  4. All five conditions hold: mark phase 12 done in `PLAN.md`, and add a `CHANGELOG.md`
     line.
  A condition fails: change no code and no rule text. The facts go to `## Discovered`,
  and this item stays open and says that it waits for a design session. No second run.
  Steps 1 to 3 are done, 2026-12-23: conditions 1, 3 and 5 held, 2 and 4 failed. It waits
  for a design session on the `[phase 12] [design]` entry in `## Discovered`.
- [ ] [phase 12] The epics of `checkup` say that no role runs in the loop — D194, D197.
  It waits for the owner: a session of this repo does not write in another project, and
  a loop run was active there on 2026-12-23. The list: `docs/epics/roles-in-loop.md`,
  "What changes in `checkup`". A session in `outer_audit_tool` corrects the three
  sentences and records the two facts. Closed when he says that it is done.
- [ ] [phase 999] The owner's check of Ctrl+X in a real console — D158, D160. Design:
  `docs/epics/soft-stop.md`, "The owner's check". It waits for the owner: only he can
  press a key in a real run. After the item above. Closed when he says that the three
  conditions held; a key line that does not come is a finding for `## Discovered`.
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
- [phase 12] [design] A loop design session used a role and wrote no role line, so the run
  counted 0 roles. Seen in the live check of 2026-12-23, its only run: conditions 2 and 4
  failed. The finding of `/wording` stands in the toy's D2, and the only text of the
  session was its final reply. `auto-design.md`, step 2, asks for a `PROGRESS:` line per
  role; `PROGRESS_RULE` in `auto_loop.py` says to write none in the final reply. The
  blocking question: how does a role used in a loop design reach the run's lines and its
  count? The owner already chose a line per role, a none line and a count at the end
  (D196), and no second run of this check. Facts and numbers: `docs/epics/roles-in-loop.md`,
  "The live check's result".
- [phase 13] [owner] [draft] Role learning: the owner wants role skills that gain
  knowledge the model lacks and keep it per project (2026-12-23). The direction, its
  open points and the review stand in `docs/epics/role-learning.md`, D187 to D192. It
  waits for the owner's word. A good moment: about 10 lines for one role in
  `docs/business/role-notes.md` of `outer_audit_tool`, where weak answers of the roles
  are collected (D192). A session on this entry starts from the epic file and first sorts
  the collected lines by cause.
