# TODO

## Now

- [ ] [phase 3] Switch Jev to 1.14 (D117). Design: `docs/epics/auto-triage.md`, "The switch to Jev 1.14".
  1. `skills/brainstorming/judge.py`: `MODEL = "typesafe/jev-1.14"`. Nothing else in the script changes.
  2. `skills/brainstorming/test_judge.py`: the model name in requests and answers becomes 1.14 (`typesafe/jev-1.14`, and the dated answer form `typesafe/jev-1.14-<date>`).
  3. Docs that name the current model: `docs/epics/auto-triage.md` (the line "Jev is TypeSafe's decision model" and the request body under "The request to Jev"), and the `judge.py` line in `docs/epics/genre-research.md`. Old records keep 1.13: `CHANGELOG.md`, the decision log, the measured parts.
  4. Done when: `python skills/brainstorming/test_judge.py` passes; `judge.py --cases skills/brainstorming/judge_cases.json` and `judge.py --design --cases skills/brainstorming/design_cases.json` both exit 0 (about 53 Jev calls, under one cent); `grep -rn "jev-1.13" skills/` finds nothing; a `CHANGELOG.md` line. If a live check fails, stop and report its lines; do not change cases, lines, questions or the policy.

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
