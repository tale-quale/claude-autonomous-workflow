# TODO

## Now

- [ ] [phase 1] The skill finder reads skills one folder deeper — D106–D110 in
  `docs/epics/decision-log.md`. Design: `docs/epics/skill-finder-nested.md`; D110 in
  `docs/epics/skill-finder.md`, "The list file". Build exactly what they say; every
  choice is made there.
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
  5. D110: in `description()` of `skill_index.py`, remove the quotes first, then join
     the words with single spaces. In `test_skill_index.py`, a test: a skill whose
     single-quoted description ends with a blank line before the closing quote, as in
     `bash-pro`, keeps its keywords after a rebuild; its description has no space at
     either end.
  6. Copy `~/.claude/skills-archive/INDEX.before-nested.txt` over
     `~/.claude/skills-archive/INDEX.txt`. Keep the saved copy. The baseline of step 1
     stays 0.
  7. Run the real-library checks of "Testing". Never start the keyword run: it is the
     owner's.
  8. Write the `CHANGELOG.md` entry. It names the D110 fix too: the 11 skills, e.g.
     `bash-pro`, no longer lose their keywords on a rebuild.
  **Done when:** `python skills/find-skill/test_skill_index.py`,
  `python skills/find-skill/test_skill_update.py` and `python test_link.py` pass; the
  real-library checks pass; `skill_update.py` is unchanged. A failed real-library
  check stops the item with the search output.
  Steps 1–4 are built and not committed.

## Discovered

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
