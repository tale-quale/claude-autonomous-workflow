# TODO

## Now

- [ ] **[phase 1]** The workflow moves into its own private git repo, and `~/.claude`
  points at it (D5–D9). Design: `docs/epics/workflow-repo.md`. Build exactly what it
  says; every choice is already made there.
  - start from `~/.claude`, where this item lives. After setup step 1, edit only the
    repo copies of the planning files. From step 8 on, the repo folder
    `C:/Users/taleq/Develop/Claude-plugins/claude-autonomous-workflow` is the
    project root
  - first set `core.sshCommand` in the repo as the design's "Git" section says, then
    check its three preconditions: the repo folder holds only the owner's empty git
    repo, `git ls-remote origin` reaches the empty GitHub repo, and no other session
    works in `~/.claude`. If one fails, stop and ask before changing anything else
  - new `link.ps1` as the design's "`link.ps1`" section defines it; new
    `test_link.py` with the six cases of its "Testing" section, on scratch folders
    only, never the real `~/.claude`
  - `README.md`, `.gitattributes` and `.gitignore` as the "Layout" and "Git"
    sections say
  - the three history commits exactly as the "History" table gives them: content,
    author and committer dates, subjects
  - setup steps 4–7 in order: switch, setup check (on failure roll back and stop),
    push, clean up `~/.claude`
  - last: the `CHANGELOG.md` entry and the `PLAN.md` status in the repo, then tick
    this item and run `move_done.py` from the repo root. Leave these changes
    uncommitted for the owner
  **Done when:** `python test_link.py` passes all six cases; the setup check of step
  5 passes; `git log` shows the three commits on their dates, and `git ls-remote
  origin` shows `main` at the local `HEAD`; every file of commit 3 that came from
  `~/.claude` matched its original byte for byte; `~/.claude` holds the import line
  and the two junctions, and none of the moved planning files or backups; a second
  `link.ps1` run prints `unchanged` three times.

## Discovered

- [phase 1] `~/.claude/skills/` holds 932 skills, and Claude Code lists every skill name
  in each session's context. The listing is ~30 KB (~7,500 tokens) per session, in every
  project; only ~20 entries carry a description. Seen in the MeshBowl, craftland and
  `~/.claude` transcripts of 2026-09-29.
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
