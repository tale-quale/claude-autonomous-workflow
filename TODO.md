# TODO

## Now

- [ ] [phase 1] The brainstorming skill says one thing about measured choices — D37
  in `docs/epics/decision-log.md`. Design: `docs/epics/brainstorming-one-gate.md`,
  "What a measurement settles (D37)".
  1. In `skills/brainstorming/SKILL.md`, step 2, replace the "Decide the rest
     yourself" paragraph with the "New" block of the design. Copy it word for word;
     touch nothing else in the file.
  2. Run checks 1–4 of that section. No headless test run.
  3. Write the `CHANGELOG.md` entry.
  **Done when:** checks 1–4 of that section pass.

## Discovered

- [phase 1] The library skill `imagen` has an empty `description:` (`~/.claude/skills-archive/imagen/SKILL.md:3`,
  a `|` with no text under it). Its `INDEX.txt` line is `imagen: `, so no search can match it.
  Seen in the first `skill_index.py` run, 2026-10-02.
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
