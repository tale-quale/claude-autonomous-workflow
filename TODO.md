# TODO

## Now

- [ ] [phase 1] The decision log shrinks by script; agents commit — D28–D30 in
  `docs/epics/decision-log.md`. Design: `docs/epics/decision-log-cut.md`. Build
  exactly what it says; every choice is made there.
  1. `skills/autonomous-development/cut_log.py` and `test_cut_log.py`, as "The log
     format", "The script" and "Testing" define them. Tests in temp git repos only,
     never a real project.
  2. `move_done.py` calls the cut after the move and prints its line. Add the test
     for it. The existing `test_move_done.py` stays green.
  3. `skills/brainstorming/SKILL.md` step 6 and `skills/autonomous-development/SKILL.md`
     step 8: the texts of "The skill texts", word for word. Keep the CRLF line
     endings. Nothing else in the two files changes.
  4. A `CHANGELOG.md` entry. `PLAN.md`: status only.
  5. Close the item and commit as the new step 8 says. This is the first real run of
     the cut and of the commit.
  **Done when:** `python skills/autonomous-development/test_cut_log.py` and
  `test_move_done.py` pass; the two skill texts match the design word for word; the
  closing run printed the decision-log line and made one commit that holds only this
  item's files.

- [ ] [phase 1] One-time shrink of the three decision logs — D31 in
  `docs/epics/decision-log.md`. Design: `docs/epics/decision-log-cut.md`, "The
  one-time shrink". Needs the item above closed.
  1. This repo: steps 1–2 of the design. The lines file goes to
     `docs/epics/decision-log-shorts.txt`. Then stop: this waits for the owner to
     read that file.
  2. This repo: steps 4–5. Delete the lines file. Measure the log: bytes, and tokens
     per decision. Write the numbers under "Measured" in the design. Then stop: this
     waits for the owner to see the numbers.
  3. MeshBowl (`C:/Users/taleq/Develop/Python/MeshBowl`): steps 1–2, stop for the
     owner, then steps 4–5 and delete the lines file.
  4. craftland (`C:/Users/taleq/Documents/craftland`): the same as MeshBowl.
  In each project, read the log whole once and write all lines in one `Write` call.
  Never edit a log decision by decision.
  **Done when:** in all three projects every decision has a `**Short:**` paragraph, a
  second `cut_log.py` run cuts nothing, the two commits per project exist, and the
  design holds the measured numbers for all three logs.

## Discovered

- [phase 1] Closed items often carry a long result report that repeats their
  `CHANGELOG.md` entry, e.g. craftland's move-speed cap item and its `CHANGELOG.md:954`
  entry. Agents write that evidence twice, in output tokens.
- [phase 1] craftland's `TODO.md` has 9 `##` sections where the global `CLAUDE.md`
  defines 2. All its open work sits outside `## Now` (Gear Store build order, Decisions
  needed, Small unblocked, Networking, Tests to keep green); after the split its
  `## Now` will be empty.
- [phase 1] When the last item of a section moves and the item above it has no blank
  line of its own, the blank line before the next heading moves with it:
  `docs/epics/todo-done-split.md:77` gives blank lines after an item to that item. In
  the 2026-09-29 rollout, craftland's open "Amplifier pickup shape" item now runs
  straight into `## Small, unblocked` (`TODO.md:131-132`). Markdown still renders the
  heading.
- [phase 1] The library skill `imagen` has an empty `description:` (`~/.claude/skills-archive/imagen/SKILL.md:3`,
  a `|` with no text under it). Its `INDEX.txt` line is `imagen: `, so no search can match it.
  Seen in the first `skill_index.py` run, 2026-10-02.
- [phase 1] `skills/brainstorming/SKILL.md` tells the agent two things about measured
  choices. "What to ask, and what to assume": decide yourself anything "a measurement
  already settle[s]". "Measurement is not implementation": "Never select an option
  yourself, however strong the evidence." Raised by the Skeptic in the 2026-10-03
  review (`docs/epics/decision-log.md`, D27, objection 7).
