# TODO

## Now

- [ ] [phase 11] Nine skills become slash-only — D164. Design:
  `docs/epics/workflow-audit.md`, Part 4. Run the first Haiku run; add the nine keys to
  `skillOverrides` in `~/.claude/settings.json`; run the second Haiku run; add the nine
  names to the list in `docs/epics/cheaper-sessions.md`, Part 1. `claude-approvals` gets
  no key. Closed when: the second run lists none of the nine, and a name it still lists
  stays and is named in the report, with no second try; "The skills' result" in the epic
  holds the start-up tokens of both runs; `CHANGELOG.md` has its line.
  First run done (2026-12-20). Waits for the owner: the permission system refused the
  write to `~/.claude/settings.json`.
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
