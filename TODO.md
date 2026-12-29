# TODO

## Now

- [ ] [phase 1] The README gets a GitHub look and a logo — D225, D226. Build exactly
  what `docs/epics/readme-style.md` says, sections 1 to 7; it is the only design file to
  read.
  1. Create `docs/assets/logo.svg` with the SVG text of section 1. Compute the contrast
     of its three colors against `#ffffff` and `#0d1117`; change a color's lightness
     only when it is under 3:1.
  2. Change `README.md`: the title block (section 2), the four badges (section 3), the
     four alert boxes (section 4), the three folding blocks (section 5), the fresh
     numbers with "as of December 2026" (section 6), the small moves (section 7).
     `README.md` has LF line endings; keep them.
  3. Run the checks of the epic's "Checks" with a throw-away script, and do not commit
     the script.
  4. `CHANGELOG.md`: one entry.
  Closed when: every check of "Checks" passes; `git diff` shows no changed `##` heading
  line in `README.md`; `git ls-files --eol README.md` still shows `w/lf`. Text and one
  picture only: no unit tests to write. The owner's look at the page on GitHub after a
  push does not hold this item open.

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
