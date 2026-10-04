# TODO

## Now

## Discovered

- [phase 1] `docs/epics/decision-log.md` only grows, by rule
  (`skills/brainstorming/SKILL.md:70` never deletes a superseded decision): 80 KB in
  MeshBowl, 116 KB in craftland. In MeshBowl sessions it took ~28% of the tokens agents
  pulled from workflow files (~44K of ~160K).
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
