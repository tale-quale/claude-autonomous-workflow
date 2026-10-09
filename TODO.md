# TODO

## Now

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
- [phase 1] `move_done.py` moved the last item of `## Now` and took the blank line
  before `## Discovered` with it: the heading now follows the item text directly —
  TODO.md:28–29. Seen in this repo on 2026-10-09, in the run that moved the D82 item.
