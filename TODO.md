# TODO

## Now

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
- [phase 1] `docs/epics/decision-log-cut.md`, "The skill texts", says both skill files
  have CRLF line endings. `skills/brainstorming/SKILL.md` has LF (`git ls-files --eol`,
  2026-10-03); only `skills/autonomous-development/SKILL.md` has CRLF.
- [phase 1] craftland's decision log has a line `<a id="d1"></a>` above each `## D…`
  heading, and links like `[D50](#d50)` point at them. Each such line stands at the end
  of the block before it, so `cut_log.py` removes it when it cuts that block. Seen
  2026-10-03 at the top of `C:/Users/taleq/Documents/craftland/docs/epics/decision-log.md`.
  Counted 2026-10-03: 68 anchor lines; 351 links in craftland's `.md` files point at
  `decision-log.md#d…`, and 85 links inside the log use `#d…`.
- [phase 1] Four older sessions in this repo's decision log named their design file
  with a `Design: [...]` line, not `Epic:`. `cut_log.py` keeps only `Epic:` lines, so
  the 2026-10-03 shrink removed those four links (todo-done-split, workflow-repo,
  skill-archive, skill-finder). The files are still linked from `PLAN.md`.
- [phase 1] craftland's log has a heading `## D24b — Separation: grid, bounded contacts…`.
  `cut_log.py` reads an ID as `D<number>` with no letter after it, so D24b is not a
  decision for it: it is never cut, `--add-shorts` refuses a `D24b` line, and it ends
  the block of D24.
