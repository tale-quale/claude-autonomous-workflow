# TODO

## Now

- [ ] [phase 2] `/goal` hands a blocking design decision over through the queue, not by
  starting brainstorming in its own session (D103, D104).
  1. `skills/autonomous-development/SKILL.md`, Decisions: replace the sentence "To hand
     it over, invoke `brainstorming` … since the goal clears when you stop." with the
     rule of D103: don't invoke `brainstorming`; append a `[phase N] [design]` entry to
     `## Discovered` with the blocking question, what the owner already chose, the
     numbers no file holds, and the files that hold the rest; say in the blocked
     `## Now` item that it waits for that entry; commit `TODO.md`; stop, and ask the
     owner to type `/clear`, then `/brainstorming` on that entry. A new `/goal` resumes
     the work once the decision is persisted. In Start, "hand it to `brainstorming`"
     points to this hand-over.
  2. `skills/brainstorming/SKILL.md`, Entry points: drop "when `autonomous-development`
     hands over a decision that blocked implementation"; a hand-over is now a
     `## Discovered` entry. On a hand-over entry, start from its question and read only
     the files it names; don't re-derive the evidence.
  3. Nothing else changes: not the global `CLAUDE.md`, not the brainstorming
     frontmatter (D104), not older epics. Both skill texts together grow by at most
     about 50 words.
  4. Text checks: `grep -c "ask its first question" skills/autonomous-development/SKILL.md`
     — 0; `grep -c "hands over a decision" skills/brainstorming/SKILL.md` — 0;
     `grep -c "\[design\]" skills/autonomous-development/SKILL.md` — at least 1.
  5. One headless test run, an estimated 60,000–150,000 tokens, from PowerShell: a new
     scratch git folder outside this repo, with a `PLAN.md` outcome and a `## Now` item
     that needs a design choice no file settles. The prompt is the goal condition text
     of `autonomous-development`, as `auto_loop.py` uses it for a build. It passes when
     the session log holds no `Skill` call for `brainstorming`; `TODO.md` gains one
     `[design]` entry with the question and its files; the blocked item names that
     entry; and the reply ends with `AWAITING USER DECISION` and asks for `/clear`, then
     `/brainstorming`. A run that hits the session limit counts as failed. Record its
     tokens in `CHANGELOG.md`.

## Discovered

- [phase 2] A long `/goal` session that waits more than an hour for the owner writes its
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
- [phase 6] [design] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
