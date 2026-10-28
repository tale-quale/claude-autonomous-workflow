# The review runs at its own effort

Designed 2026-10-27, reviewed the same day (REVISE, D132). Decisions D131–D132 in
[decision-log.md](decision-log.md).

This file changes the review of a design session in [auto-loop](auto-loop.md), "The
review in a design session", and the effort options of
[auto-loop-unattended](auto-loop-unattended.md). Where they differ, this file wins.

## Why

- By hand, the owner raises the effort to `xhigh` before "review it". The review then
  runs at more effort than the design.
- In the loop, a design or phase session runs at `--b-effort` from start to end. Its
  review gets the same effort as its design.
- In the loop no owner reads the verdict: the session's verdict as Arbiter is final. So
  the review is where the effort matters most.
- A running `claude -p` session cannot change its own effort. The script sets the
  effort only when it starts a session or resumes one.

## What the owner chose

A design or phase session pauses before its review. The script resumes the same
conversation at the review effort, with the prompt `review it`, as the owner does by
hand. `review it` is the skill's own example of the owner's request for a review
("Design review"). Rejected: only the Skeptic helper at the review effort (the session's
own verdicts and changes stay at the lower effort, unlike the work by hand).

## The option

`--r-effort LEVEL`: the effort of the design review in design and phase sessions.
Default `xhigh`. The same values and checks as `--b-effort` and `--g-effort`: `low`,
`medium`, `high`, `xhigh`, `max`, in lower case. A bad value exits with code 2.

Help text: `the effort of the review in design and phase sessions: <levels> (default:
xhigh)`.

Builds keep `--g-effort`. Triage has no review and keeps `--b-effort`. Phase sessions
read the same rules file as design sessions (their prompt names `auto-design.md`), so
the pause reaches them too.

## The flow

1. The script starts a design or phase session at `--b-effort`, as today. When
   `--r-effort` differs from `--b-effort`, its prompt gains one sentence after the review
   line: `Review effort: xhigh.` (the value of `--r-effort`). When they are equal, the
   prompt stays as today, and the session reviews at once, with no pause.
2. The session works as today until `judge.py` answers `review`.
3. It writes the design to its epic file. It commits nothing yet, as today. It ends its
   turn with one line, and nothing after it: `AUTO DESIGN review <epic file>`.
4. The script reads the reply's end as it does today: the last line that starts with
   `AUTO DESIGN`. When its next word is `review`, that is the pause. The script checks
   for the pause before it reads the line as an outcome.
5. It prints `Session 2 starts its review at effort xhigh.`
6. It starts the next part at once: the same command, with `--effort <r-effort>`,
   `--resume <session id>` and the prompt `review it`.
7. The session runs steps 1–3 of "Design review", as `auto-design.md` says. It starts the
   Skeptic helper at the review effort of the first prompt. The rest stays: one helper,
   the final verdict, the second check, persist, the normal `AUTO DESIGN` end line.
8. The part that ends with a normal end line ends the session. The script checks it as
   today.

## Lines

- Run start: `Builds use effort medium. Brainstorming sessions use effort high. Reviews
  use effort xhigh.`
- The switch: `Session 2 starts its review at effort xhigh.` The report keeps it.
- A helper before the pause: when the stream of the design part shows a helper start (a
  `tool_use` block of the helper tool) before any pause line, and the prompt named a
  review effort, the script prints once: `Warning: session 2 started its review without
  the pause, at effort high.` The session goes on and is judged as today. The helper tool
  is named `Agent` in the stream (the session logs of 2026-10-27); a helper's own calls
  carry a `parent_tool_use_id` and do not count.
- The session's start and end lines stay as they are.

## The rules file: `skills/brainstorming/auto-design.md`

Step 4 becomes, word for word:

```
4. A decision that changes nothing gets no review: go on with step 6. Otherwise, on `review`: if the first prompt names a review effort, write the design to its epic file, commit nothing yet, and end your turn with one line, and nothing after it: `AUTO DESIGN review <epic file>`. The script resumes this session at that effort with the prompt "review it". Write that line once per session: after "review it", never write it again. Then, or at once when the prompt names no review effort, write the design to its epic file and run steps 1–3 of "Design review"; start the helper at the review effort, if the prompt names one. The helper's prompt holds your assumptions in place of my constraints. Your verdict as Arbiter is final. Apply each accepted objection to the epic file, once, and start no second helper. If that changed the design, run the check of step 3 once more with the changed paragraph, and start no second review. If the verdict is REJECT, or the second check answers `wait`, go on as for `wait`; any other answer goes on with step 6.
```

Steps 1–3 and 5–7 stay. The copy of the rules file in [auto-loop](auto-loop.md) changes
with it. The file keeps its LF line endings.

## Edge cases

- **One pause per session.** A second `AUTO DESIGN review` line fails the session:
  `it asked for its review twice. To go on by hand: claude --resume <id>`.
- **No session id.** A pause line with no session id in the part's `result` or `init`
  event fails the session: `its session id is unknown. Its epic file: <file>`.
- **A failed review part.** Its files stay as a failed design session leaves them
  today: the end line names the changed files, and the next run refuses a dirty tree.
- **Time limit.** The 90 or 120 minutes count both parts together, as with a cut session.
  The live check records the time of each part. The limits change only on measured
  evidence.
- **A cut by the 5-hour limit.** A cut in the design part resumes at `--b-effort`. A cut
  in the review part resumes at `--r-effort`. The cut prompt stays the hand-run prompt of
  D127. A cut counts toward the 3 cuts as today; the pause does not count as a cut.
- **A cut in the first seconds of the review part**, before the session has taken in
  `review it`: the resumed part may write the pause line again, and the session then
  fails as a second pause. Accepted as rare; the failure line names the session id.
- **No limit check between the parts.** It is one session, so the pause starts no wait
  and no weekly check. A cut in the review part is handled as any cut today.
- **Units.** The units of the first part's `result` count toward the run, as a cut
  part's do.
- **A build or triage.** The script looks for the pause only in design and phase
  sessions. A build and a triage keep their end checks as today.

## Cost

An estimate. The live check measured one small case: the cache survived the change of
effort ("Testing", "The live check"). A large design is not measured yet.

- The resume sends the conversation again, at about 60,000–100,000 tokens at the review.
  A change of effort likely breaks the cache, so expect one cache write: about
  75,000–125,000 units per reviewed design. That is about 30% more on a reviewed design
  of 240,000–380,000 units ([auto-loop](auto-loop.md), "Cost"). If the cache survives,
  it is about 10,000 units.
- The owner's work by hand pays the same, so this is the cost of the owner's way.
- The higher effort raises the review's own thinking. That is the point of the option.
- With equal efforts there is no pause and no extra cost.
- The new prompt sentence and the longer step 4 add about 120 tokens per design session.
- An owner who wants a cheaper run passes `--r-effort high` or the value of
  `--b-effort`.

## Testing

**The pre-check, before any code.** Two tiny headless runs in a scratch folder: one
prompt at `--effort medium`, then `--resume <id>` at `--effort high`. Find where a
session's effort shows: the stream's `init` event, the session log under
`~/.claude/projects/`, or nowhere. Write the result here. Expected cost: 30,000–60,000
units, an estimate. If no source shows the effort, stop and hand the question over: the
design rests on an untested resume at a new effort.

**Result, 2026-10-27: passed.** Run 1, `claude -p "Remember the word kiwi. Reply with
ok." --effort medium --output-format stream-json --verbose`; run 2, the same with
`--resume <id>`, the prompt "Which word did I ask you to remember?" and `--effort high`.
Run 2 answered "kiwi", and both runs report the same session id.

- **The stream shows no effort.** Its `init` event holds only
  `"per_turn_effort_active":true`, in both runs; the `result` event holds none.
- **The session log shows it for each part:**
  `~/.claude/projects/<project folder>/<session id>.jsonl`. Two records per model call:
  the `api-request` record holds `"output_config":{"effort":"medium"}`, and the
  assistant message holds `"effort":"medium","perTurnEffort":"medium"`. After the resume
  the same file gained the same records with `high`. The live check reads them with
  `grep`.
- **The cache survived the change of effort** in this tiny run: run 2 read 18,849 tokens
  from the cache and wrote 2,971. The live check measures the real case.
- Cost: run 1 about 16,000 units, run 2 about 8,000, about 24,000 in all.

**Unit tests** in `test_auto_loop.py`, with a fake `claude`:

1. `--r-effort`: default `xhigh`; each level is accepted; `HIGH` and `huge` exit 2.
2. The design and phase prompts hold `Review effort: <level>.` when it differs from
   `--b-effort`, and not when it is equal.
3. A part that ends with `AUTO DESIGN review <file>` starts a second part. Its command
   holds `--effort <r-effort>`, `--resume <id>` and the prompt `review it`.
4. The switch line prints, and the run-start line names all three efforts.
5. A helper start before the pause prints the warning once.
6. A second pause fails the session with its reason and id.
7. A pause with no session id fails the session.
8. A cut in the review part resumes at `--r-effort`. A cut in the design part resumes at
   `--b-effort`.
9. The time limit counts both parts; the units of both parts count.
10. A pause line in a build or triage changes nothing.

**The live check**, after the code: one run in the toy project, `auto_loop.py 1
--review 0.01 --b-effort medium --r-effort high`, with the output saved to a file. The
low review line makes the review start. Values away from the defaults show the switch.
It passes when:

- the run prints the switch line and no warning, and the session ends with a normal
  `AUTO DESIGN` line;
- the session log shows two parts, the second with the prompt `review it`, and the
  source found in the pre-check shows effort `high` for the second part;
- the helper's `tool_use` input in the stream holds effort `high`;
- the epic file and the decision log hold the review's objections.

It records, as facts: the cache write and read of the second part, from its `result`
usage; the time of each part. Its cost: about 150,000–400,000 units, an estimate.

**Result, 2026-10-27: every condition held.** One run, exit code 0, no second run;
report `toy-20261027-1732.txt`, session `f02facd7`.

- **The toy** differs from [auto-loop](auto-loop.md), "Checks", part 5, in two points.
  Its `## Now` is empty: with an open item, a run of 1 session builds and never designs.
  Its one entry is the output mismatch of [auto-triage](auto-triage.md), Part 4, marked
  `[phase 1] [owner]`, and the README says ``It prints `Hello, world`.``: the entry of
  part 5 ended as "nothing changes" in the runs of 2026-10-07 and 2026-10-26, and such a
  decision gets no review (`auto-design.md`, step 4). Folder:
  `%TEMP%\review-effort-live\toy`.
- **The run:** `Builds use effort medium. Brainstorming sessions use effort medium.
  Reviews use effort high.`, then `Session 1 starts its review at effort high.`, no
  warning, and the end `decided D2: main.py prints Hello, world as the README says, and
  a unittest test checks the output and exit code.` Held.
- **The session log:** part 1 ends with `AUTO DESIGN review docs/epics/greeting-text.md`;
  part 2 starts with the prompt `review it` and ends with `AUTO DESIGN decided D2: …`.
  All 6 `output_config` records before `review it` say `medium`, all 8 after it say
  `high`. Held.
- **The helper:** its `tool_use` input holds `"effort": "high"` (a `Plan` helper, the
  Skeptic), and its own log holds only `high`. Held.
- **The objections:** the toy's decision log lists 8, with the verdict REVISE: 3
  accepted, 2 accepted in part, 3 rejected. The epic file holds the accepted changes to
  the test (`sys.executable`, the test's own folder, text mode, the exit code), and
  `Status: decided by the model, 2026-10-27.` Held.
- **The cache survived the change of effort**, also at this size. Part 2, 7 calls: read
  244,345 tokens, wrote 9,175. Part 1, 5 calls: read 114,659, wrote 30,842. The numbers
  come from the per-call usage in the session log; the script does not keep the stream.
- **Time:** part 1 about 20 seconds, part 2 about 63 seconds with the helper; the report
  says 1 minute.
- **Units:** the probe 17,824; part 1 82,485; part 2 65,591; the helper 39,639. The
  report says 165,899: the probe and both parts, without the helper. In all about
  205,500, inside the estimate.

## The review of this design

One Skeptic helper, 24,799 tokens, 13 objections. The owner agreed with every proposed
verdict (D132).

- Accepted: a second check that answers `review` goes on to persist, and the pause line
  is written once (1); a source other than the script must show the new effort (4); a
  warning when a helper starts before the pause (7); the expensive cache case is the
  expected one (8); no pause when both efforts are equal (9); the pause line uses the
  existing `AUTO DESIGN` match and is checked first (10); the pause line is never
  written after `review it` (11, except a cut in the first seconds, accepted as rare).
- Accepted in part: the live check records the time of each part; the limits change
  only on evidence (3).
- Rejected: files left by a failed review part (2; as a failed design session today);
  no effort setting for the helper (5; the helper tool has one, seen 2026-10-27); `review
  it` starts a bigger review (6; the skill's review allows one helper, and the rules
  file holds its limits); phase sessions miss the rule (12; their prompt names the same
  rules file); a stray pause line in a build or triage (13; the script reads the pause
  only in design and phase sessions).
