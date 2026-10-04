# TODO

## Now

- [ ] [phase 1] Reshape craftland's `TODO.md` to the two standard sections — D33,
  D34 in `docs/epics/decision-log.md`. Design: `docs/epics/craftland-todo-sections.md`.
  1. Read `C:/Users/taleq/Documents/craftland/TODO.md` once.
  2. Make the file match "Result" in the design, by targeted `Edit` calls sent in
     one turn. Never one `Write` of the whole file. The intro of `## Now` and the
     six new `## Discovered` entries are copied word for word from the design; the
     eight items are not touched.
  3. Run the five checks under "Checks" in the design.
  4. Commit in craftland: `TODO.md` only. No push.
  **Done when:** all five checks pass and the commit exists in craftland.

## Discovered

- [phase 1] In the 2026-10-03 brainstorming session on craftland's `TODO.md` sections,
  after the owner confirmed the Understanding Lock, the model offered three ways "how to
  carry it out": do the edit in the brainstorming session itself, a `## Now` item for
  `/goal`, the owner by hand. It came from step 4 of `skills/brainstorming/SKILL.md`,
  "Propose 2–3 viable approaches". The owner then had to confirm a second time, at step 5.
  Owner, 2026-10-03: "It shouldn't be like that. After a first design confirmation it
  should be written to the design files and commit (unless I wanna review it)."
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
- [phase 1] Four older sessions in this repo's decision log named their design file
  with a `Design: [...]` line, not `Epic:`. `cut_log.py` keeps only `Epic:` lines, so
  the 2026-10-03 shrink removed those four links (todo-done-split, workflow-repo,
  skill-archive, skill-finder). The files are still linked from `PLAN.md`.
- [phase 1] craftland's log has a heading `## D24b — Separation: grid, bounded contacts…`.
  `cut_log.py` reads an ID as `D<number>` with no letter after it, so D24b is not a
  decision for it: it is never cut, `--add-shorts` refuses a `D24b` line, and it ends
  the block of D24.
