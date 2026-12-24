# TODO

## Now

- [ ] [phase 999] The owner's check of Ctrl+X in a real console — D158, D160. Design:
  `docs/epics/soft-stop.md`, "The owner's check". It waits for the owner: only he can
  press a key in a real run. After the item above. Closed when he says that the three
  conditions held; a key line that does not come is a finding for `## Discovered`.

- [ ] [phase 12] The role proposal in the summary message of a brainstorming session —
  D184, D186. Design: `docs/epics/role-proposal.md`. Add the three texts of the epic,
  "The exact words", word for word and at the places it names: the sentence in step 1
  and the bullet in step 3 of `skills/brainstorming/SKILL.md`, and the sentence in
  `skills/brainstorming/auto-design.md`. Change nothing else. Closed when the text
  checks of the epic, "Testing", pass, the full test suites pass, `CHANGELOG.md` has its
  line and `PLAN.md` marks phase 12 done.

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
- [phase 5] [owner] `/find-skill --update` (`skills/find-skill/skill_update.py`) downloads the
  community collection into the library with no check of the skill texts for hidden
  instructions: a search of the script for scan, inject, unicode, hidden and malicious
  found only its checksum code (2026-12-23). "Choosing project skills" copies a chosen
  folder whole into a project; `outer_audit_tool` has four such folders. A study
  confirmed 157 malicious skills among 98,380 community skills (arXiv 2602.06547).
  `outer_audit_tool` gets a scan script for single source files (its D188,
  `scripts/skill_source_scan.py`), not built yet. Measured 2026-12-23 on 7,222 text
  files of the library: 0 hold Unicode tag characters (U+E0000-E007F) or text-direction
  controls (U+202A-202E, U+2066-2069); 16 skills hold a phrase like "ignore previous
  instructions", among them ordinary security skills. The scan took 118 s in one process.
- [phase 13] [owner] [draft] Role learning: the owner wants role skills that gain
  knowledge the model lacks and keep it per project (2026-12-23). The direction, its
  open points and the review stand in `docs/epics/role-learning.md`, D187 to D192. It
  waits for the owner's word. A good moment: about 10 lines for one role in
  `docs/business/role-notes.md` of `outer_audit_tool`, where weak answers of the roles
  are collected (D192). A session on this entry starts from the epic file and first sorts
  the collected lines by cause.
