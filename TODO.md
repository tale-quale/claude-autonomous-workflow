# TODO

## Now

- [ ] [phase 1] Reshape craftland's `TODO.md` to the two standard sections — D33,
  D34 in `docs/epics/decision-log.md`. Design: `docs/epics/craftland-todo-sections.md`.
  1. Read `C:/Users/taleq/Documents/craftland/TODO.md` once.
  2. Make the file match "Result" in the design, by targeted `Edit` calls sent in
     one turn. Never one `Write` of the whole file. The intro of `## Now` and the
     six new `- [ ] [phase 1] The brainstorming skill stops the owner once — D36 in
  `docs/epics/decision-log.md`. Design: `docs/epics/brainstorming-one-gate.md`.
  1. Change `skills/brainstorming/SKILL.md` as "The text" in the design says. Copy
     the blocks word for word; touch nothing else in the file.
  2. Add the one line under the title of `docs/epics/brainstorming-skill-merge.md`,
     as "The older epic" in the design says.
  3. Run checks 1–3 of the design.
  4. Run check 4, the headless test session: at most 4 calls. Stop it at once if a
     call reports the session limit, and count it as failed.
  5. Write the `CHANGELOG.md` entry.
  **Done when:** checks 1–4 of the design pass.

## Discovered` entries are copied word for word from the design; the
     eight items are not touched.
  3. Run the five checks under "Checks" in the design.
  4. Commit in craftland: `TODO.md` only. No push.
  **Done when:** all five checks pass and the commit exists in craftland.

## Discovered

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
