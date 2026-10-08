# TODO

## Now

## Discovered

- [phase 1] `skill_index.py` lists only folders that hold a `SKILL.md` directly, so a
  skill one level deeper is never found by a search — skill_index.py:67. In the
  library 20 `SKILL.md` files sit deeper: 10 in `game-development/`, 5 in
  `libreoffice/`, 4 in `security/`, 1 in `app-builder/`. The collection's release
  v19.1.0 holds 105 such files. Measured 2026-10-08.
- [phase 5] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 5] A group folder without its own `SKILL.md` (e.g. `security/`) that the
  collection removes is kept but not named in the report: `not in the collection`
  lists only folders with a `SKILL.md` — skill_update.py, `skill_folders()`. Read
  from the code 2026-10-08.
- [phase 1] `move_done.py` printed `decision log: cut 0`, and the same run removed 26
  lines from `docs/epics/decision-log.md`: the "Understanding" and "Assumptions"
  blocks of the 2026-10-08 session (D74–D77). One `## Now` item that names D74–D77
  was still open. Seen in commit 994cd66, 2026-10-08.
- [phase 1] A search with two topics can leave out one topic's skill: the list
  holds 8 skills for all words together — skill_index.py, `search()`. After the
  update to v19.1.0, `search telegram postgres` lists 7 `postgres` skills and
  `telegram-automation`, not `telegram-bot-builder`; 28 skills match `postgres` and
  10 match `telegram`. `search telegram` lists it. Measured 2026-10-08.
