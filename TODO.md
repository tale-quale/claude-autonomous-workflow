# TODO

## Now

- [ ] [phase 1] The skill finder reads skills one folder deeper — D106–D109 in
  `docs/epics/decision-log.md`. Design: `docs/epics/skill-finder-nested.md`. Build
  exactly what it says; every choice is made there.
  1. Before any change, run `python skills/find-skill/skill_index.py search libreoffice
     calc spreadsheet ods` and note the count of its last line; no last line counts as
     0.
  2. In `skills/find-skill/skill_index.py`: the list, the list file, the fingerprint,
     the search with the matched sub-skills, and `parse_answer`, as the design says.
     Update the docstring at the top of the file. Change nothing in the keyword prompt
     text or the batch sizes.
  3. In `skills/find-skill/test_skill_index.py`: the tests of "Testing". No test calls
     a model.
  4. In `skills/find-skill/SKILL.md`, "After a match": the copy sentence gets the clause
     for a name with a `/`, as the design says. Change nothing else in the skill.
  5. Run the real-library checks of "Testing". Never start the keyword run: it is the
     owner's.
  6. Write the `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_index.py`,
  `python skills/find-skill/test_skill_update.py` and `python test_link.py` pass; the
  real-library checks pass; `skill_update.py` is unchanged. A failed real-library
  check stops the item with the search output.
  Waits for the `[phase 1] [design]` entry in `## Discovered`: one real-library check
  failed. Steps 1–4 are built and not committed; steps 5–6 wait.

## Discovered

- [phase 1] [design] The real-library check "the count of the last line is 13 higher
  than before" fails: 0 before, 24 after, on 2026-10-19. The other 4 searches pass;
  the three test files pass (69, 29 and 6 tests). 13 of the 24 are the
  `<group>/<sub>` skills. The other 11 are top-level skills that lost their keywords
  in the rebuild: bash-pro, conductor-validator, debugger, php-pro, sales-automator,
  security-scanning-security-sast, seo-authority-builder, seo-content-planner and the
  three startup-business-analyst-* skills. Their quoted description ends with a space
  after `unquote`, e.g. bash-pro, whose closing quote follows a blank line.
  `parse_line` strips that space when the list is read back. So after the keyword run
  the stored description never equals the file's, and every rebuild drops their
  keywords — skill_index.py, `load()` and `parse_line()`. The code of HEAD drops the
  same 11 on the old list. Blocking question: how does the item go on? Already chosen:
  D106–D109 and `docs/epics/skill-finder-nested.md`; a failed check stops the item,
  and the checks do not change. The real `INDEX.txt` is already rebuilt. The list
  before the build, with the 11 skills' keywords:
  `~/.claude/skills-archive/INDEX.before-nested.txt`.

- [phase 2] [owner] A long `/goal` session that waits more than an hour for the owner writes its
  whole context to the cache again on the next turn. MeshBowl session 16da9ecb,
  2026-10-14: about 390,000 tokens at 16:55 and 409,000 at 21:29, after gaps of 2 and
  4.5 hours, with a context of about 408,000. Measured from the session log.
- [phase 5] [owner] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 6] [owner] 2 of the 6 search winners of the test set are tiny apps with a first
  search place: 27 and 824 ratings, 29 and 93 reviews. The winner group counts them
  like the chart apps. Seen in the second real run, 2026-10-11.
