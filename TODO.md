# TODO

## Now

- [ ] [phase 7] Effort options, live progress and the new console of `auto_loop.py` —
  D111, D112, D113, D116 in `docs/epics/decision-log.md`. Design:
  `docs/epics/auto-loop-unattended.md`, "The command" (effort options only), "A
  session", "Jev's cost", "The console and the report".
  1. Read one real answer of Jev: a scratch script outside the repo sends one design
     state through `judge.call_jev` and prints the answer's top-level fields and any
     `usage` part, not the scores. Record the fields in the design, "Jev's cost". Cost:
     one Jev call.
  2. `skills/brainstorming/auto_loop.py`: `--b-effort` and `--g-effort`; `--effort`,
     stream mode and the progress rule (word for word from the design) in each
     session's command; the stream reader with its time limit and Ctrl+C; `PROGRESS`
     lines live; the reply's end read without `PROGRESS` lines; the console and report
     format; the Jev log and its line.
  3. `skills/brainstorming/judge.py`: the cost line when `AUTO_LOOP_JEV_LOG` is set.
  4. The tests of the design's "Testing" for these parts, in `test_auto_loop.py` and
     `test_judge.py`; change the old tests that the new format breaks.
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` and
  `python skills/brainstorming/test_judge.py` pass.

- [ ] [phase 7] The step order, blocked items and plan limits of `auto_loop.py` —
  D114, D115, D116 in `docs/epics/decision-log.md`. Design:
  `docs/epics/auto-loop-unattended.md`, "The command", "The step choice", "The stop
  rules", "Plan limits". After the item above.
  1. The step choice in its new order, with line 5 and the blocked set.
  2. `sessions` as an optional cap; `--until` and `--week-line`; the start probe; no
     plan numbers without a cap exits 2; the headroom per kind of step; every window
     and `rejected`; the wait in steps of one minute; the plan use lines.
  3. Windows stays awake during the run, and is released at its end.
  4. The tests of the design's "Testing" for these parts; change the old tests that the
     new rules break (a waiting build, the default of 4 sessions).
  Run no headless test: the tests use a stand-in for `claude`.
  **Done when:** `python skills/brainstorming/test_auto_loop.py` passes.

- [ ] [phase 7] The check run of the unattended loop, and the manual — D111–D116 in
  `docs/epics/decision-log.md`. Design: `docs/epics/auto-loop-unattended.md`,
  "Testing". After both items above. It needs the user variable `OPENROUTER_API_KEY`.
  Expected cost: the probe and 2 headless sessions, 250,000–450,000 units; one run.
  1. Build the toy project of `docs/epics/auto-loop.md`, "Checks", part 5, in the
     scratch directory.
  2. From its root, run this repo's `skills/brainstorming/auto_loop.py` with
     `2 --review 0.01 --b-effort medium --g-effort low`. Check the report file with
     `grep`; never read a session's output whole. Stop at once if a session reports the
     account's limit, and count it as failed.
  3. It passes when the probe line shows the plan use, each session prints at least one
     `PROGRESS` line before its end line, each end line shows the plan use, Jev's line
     shows, and every line of the report starts with a time or with `      |  `. Write
     the result under "Testing" in the design.
  4. `docs/auto-loop-manual.md`: remove the "(new)" marks and the note at its top; bring
     it in line with what was built. `--help` names the same arguments and defaults.
  5. In `PLAN.md` mark the phase 7 line done when every condition held.
  If no `PROGRESS` line appears, change no rules text: stop and report.
  **Done when:** every condition of step 3 holds and the manual matches `--help`.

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
