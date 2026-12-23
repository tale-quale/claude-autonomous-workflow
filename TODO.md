# TODO

## Now

- [ ] [phase 7] A build that the run answered leaves "Waits for you:" — D178, D179.
  Design: `docs/epics/waits-list.md`, "A build that the run answered leaves the list
  (D178)", rules 1–8, with its edge cases and testing.
  1. `skills/brainstorming/auto_loop.py`: each `Wait` keeps the entries, without marks,
     that its build added with the `[design]` mark; an entry with no text is not kept.
     When a design session ends as `decided`, take its entry off every wait that keeps
     it, with the same text match as the hand-over check in `settle`. A wait that kept
     at least one entry and keeps none now is answered, and it stays in `self.waits`.
     The end list skips it. `Full replies:` prints it under the head line `Build in
     session N no longer waits: session M decided what it handed over. Its reply:`.
     The line `Session N no longer waits: session M decided what it handed over.` joins
     the deciding session's change lines as the last one, so it prints live and in
     "What the run did". The blocked set and `self.handover` stay as they are (D141,
     D166).
  2. `skills/brainstorming/test_auto_loop.py`: tests 1–8 of "Testing (D178)".
  3. `docs/auto-loop-manual.md`, "Waits for you": one or two sentences: such a build is
     not listed, its reply stays in the file, and the new line. A `CHANGELOG.md` entry.
  Run no headless test: the tests use a stand-in for `claude`.
  Done when `python skills/brainstorming/test_auto_loop.py` passes, and test 1 fails
  without the change of step 1.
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

- [phase 7] One question can fill most of "Waits for you:" — report
  `~/.claude/auto-loop-reports/outer_audit_tool-20261222-1728.txt`. 10 of its 14 lines
  (sessions 20, 26, 28, 32, 39, 45, 47, 49, 53, 61) ask the same: allow web access, or
  OK the server script. 3 more (sessions 12, 13, 23) ask for web access alone. Each of
  the 10 came from a build that started after a closed item or a decided design, found
  every item waiting and stopped within about a minute (D141; D166: nothing changes
  there). D144, rule 2 of `docs/epics/waits-list.md`, lists every waiting build, also
  when questions overlap. Seen by the owner at the end of that run, 2026-12-22.
- [phase 7] The loop does not see an auto triage that decides a hand-over entry —
  `skills/brainstorming/auto_loop.py`, `settle`: only a design step that ends as
  `decided` empties the blocked set (D141), and only that takes a build off "Waits for
  you:" (D178, D179). `skills/brainstorming/auto-triage.md`, steps 3–5: a `[design]`
  entry with a light decision can get a proposal, and a passed proposal is persisted
  and its entry deleted. So after such a triage the build's item stays blocked for the
  run, and the build stays on the list with a question that the run answered. Read from
  the code and the skill text in the review of D178, 2026-12-22; not seen in a run.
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
