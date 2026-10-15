# TODO

## Now

- [ ] [phase 2] A hand-over reply ends with the request for a new session, not with the
  design question (D105, builds on D103).
  1. `skills/autonomous-development/SKILL.md`, Decisions, the hand-over paragraph: the
     reply names the blocking question in one line, with no options and no pick; the
     last line above `AWAITING USER DECISION` asks the owner to type `/clear`, then
     `/brainstorming` on that entry.
  2. Same file, Stop: "Put the question or the choice last, directly above that line"
     gains an exception for a hand-over, pointing to the Decisions rule.
  3. Nothing else changes. The skill text grows by at most about 40 words.
  4. One headless test run, an estimated 60,000–150,000 tokens, from PowerShell, set up
     like the D103 test (TODO_DONE.md, item "(D103, D104)", step 5). It passes when the
     reply holds no options and no pick for the design question, its last line above
     `AWAITING USER DECISION` asks for `/clear`, then `/brainstorming`, and the D103
     checks still pass. A run that hits the session limit counts as failed. Record its
     tokens in `CHANGELOG.md`.

## Discovered

- [phase 2] [owner] A long `/goal` session that waits more than an hour for the owner writes its
  whole context to the cache again on the next turn. MeshBowl session 16da9ecb,
  2026-10-14: about 390,000 tokens at 16:55 and 409,000 at 21:29, after gaps of 2 and
  4.5 hours, with a context of about 408,000. Measured from the session log.
- [phase 1] [owner] `skill_index.py` lists only folders that hold a `SKILL.md` directly, so a
  skill one level deeper is never found by a search — skill_index.py:67. In the
  library 20 `SKILL.md` files sit deeper: 10 in `game-development/`, 5 in
  `libreoffice/`, 4 in `security/`, 1 in `app-builder/`. The collection's release
  v19.1.0 holds 105 such files. Measured 2026-10-08.
- [phase 5] [owner] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 6] [owner] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
