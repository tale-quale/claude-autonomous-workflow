# TODO

## Now

## Discovered

- [phase 1] `skills/autonomous-development/SKILL.md:29` tells agents to read the project
  `CLAUDE.md`, which Claude Code already loads at session start. Transcripts show 22
  such reads in MeshBowl and 28 in craftland.
- [phase 1] `skills/brainstorming/SKILL.md` is 9.4 KB and loads whole on every
  `/brainstorming`. Its "Project Integration" section (line 235 on) overrides parts of
  the generic text above it: the non-functional questions of step 3, the incremental
  presentation of step 6, the implementation handoff, the multi-agent handoff.
- [phase 1] `docs/epics/decision-log.md` only grows, by rule
  (`skills/brainstorming/SKILL.md:277` never deletes a superseded decision): 80 KB in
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
- [phase 1] `skills/brainstorming/SKILL.md:291` says `multi-agent-brainstorming` is not
  installed and turns the handoff at line 228 into a no-op. The skill is installed:
  `~/.claude/skills/multi-agent-brainstorming/SKILL.md` (2026-02-25), and it appears in
  every session's skill list. Seen during the 2026-10-01 workflow-repo setup.
- [phase 1] The library skill `imagen` has an empty `description:` (`~/.claude/skills-archive/imagen/SKILL.md:3`,
  a `|` with no text under it). Its `INDEX.txt` line is `imagen: `, so no search can match it.
  Seen in the first `skill_index.py` run, 2026-10-02.
