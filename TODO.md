# TODO

## Now

- [ ] [phase 1] The keyword run keeps stopped answers and retries once — D79–D81 in
  `docs/epics/decision-log.md`. Design: `docs/epics/skill-finder.md`, "A stopped
  answer (D79–D81)". Build exactly what it says; every choice is made there.
  1. In `skills/find-skill/skill_index.py`: `ask_model` reads the streamed output
     through its own function and returns `(answer, tokens, cost, stops)`;
     `fill_keywords` adds the retry round with `RETRY_BATCH_SIZE = 25` and prints the
     stop line and the `retry` lines. Update the docstring at the top of the file.
     Change nothing in the prompt, in `parse_answer` or in the search.
  2. In `skills/find-skill/test_skill_index.py`: add the tests of "Testing", "A
     stopped answer (D79–D80)", and fit the old tests to the four returned values.
     No test calls a model.
  3. Run the one real call of "Testing" on a temporary library of 2 skills. Never
     start the keyword run on the real library: that run is the owner's.
  4. Write the `CHANGELOG.md` entry.
  5. Waits for the owner: he runs `/find-skill --keywords` on the real library, 391
     empty skills, 4 calls and up to 16 small ones, about $1–2 (an estimate). Then
     record under a new "Measured" heading of the design: the calls, tokens and
     cost, the stops, and the skills still empty.
  **Done when:** all unit tests pass; the one real call fills both skills; the
  owner's run is recorded. Steps 1–4 done and step 5 open: the item stays unticked
  and says that it waits for the owner's run.
  **Status 2026-10-09:** steps 1–4 are done: 50 unit tests pass, and the one real
  call filled both skills (3,339 tokens, $0.02). The item waits for the owner's run,
  step 5.
- [ ] [phase 5] The update report names every library folder the collection lacks —
  D82 in `docs/epics/decision-log.md`; it builds on D75.
  1. In `skills/find-skill/skill_update.py`, `update()`: `removed` holds every
     top-level folder of the library that the plan does not hold, sorted, with or
     without its own `SKILL.md`. The fewer-than-half check keeps `skill_folders()`.
     Change nothing else.
  2. In `skills/find-skill/test_skill_update.py`: a library folder without its own
     `SKILL.md`, with one `SKILL.md` one level deeper, that the download does not
     have is kept and named under `not in the collection`; the same folder is not
     named when the download has it. No test downloads anything.
  3. In `docs/epics/skill-library-update.md`, under "The unit is a top-level folder":
     one sentence that the line `not in the collection` names such a folder too.
  4. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py` passes with the new
  tests. No run on the real library.

## Discovered

- [phase 1] [owner] `skill_index.py` lists only folders that hold a `SKILL.md` directly, so a
  skill one level deeper is never found by a search — skill_index.py:67. In the
  library 20 `SKILL.md` files sit deeper: 10 in `game-development/`, 5 in
  `libreoffice/`, 4 in `security/`, 1 in `app-builder/`. The collection's release
  v19.1.0 holds 105 such files. Measured 2026-10-08.
- [phase 5] [owner] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 1] [owner] `move_done.py` printed `decision log: cut 0`, and the same run removed 26
  lines from `docs/epics/decision-log.md`: the "Understanding" and "Assumptions"
  blocks of the 2026-10-08 session (D74–D77). One `## Now` item that names D74–D77
  was still open. Seen in commit 994cd66, 2026-10-08.
