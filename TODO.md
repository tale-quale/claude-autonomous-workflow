# TODO

## Now

- [ ] **[phase 6]** The `digest:` line counts a picture at width × height / 375 tokens.
  D101 in `docs/epics/decision-log.md`; it builds on D95 and D96.
  1. In `skills/genre-research/genre_research.py`: `PIXELS_PER_TOKEN = 375`. The
     number 750 in its comment and in the docstring of `picture_tokens` becomes 375.
     Change nothing else.
  2. In `skills/genre-research/test_genre_research.py`: the expected picture tokens
     of the `digest:` line use 375, not 750.
  3. In `docs/epics/genre-research.md`, the line "A picture costs about width ×
     height / 750 tokens": 375, a 392×696 screenshot about 728, a 480×360 frame about
     461, and the words "measured 2026-10-11". The two "Measured 2026-10-11" sections
     stay as they are.
  4. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/genre-research/test_genre_research.py` passes, and
  `genre_research.py` holds no `750`. No real run and no headless run.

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
- [phase 6] [design] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
