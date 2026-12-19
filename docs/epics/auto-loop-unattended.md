# The auto loop runs until a plan limit

Designed 2026-10-26, reviewed the same day (REVISE, D116), built and checked by one real
run the same day. Decisions D111–D116 in [decision-log.md](decision-log.md). How to use
the script: [auto-loop-manual](../auto-loop-manual.md).

This file changes parts of [auto-loop](auto-loop.md): the command, the step choice, the
stop rules, how the script reads a session, the report and the summary. Where the two
differ, this file wins.

## Why

- A run stops early. nono-grid, 2026-10-17: the run stopped after 1 of 4 sessions,
  because the build waited for the owner's approval of 100 daily pictures.
- If the run went on after such a build, the step choice would pick the same blocked
  item again, and the run would stop with "no progress".
- The run knows nothing of the plan limits. It stops after 4 sessions by default, and
  a session that hits the plan limit fails.
- Every session runs at the owner's global effort. Builds and brainstorming cannot
  differ.
- The console says nothing while a session runs; a build can run for an hour. Its lines
  cut entries to 4 words, use code words, and show dollars that the owner does not pay
  on his plan.

## What the owner chose

1. Two options set the effort: `--b-effort` (default `high`) for triage, design and
   phase sessions, all of them `/brainstorming`; `--g-effort` (default `medium`) for
   builds, which run `/goal`.
2. The console prints sentences, one per line, as `time |  sentence`. Entries, items and
   decisions show in full. No lines about commits, tests or file reads.
3. No dollars for Claude sessions; his plan covers them. Jev's cost on OpenRouter shows,
   when Jev ran.
4. While a session runs, the console shows what it finished, live.
5. The order of his flow: a triage first, then a build, then the design of one entry.
6. A run goes on without him until a limit. One option picks what a limit does: wait
   for the reset of the 5-hour limit and go on, or stop.
7. Kept from [auto-loop](auto-loop.md): a design that spends money, reaches outside the
   project or loses data waits as a draft; a phase design ends the run; the failure
   stops stay.
8. The review's changes (D116): the headroom rule, the start probe, every limit window,
   the stop without plan numbers, keeping Windows awake, the progress rule kept out of
   the final reply, the narrower clearing of blocked items.

## The command

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" [sessions] [--until week|5h] [--week-line N] [--b-effort LEVEL] [--g-effort LEVEL] [--r-effort LEVEL] [--pass LINE] [--review LINE]
```

- `sessions`: an optional cap on the sessions of the run. Without it: no cap, but then
  the run needs plan numbers (see "Plan limits").
- `--until week` (default): near the 5-hour limit the run waits for its reset and goes on.
- `--until 5h`: near the 5-hour limit the run stops.
- `--week-line N`: a whole number from 1 to 100, default 100 (D130). In both modes the run stops
  before a session that would likely bring the weekly use to N% or more.
- `--b-effort`, `--g-effort`: one of `low`, `medium`, `high`, `xhigh`, `max`. Defaults:
  `--b-effort` triage `medium`, designs `high`, on a Max plan `medium`; `--g-effort`
  `medium` ([fable-designs](fable-designs.md), D153). Both
  `--b-effort high` and `--b-effort=high` work. Measured 2026-10-26: `claude -p` with
  `--effort low` and `--output-format stream-json --verbose` ran a session with a tool
  call.
- `--r-effort`: the effort of the design review in design and phase sessions, default
  `xhigh`, on a Max plan `high`, with the same values and checks; see [review-effort](review-effort.md) (D131).
- `--pass`, `--review`: as in [auto-loop](auto-loop.md).
- A bad value is a failed start check: one line, exit code 2, no session.

## The step choice

Replaced by "The step choice" of [loop-order](loop-order.md) (D139–D143).

Replaces "The step choice" of [auto-loop](auto-loop.md). The first line that holds,
from `TODO.md` as it is on disk:

1. `## Discovered` holds an entry without `[owner]`: **triage**.
2. `## Now` holds an open item that is not blocked: **build**.
3. An entry with `[owner]`, without `[draft]`, that this run has not skipped: **design**
   that entry. Earliest phase first, as before.
4. `## Discovered` holds any entry: the run ends. Only entries that wait for the owner
   are left.
5. `## Now` holds open items, all blocked: the run ends. Only work that waits for the
   owner is left.
6. A file in `docs/epics/` holds a line that starts with `Status: draft by the model`:
   the run ends.
7. Nothing of these: **phase**.

Lines 4–6 cost no session.

Replaced by "Blocked items" of [loop-order](loop-order.md) (D141).

**Blocked items.** When a build's reply ends with `AWAITING USER DECISION`, the script
keeps the full text of every open item as blocked, and the entries that this build
added to `## Discovered` as its hand-over. The set is cleared when:

- a later session adds an open item, or changes the text of one; or
- a design session decides (`decided`, not `parked` or `draft`) one of those hand-over
  entries.

A decided design of any other entry does not clear it. A build does the items it can
before it waits (nono-grid, 2026-10-17: it closed one item, then waited), so a blocked
item is one the build could not do. The set lives for one run only: the first build of
the next run may ask the same question once more. That costs one build per run, and
no file keeps the set.

## The stop rules

Replaces "The stop rules" of [auto-loop](auto-loop.md).

1. The run has started `sessions` sessions, when the cap is given.
2. A session failed, as before. A session that the plan limit cuts fails this way.
3. After a session, a tracked file has uncommitted changes, or a new untracked file is
   there. As before. A build commits its work before it waits.
4. No progress: a build closed no item and did not wait; a triage left as many entries
   without `[owner]` as before; two design sessions in a row left their entries as they
   were. As before.
5. A phase session ran.
6. Lines 4–6 of the step choice.
7. A plan limit, checked before each session (below).

A build that waits no longer stops the run. Exit codes: 0 for rules 1, 5, 6, 7; 1 for
rules 2, 3, 4 and Ctrl+C; 2 for a failed start check, including no plan numbers without
a cap.

## Plan limits

**The numbers.** A session's event stream holds `rate_limit_event` lines. Measured
2026-10-26: `rate_limit_info.unifiedWindows` holds `five_hour` and `seven_day`, each
with `utilization` (0 to 1), `resetsAt` (Unix seconds) and `status` (`allowed`); one
event came per model call (one call gave one event, two calls gave two). The script
keeps the latest numbers of every window it finds, not only these two. `five_hour` is
the 5-hour window; every other window counts like the weekly one.

**The start probe.** Before session 1 the script runs one tiny session: `claude -p
"Reply with the word ok." --model haiku --output-format stream-json --verbose`, with a
time limit of 2 minutes. It brings the first numbers, so session 1 is checked too.
Estimate: 20,000–40,000 units, once per run. With no numbers from the probe, the run
goes on only with a `sessions` cap; without one it stops before session 1, exit code 2,
and says that it cannot watch the plan limits (for example, a login with an API key,
which bills real dollars).

**The headroom.** For each finished session the script keeps how much it raised each
window: the use at its last event minus the use at its first event. A drop, after a
reset, counts as 0. For each kind of step (build, triage, design, phase) it keeps the
biggest rise of this run; a kind with no session yet uses the biggest rise of any kind.

**Before each session:**

- A weekly-like window: the run stops when its use plus the headroom reaches the week
  line, or its `status` is `rejected`. In both modes.
- The 5-hour window, when its use reaches 90%, or its use plus the headroom reaches
  100%, or its `status` is `rejected`: `--until 5h` stops the run. `--until week` prints
  why and until when it waits, sleeps until `resetsAt` plus one minute, prints that it
  goes on, forgets the 5-hour use and starts the session. It sleeps in steps of one
  minute and reads the clock each time. For `--until week`, [limit-resume](limit-resume.md)
  replaces this rule and adds the resume of a cut session (D127).
- A `status` such as `allowed_warning` during a session: one warning line, live.
- Ctrl+C during the wait: the run stops as for Ctrl+C, with its summary.

**Windows stays awake.** On Windows the script calls `SetThreadExecutionState` with
`ES_CONTINUOUS | ES_SYSTEM_REQUIRED` at the start, and clears it at the end. The
computer does not sleep during the run; the screen may turn off. Windows drops the
request when the script ends in any way. On other systems the script does nothing.

## A session

The command of [auto-loop](auto-loop.md) gains four parts: `--effort <level>`;
`--output-format stream-json` with `--verbose` in place of `--output-format json`; and
`--append-system-prompt` with the progress rule:

> A script runs this session and shows the owner your progress. Each time you finish a
> piece of work the owner would care about, write one line on its own:
> `PROGRESS: <what is done, in plain words, at most 15 words>`. Write none for reading,
> testing or committing, and none in your final reply.

**Reading the stream.** One thread reads standard output line by line, another reads
standard error, so neither pipe fills up. The main loop takes the lines as they come,
until the session ends or its time limit runs out; at the limit, and at Ctrl+C, it stops
the whole session as today. Each line is one JSON object; other lines are skipped.

- `assistant` with a text block, and no `parent_tool_use_id` (a helper's text has one):
  each line that starts with `PROGRESS:` prints at once.
- `rate_limit_event`: kept, as above.
- `result`: the session's result, with the fields of today's JSON object: `result`,
  `is_error`, `usage`. No `result` line: the session failed.

**Reading the reply.** Before the script looks for `AWAITING USER DECISION` or the
`AUTO DESIGN` line at the end of a reply, it drops every line that starts with
`PROGRESS:`. A model that breaks the rule cannot hide a wait.

## Jev's cost

**Jev's answer.** Read 2026-10-26 from one real design request, status 200. Its
top-level fields: `model` (`typesafe/jev-1.13-20260917`), `answers` (one object per
question, each with `noul` and `type`), `usage`, `id` and `provider` (`TypeSafe`).
`usage` held `input_tokens` 512, `output_tokens` 52 and `cost` 0.0000215: the cost in
dollars. One check costs about $0.00002, so a run's Jev cost is far below one cent.

The script sets the variable `AUTO_LOOP_JEV_LOG` for triage, design and phase sessions:
`~/.claude/auto-loop-reports/<report name>.jev`, the run's own report name, so a file
left by an earlier run is never counted. When the variable is set, `judge.py` adds one
line per answered request: `{"cost": <number or null>}`, the number from the answer
when it holds one. An answered request is one with status 200; the number is
`usage.cost`. At the end the script sums the lines and deletes the file:

- `Jev on OpenRouter: $0.04 for 6 checks.`
- `Jev on OpenRouter: less than $0.01 for 6 checks.` when the sum is above 0 and below
  one cent, the usual case.
- `Jev on OpenRouter: 6 checks, cost not reported.` when a line has no number.
- No line when Jev was not asked.

Jev's spend has no cap: a session calls it at most once or twice.

## The console and the report

Every line: `HH:MM |  <sentence>`. Long text wraps at 100 characters; the next line
starts with six spaces and `|  `. ASCII only: `—`, `–` and `·` print as `-`, curly quotes
as straight ones, `…` as `...`; other signs as today. The report file lives in
`~/.claude/auto-loop-reports/`, outside the project, as before. It is named at the
start, and each line goes to it as it prints, so a closed window keeps what was printed.

- **Run start:** the project, the mode and week line, the cap if any, both efforts, then
  the plan use from the probe.
- **Session start:** `Session N started: <the step in words>. Effort X, <time limit>.`
  Then the work in full: for a triage, each entry it will take (no `[owner]`, earliest
  phase first, at most 10); for a build, the number of open items only (D133,
  [short-report](short-report.md)); for a design, its entry; for a phase, "It designs
  the next phase".
- **During a session:** its `PROGRESS` lines, and limit warnings.
- **Session end:** `Session N finished after M minutes: <outcome>. Plan used: 5-hour
  P%, week Q%.` A build: items closed, or it waits for you. A triage: entries handled. A
  design: decided, parked or a draft, then the sentence of its `AUTO DESIGN` line. A
  phase: that sentence. A failure says why in words: the time limit, could not start, an
  error with the first 200 characters of its text, uncommitted changes or new files with
  their names, no item closed, no entry handled, the entry unchanged.
- **Waiting:** `The 5-hour limit is 91% used. The run waits for its reset at 13:30.` and
  `The 5-hour limit is reset. The run goes on.`
- **Run end:** why it stopped; when the cap stopped it, the next step with its entry in
  full; the total — sessions, time, token units ("a weighted count of tokens", with the
  weights of [cheaper-sessions](cheaper-sessions.md)), the last plan use; Jev's line;
  `Waits for you:` with each draft and its entry in full, a phase draft, a phase
  session's sentence, and each waiting build's full reply, or `Nothing waits for you.`;
  `What the run did:` with each session's end sentence and, below it, its items by
  title as [short-report](short-report.md) says (D133), its new decision headings and
  its new entries in full; the `git log` range of
  the run, or `No commit in this run.`; the report path.

Gone: dollars and units per session, commit lines, the `--shortstat` line.

## Testing

`test_auto_loop.py`, with `FakeClaude` giving stream lines:

- the new step order, and blocked items: a waiting build goes on; the set clears after a
  new or changed item, or a decided hand-over entry, and not after another decided
  design; lines 4–6 end the run;
- the limits: the probe, no numbers with and without a cap, the headroom by kind of
  step, a drop after a reset, a third window, `rejected`, a wait with a fake clock and a
  fake sleep, a stop in `5h` mode, a stop at the week line in both modes, a session cut
  by the limit;
- the options: defaults, bad values exit 2, `--effort` in each session's command;
- the stream: `PROGRESS` lines print live, other text and a helper's text do not, a
  `PROGRESS` line after `AUTO DESIGN` or `AWAITING USER DECISION` does not hide it, a
  missing `result` fails, the time limit and Ctrl+C stop the session;
- the console: the time format, wrapping, full texts, the ASCII signs, the plan use;
- Jev's cost line, all three forms; a `.jev` file of another run is not counted;
- keeping Windows awake: set at the start, cleared at the end, also after a failure.

`test_judge.py`: the cost line, with and without the variable.

No real test of a wait or a cut: a real wait costs a whole 5-hour window. One real
check run in a scratch git folder, as in [auto-loop](auto-loop.md), with the probe, one
build and one design session, and both effort options set away from their defaults.

**Result, 2026-10-26: every condition held.** One run, exit code 0, no second run:
`auto_loop.py 2 --review 0.01 --b-effort medium --g-effort low` in the toy project
`auto-loop-unattended/toy` of the temp folder, built as in [auto-loop](auto-loop.md),
"Checks", part 5. `test_auto_loop.py` (21 tests) and `test_judge.py` (27) passed before.

```
06:58 |  Plan used now: 5-hour 54%, week 35%.
06:58 |  Session 1 started: build of 1 open item. Effort low, no time limit.
06:58 |  README now names the right python command
06:58 |  Session 1 finished after less than a minute: 1 item closed. Plan used: 5-hour 55%, week
      |  35%.
06:58 |  Session 2 started: design of one queue entry. Effort medium, up to 90 minutes.
06:59 |  Decided to leave main.py as is until phase 2; logged as D2
06:59 |  Session 2 finished after 1 minute: parked D2: main.py stays one line until phase 2; nothing
      |  is lost meanwhile. Plan used: 5-hour 57%, week 35%.
06:59 |  Total: 2 sessions in 1 minute. Tokens: 117,553 units, a weighted count of tokens. Plan
      |  used: 5-hour 57%, week 35%.
06:59 |  Jev on OpenRouter: less than $0.01 for 1 check.
```

- The probe line shows the plan use. Held: the `rate_limit_event` shape of the design
  is right.
- Each session printed one `PROGRESS` line before its end line. Held.
- Each end line shows the plan use. Held.
- Jev's line shows, and the `.jev` file is gone after the run. Held.
- All 32 lines of the report start with a time or with `      |  `. Held, by `grep`.
- The toy project: `README.md` holds `python`, the item is in `TODO_DONE.md`, D2 is in
  the log, `main.py` is unchanged, two commits, nothing uncommitted.
- The design got `review 0.05` and no Skeptic review: `auto-design.md` gives none to a
  decision that changes nothing.
- The cost: 117,553 units for the probe and both sessions, under the expected
  250,000–450,000. The plan use rose from 54% to 57% of the 5-hour window.

## Built 2026-10-26: details that this design left open

The effort options, live progress, the console and Jev's cost.

- An item's full text is all its lines, joined with spaces. Its first line names it:
  an item whose text changes but whose first line stays is not closed.
- A word longer than a line, such as a long path, stays whole on its own line.
- A session under one minute "finished after less than a minute"; from one hour on, a
  time reads "1 hour 30 minutes".
- A failure in words: `it failed with exit code N: <text>`, `it failed with an error:
  <text>`, `it ended without a result: <text>`, `it could not start: <problem>`, `it
  ran over its time limit of N minutes`, followed by the files with changes, `it left
  uncommitted changes in <files>`, `it left new untracked files: <files>`, `it gave no
  AUTO DESIGN line at the end of its reply`. The text is the result's text, else
  standard error, else the lines that are no JSON; at most 200 characters.
- A design's outcome is its `AUTO DESIGN` line without those two words, e.g. `decided
  D70: <sentence>`. With no such line it is only the word.
- The report file is made at the start. A `.jev` file of the same name also makes the
  run take the next number, so a log of another run is never read.
- The reader of a session looks at the clock once a second, so the time limit and
  Ctrl+C work while no line comes.
- An effort level must be written exactly, in lower case: `HIGH` is a bad value.

The step order, blocked items and plan limits.

- The shape of `rate_limit_event` comes from the design's measure, not from a saved
  line: `unifiedWindows` is read as a map from a window's name to its numbers. The
  check run shows whether the probe line gets the plan use.
- The probe's tokens count in the run's total. A probe that cannot start, runs over 2
  minutes or ends with an error gives the numbers it printed before, often none.
  Ctrl+C during the probe: one line, exit code 1, no report.
- No plan numbers and no cap: one line on standard error, exit code 2, no report, as
  for a start check.
- Before a session, the weekly-like windows come first, so a stop wins over a wait.
  After a wait the step choice and the check run again.
- A 5-hour window with no reset time stops the run in both modes: it cannot wait.
- A warning prints once per window and state in a session: `is reached` for
  `rejected`, `is N% used and close to its end` for `allowed_warning`, the state's own
  word for any other.
- `Plan used:` ends every session's end line, the Ctrl+C line and the total; without
  numbers it is left out. A window's name: `5-hour`, `week`, else its own name with
  spaces, e.g. `seven day opus`.
- Blocked items are the full texts after the waiting build, so the line it adds to an
  item does not clear them. A hand-over entry is found by the start of its text without
  marks, so the `[owner]` of a triage does not hide it.

## Cost

- The script uses no tokens.
- The start probe: 20,000–40,000 units once per run, an estimate.
- The progress rule: about 80 tokens in each call's cached start, and a few lines of
  output; under 3,000 units per session, an estimate. A session uses 250,000–650,000.
- `medium` for builds should cost less than `high`. Not measured.
- A blocked build may ask its question once more at the start of each run: one build.
- With `--until week` a run can use the plan up to the week line. That is its purpose.
- The check run: about 250,000–450,000 units.
- The Skeptic review: 37,881 tokens (D116).
