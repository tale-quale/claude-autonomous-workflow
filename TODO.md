# TODO

## Now

- [ ] [phase 7] The run's units count helpers and every `result` event — D176.
  In `skills/brainstorming/auto_loop.py`:
  1. `units()` reads `modelUsage` of a `result` event when it holds at least one model:
     the sum over all models of `inputTokens` x 1, `cacheReadInputTokens` x 0.1,
     `cacheCreationInputTokens` x 2, `outputTokens` x 5 (the weights of `WEIGHTS`). A
     missing number counts as 0.
  2. The run keeps the last such total per session id (`session_id` of the event, else
     the started id). Each `result` event adds the new total minus the kept one; a new
     total lower than the kept one adds in full. Then the new total is kept.
  3. A `result` event with no `modelUsage` adds its `usage` units, as today, once per
     event.
  4. The count happens where the events are read, for every `result` event, also in
     the probe. The three later adds go: at a session's end, at the pause before a
     review, at a cut by the 5-hour limit. Nothing counts twice.
  5. `docs/epics/auto-loop.md`: the line "The units come from…" says the new rule.
     `docs/auto-loop-manual.md`, "Units": one sentence, that helpers count, and that
     totals before this change are about 7% lower. `CHANGELOG.md` gets its line.
  6. Delete the `## Discovered` entry "The report's units leave out the calls of
     helpers"; this item builds its fix.
  No live run. Closed when: unit tests show (a) a result with `modelUsage` counts main
  and helper numbers of two models; (b) two `result` events of one session with totals
  56,998 and 56,998 add 56,998; (c) a resumed part with total 59,820 after 56,998 adds
  2,822 more; (d) a lower
  total after a higher one adds in full; (e) a result without `modelUsage` counts as
  before, and the old tests pass unchanged; the full test suite passes.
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

- [phase 8] [owner] 4 of the 28 builds of that nono-grid run grew past the item size guide of
  about 100,000 tokens of context: 129,000, 147,000, 178,000 and 201,000. The largest,
  the Klein grid pilot (10 subjects with pictures, 112 calls), used 2.37 million units,
  39% of one 5-hour window, and left the item waiting for the owner's look at its
  sheet. Measured from the session logs, 2026-10-27. Audit of 2026-12-20, D167: 36 of
  146 builds grew past 100,000 and used 56% of all build units, 51% with cache reads
  counted at 0. Of 34 long builds, 23 closed an item (68%; normal builds 66%), 17 changed
  more than 4 code files, and 26 ran live tools 5 times or more. The split waits for the
  live check of D162, which adds here whether cache reads count toward the plan limit.
- [phase 7] [owner] The report's units leave out the calls of helpers. Live check of the review
  effort, 2026-10-27, session f02facd7: the report says 165,899 units, which is the probe
  (17,824) plus the session's two parts (82,485 and 65,591) from their logs. The
  Skeptic helper's own log, `subagents/agent-ac7d28e4608faa8c6.jsonl`, holds 39,639 more
  units, so the true total is about 205,500 (19% missing). `units()` reads only the
  `usage` of the `result` event. D176 (2026-12-20) counts helpers; its `## Now` item
  deletes this entry.
- [phase 7] [owner] The loop counts a cache read at 0.1 (`WEIGHTS` in `auto_loop.py`), but the
  5-hour points of 210 loop sessions fit best with a read weight of 0, in three groups:
  Opus in November, Opus in December, Fable in December. Opus, December, 175 sessions:
  the error of the fit is 2.7 points at 0 and 3.5 at 0.1. The weight of a cache write
  cannot be told from the reports. `docs/epics/workflow-audit.md`, "What the plan limit
  counts"; the live check of D162 measures both. Audit of 2026-12-20.
