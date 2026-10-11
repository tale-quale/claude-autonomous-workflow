# TODO

## Now

- [ ] **[phase 6]** One real run, measured. Design: `docs/epics/genre-research.md`,
  "Testing"; D85 in `docs/epics/decision-log.md`. After the three items above. It
  needs the user variable `OPENROUTER_API_KEY`: without the key, do not tick this
  item, report that it waits for the key. Expected cost: about $0.16 on OpenRouter and
  about 53,000–65,000 tokens of new reading (D95).
  1. In a new scratch folder with `git init`, follow the skill for
     `https://apps.apple.com/us/app/royal-match/id1482155847` with the phrases
     "match 3", "match 3 puzzle" and "match 3 story". Take the proposed set of 20 as
     it is; this is a test.
  2. Hand check: read 50 tagged reviews of the run, 5 from each of 10 apps, with
     their tags. Count the reviews with a wrong tag.
  3. Write into the design, under a new "Measured" heading: the cost, the time of
     `run`, the `digest:` line, the failed sources, the untagged reviews and the
     result of the hand check.
  4. The two measurements of D96. In the research epic, mark each finding of "What
     attracts" and "Visuals" as `pictures only` or `also in the text`. Under
     "Measured" write: the table "Losers against winners' low-star reviews" with the
     number of reviews on each side and whether it is `weak`; the picture tokens of
     the `digest:` line; the number of findings of each kind. The final report shows
     both results to the owner in a few lines. His decision on them is not part of
     this item.
  5. `CHANGELOG.md` entry; `PLAN.md` status of phase 6.
  **Done when:** the run wrote a research epic with all 15 sections in the scratch
  folder and showed a `CLAUDE.md` block of at most 12 lines; the `digest:` line gives
  fewer than 100,000 tokens in all; both measurements of D96 are written down; at least 45 of the 50 reviews have no wrong tag.
  If a number fails, do not tick this item: report the numbers and wait for the
  owner.
  **Status 2026-10-11: not ticked, it waits for the owner.** The script part ran:
  3,312 reviews of 20 apps, $0.12, `digest:` about 37,700 tokens. The hand check did
  not pass: 23 of 50 reviews have no wrong tag by a strict count, 29 by a lenient
  one; 45 are needed. The reading step is not measured: its headless session ended
  at the account's session limit, so there is no epic, no `CLAUDE.md` block and no
  second measurement of D96. Steps 3 and the first half of 4 are written; step 5 is
  open. Facts: `docs/epics/genre-research.md`, "Measured 2026-10-11 — the first real
  run: not passed".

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
- [phase 6] The line before the model calls expected $0.08 where the first real run
  cost $0.12 — genre_research.py, `TOKENS_OUT_PER_REVIEW`. It counts 30 tokens out per
  review; the model wrote 43, the empty fields too. Measured 2026-10-11.
- [phase 6] Git Bash turns the argument `/genre-research` of `claude -p` into the file
  path `C:/Program Files/Git/genre-research`, so the session gets no slash command. One
  headless check was lost to it on 2026-10-11; the same command passed from PowerShell.
- [phase 6] One request with 140 pictures: not known whether the model accepts it. The
  headless session of the first real run sent 141 reads in one message and got 140
  pictures back; the session limit ended it before the model answered. 2026-10-11.
