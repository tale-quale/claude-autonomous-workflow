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
  before `## Discovered` with it: the heading then followed the text of the item above directly.
  Seen in this repo on 2026-10-09, in the run that moved the D82 item (commit
  33d21b1). The next run moved the last open item, and the blank line was there again.
- [phase 6] Git Bash turns the argument `/genre-research` of `claude -p` into the file
  path `C:/Program Files/Git/genre-research`, so the session gets no slash command. One
  headless check was lost to it on 2026-10-11; the same command passed from PowerShell.
- [phase 6] A picture costs Claude about twice what the `digest:` line says —
  genre_research.py, `PIXELS_PER_TOKEN`. The line gave about 27,739 tokens for 140
  pictures; the reading session grew by 65,156 tokens for them and a digest of about
  10,000. Measured 2026-10-11.
- [phase 6] `run` took 14 minutes 20 seconds for 3,312 reviews with reasoning on; the
  skill gives it a time limit of 10 minutes and then starts it again — SKILL.md,
  step 3; genre_research.py, `MODEL_CALLS = 4`. A run that the limit ends loses the
  batches that are on their way. Measured 2026-10-11.
- [phase 6] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
