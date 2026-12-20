# TODO

## Now

- [ ] [phase 11] The live check of the cache — D162, D163. Design:
  `docs/epics/workflow-audit.md`, Part 3, "The check". Run it exactly as written there:
  five Opus runs and six Haiku probes, in the fixed order, with a throwaway script in a
  temporary folder, from PowerShell. The owner agreed to these runs and to about 25–35%
  of one 5-hour window. Start only when nothing else uses the plan. Stop at the first run
  that reports the session limit; then the lines are `Writes: no` and `Reads: unclear`.
  Closed when: "The check's result" in the epic holds every number, the ratio, one
  `Writes:` line and one `Reads:` line; the `[phase 8]` entry in `## Discovered` holds
  the `Reads:` line; no script and no file of the check is left in the repo.
- [ ] [phase 11] The 5-minute cache in the loop — D163. Design:
  `docs/epics/workflow-audit.md`, Part 3, "The switch". After the item above. With
  `Writes: no` in the epic: change nothing, tick this item and add the note "not built:
  the rule of D163 did not hold". With `Writes: yes`: `auto_loop.py` sets
  `FORCE_PROMPT_CACHING_5M=1` in the environment of every session it starts and resumes,
  but not in a run with `--ask`; `docs/auto-loop-manual.md` gets one line. Closed when:
  unit tests show the variable without `--ask` and its absence with `--ask`; the full test
  suites pass; `CHANGELOG.md` has its line.
- [ ] [phase 11] Nine skills become slash-only — D164. Design:
  `docs/epics/workflow-audit.md`, Part 4. Run the first Haiku run; add the nine keys to
  `skillOverrides` in `~/.claude/settings.json`; run the second Haiku run; add the nine
  names to the list in `docs/epics/cheaper-sessions.md`, Part 1. `claude-approvals` gets
  no key. Closed when: the second run lists none of the nine, and a name it still lists
  stays and is named in the report, with no second try; "The skills' result" in the epic
  holds the start-up tokens of both runs; `CHANGELOG.md` has its line.
- [ ] [phase 11] The review reads its roles file — D165. Design:
  `docs/epics/workflow-audit.md`, Part 5. Write `skills/brainstorming/review-roles.md`
  and step 1 of "Design review" in `skills/brainstorming/SKILL.md` word for word from the
  epic; take `REVIEW_SKILL` and its `--add-dir` pair out of `auto_loop.py` and its test;
  add the one line to `docs/epics/design-review.md`. Do not touch `auto-design.md`.
  Closed when: no tracked file under `skills/` holds `multi-agent-brainstorming`;
  `review-roles.md` holds the four role names; the full test suites pass; `CHANGELOG.md`
  has its line. Text checks only, no headless run.
- [ ] [phase 999] The owner's check of Ctrl+X in a real console — D158, D160. Design:
  `docs/epics/soft-stop.md`, "The owner's check". It waits for the owner: only he can
  press a key in a real run. After the item above. Closed when he says that the three
  conditions held; a key line that does not come is a finding for `## Discovered`.

## Discovered

- [phase 7] `phase_number` in `auto_loop.py` reads `[phase 4b]` and `[phase 4c]` as 4, so
  the order in the file decides between them. nono-grid, run of 2026-10-26: the
  `[phase 4c]` design of session 19 ran before the `[phase 4b]` design of session 31.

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
- [phase 2] A pasted `/goal` line sets no goal: Claude Code sends the pasted block as a
  plain prompt, wrapped in `<pasted_content>`, and no goal evaluator runs in that
  session. Session logs on this machine, 2026-10-26: none of the 108 by-hand sessions
  with a pasted `/goal` line had a meta line "A session-scoped Stop hook is now active"
  before the first reply; all 10 sessions that ran `/goal` as a command had one.
- [phase 7] A headless build that met an unclear rule did not hand it over as D103
  says. It wrote its question into the `## Now` item, added no `[design]` entry and
  committed nothing: not `TODO.md`, and not the 2 modules it had finished with passing
  tests. Its reply ended with `AWAITING USER DECISION`. The loop then failed the
  session ("it left uncommitted changes in TODO.md"), and the next run would refuse to
  start on that tree. Toy of the phase 8 live check, session 3471cd12, 2026-10-26.
  The same session's three `Skill` calls for `autonomous-development` were rejected by
  the settings, so it ran without the skill (`one-item-sessions.md`, "The safety stop, removed", run 1).
- [phase 7] The run total of units in the report is too low. Report
  `nono-grid-20261026-2149.txt`: 13,042,237 units for 50 sessions. The 51 headless
  session logs of that run (2026-10-26 21:49 to 2026-10-27 12:06, PDT), summed by a
  script with the same weights: 16,922,954 units, so about 3.9 million (23%) are
  missing. The sessions that the 5-hour limit cut (2, 19, 34) and the one that Ctrl+C
  stopped (50) cost 2.2 million units in their logs; whether the count misses them is
  not checked.
- [phase 8] 4 of the 28 builds of that nono-grid run grew past the item size guide of
  about 100,000 tokens of context: 129,000, 147,000, 178,000 and 201,000. The largest,
  the Klein grid pilot (10 subjects with pictures, 112 calls), used 2.37 million units,
  39% of one 5-hour window, and left the item waiting for the owner's look at its
  sheet. Measured from the session logs, 2026-10-27. Audit of 2026-12-20, D167: 36 of
  146 builds grew past 100,000 and used 56% of all build units, 51% with cache reads
  counted at 0. Of 34 long builds, 23 closed an item (68%; normal builds 66%), 17 changed
  more than 4 code files, and 26 ran live tools 5 times or more. The split waits for the
  live check of D162, which adds here whether cache reads count toward the plan limit.
- [phase 7] The report's units leave out the calls of helpers. Live check of the review
  effort, 2026-10-27, session f02facd7: the report says 165,899 units, which is the probe
  (17,824) plus the session's two parts (82,485 and 65,591) from their logs. The
  Skeptic helper's own log, `subagents/agent-ac7d28e4608faa8c6.jsonl`, holds 39,639 more
  units, so the true total is about 205,500 (19% missing). `units()` reads only the
  `usage` of the `result` event. Whether this explains the nono-grid gap above is not
  checked.
- [phase 7] The loop counts a cache read at 0.1 (`WEIGHTS` in `auto_loop.py`), but the
  5-hour points of 210 loop sessions fit best with a read weight of 0, in three groups:
  Opus in November, Opus in December, Fable in December. Opus, December, 175 sessions:
  the error of the fit is 2.7 points at 0 and 3.5 at 0.1. The weight of a cache write
  cannot be told from the reports. `docs/epics/workflow-audit.md`, "What the plan limit
  counts"; the live check of D162 measures both. Audit of 2026-12-20.
- [phase 7] Two questions each ended two long builds of outer_audit_tool with no item
  closed: the test site that drops TLS handshakes (2026-12-17, 690,000 and 339,000
  units) and ZAP on names (2026-12-20, 1,412,000 and 2,070,000 units). Read from the
  `Asks:` lines of the session logs. Whether the second build could know of the first
  one's question is not checked. Audit of 2026-12-20, `docs/epics/workflow-audit.md`.
