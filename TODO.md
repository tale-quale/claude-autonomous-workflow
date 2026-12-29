# TODO

## Now

- [ ] [phase 1] The README gives credit for the `brainstorming` skill — D201. In
  `README.md`, under "License", add one short paragraph: the `brainstorming` skill and
  its review roles (`skills/brainstorming/review-roles.md`) began from the skills
  `brainstorming` and `multi-agent-brainstorming` of the collection
  `sickn33/agentic-awesome-skills` (https://github.com/sickn33/agentic-awesome-skills);
  the collection gives its written texts under CC BY 4.0 (link its `LICENSE-CONTENT`
  file); the owner rewrote the text. Before writing, search the collection's
  `docs/sources/sources.md` for `brainstorming` with a command, and read only the
  matching lines, never the whole file: when they name an earlier author or source for
  one of the two skills, name it and its license in the paragraph too. Closed when: the
  paragraph is in `README.md` with both skill names, the collection's link, the license
  name with its link, and the words that the text was changed; `CHANGELOG.md` has one
  line: the repo is public (D201) and the README gives the credit. Text check only, no
  headless run.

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
