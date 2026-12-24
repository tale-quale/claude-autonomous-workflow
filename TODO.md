# TODO

## Now

- [ ] [phase 999] The owner's check of Ctrl+X in a real console — D158, D160. Design:
  `docs/epics/soft-stop.md`, "The owner's check". It waits for the owner: only he can
  press a key in a real run. After the item above. Closed when he says that the three
  conditions held; a key line that does not come is a finding for `## Discovered`.
- [ ] [phase 5] `skill_update.py` holds back a folder with hidden characters — D193.
  Design: `docs/epics/skill-update-hidden-characters.md`. It does not wait for the
  item above.
  1. `skills/find-skill/skill_update.py`: one function that returns the first hit of
     a folder (the place and the code point) or nothing, by the rules of "The check";
     the state `hidden` in `planned()`, only for a folder that would be `new` or
     `updated`; the report line of "The report", printed only on a hit; the module
     text at the top.
  2. `skills/find-skill/test_skill_update.py`: every case of "Testing".
  3. Run the function once over every top-level folder of the real library
     `~/.claude/skills-archive/`, by a one-off command with no new flag. Write the
     number of hits and the time into the epic, "The build's own check". A hit is a
     finding for `## Discovered`, not a reason to change the library.
  4. `docs/epics/skill-library-update.md`: the table of states and "The report" name
     the state `hidden` and point to the epic. A `CHANGELOG.md` entry.
  Run no update of the real library and no headless test.
  Done when `python skills/find-skill/test_skill_update.py` passes, the tag character
  test fails without the change of step 1, and the epic holds the result of step 3.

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
- [phase 13] [owner] [draft] Role learning: the owner wants role skills that gain
  knowledge the model lacks and keep it per project (2026-12-23). The direction, its
  open points and the review stand in `docs/epics/role-learning.md`, D187 to D192. It
  waits for the owner's word. A good moment: about 10 lines for one role in
  `docs/business/role-notes.md` of `outer_audit_tool`, where weak answers of the roles
  are collected (D192). A session on this entry starts from the epic file and first sorts
  the collected lines by cause.
