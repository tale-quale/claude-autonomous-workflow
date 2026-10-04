# TODO

## Now

- [ ] [phase 2] A triage for the queue; both skills use fewer calls and stop with a
  clear question — D39–D42 in `docs/epics/decision-log.md`. Design:
  `docs/epics/cheaper-sessions.md`, Parts 2–5. Build exactly what it says; every
  choice is made there.
  1. Change `skills/brainstorming/SKILL.md` as Parts 2, 3, 4 and 5 say. Copy the
     blocks word for word; touch nothing else in the file. Keep the LF line endings.
  2. Change `skills/autonomous-development/SKILL.md` as Parts 3, 4 and 5 say, word
     for word. Keep the CRLF line endings. Remove `verification.md` and
     `recovery.md` in that folder with `git rm`.
  3. Run text checks 1–7 under "Checks" in the design.
  4. Run the triage test session under "Checks": at most 3 calls. Stop it at once if
     a call reports the session limit, and count it as failed. If the test fails,
     do not change the skill text: stop and report.
  5. Write the `CHANGELOG.md` entry.
  **Done when:** text checks 1–7 pass and the triage test passes.

- [ ] [phase 2] Five unused features leave the start-up text — D38 in
  `docs/epics/decision-log.md`. Design: `docs/epics/cheaper-sessions.md`, Part 1.
  Build exactly what it says; every choice is made there. It takes two runs:
  settings load only when a session starts.
  1. First run, as the last actions of the run, after every other item: add the
     three keys to `~/.claude/settings.json` as "The settings" says, and move the
     Godot server as "The Godot server" says, steps 1–3. Then stop as "The check"
     says. This waits for the owner to start a new session and run `/goal` again.
  2. Second run: run the check script of the design and apply the rule of its
     condition 4. Write the measured numbers under "The check" in the design. Add
     the one line to `README.md`. Write the `CHANGELOG.md` entry.
  **Done when:** conditions 1–4 of "The check" hold.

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
- [phase 1] `find-skill` did not start on its own in any of 26 real sessions on 3–4
  Oct UTC (12 `/goal` runs, 14 brainstorming sessions; MeshBowl and this repo).
  MeshBowl's work is Python, Postgres and LLM calls, which no listed skill covers.
  The description costs about 110 tokens in every session. Measured from the
  transcripts, 2026-10-03.
