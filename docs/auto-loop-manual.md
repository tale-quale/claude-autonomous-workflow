# auto_loop.py — manual

Design and reasons: [auto-loop](epics/auto-loop.md),
[auto-loop-unattended](epics/auto-loop-unattended.md) and
[one-item-sessions](epics/one-item-sessions.md), decisions D111–D116 and D122.

## NAME

`auto_loop.py` — runs the workflow of a project without you. It starts one new Claude
session per step: triage, build, design or phase.

## SYNOPSIS

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" [SESSIONS]
       [--until week|5h] [--week-line N]
       [--b-effort LEVEL] [--g-effort LEVEL]
       [--pass LINE] [--review LINE]
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --help
```

Run it in PowerShell, in the root folder of the project.

## DESCRIPTION

The script is the loop. It holds no model and uses no tokens itself. Each step runs in
a new headless Claude session, one after another. "Headless" means the session runs with
no chat window and asks you nothing.

Before each session, the script reads `TODO.md` and picks the first step that fits:

1. **triage** — `## Discovered` holds an entry without `[owner]`. The session runs
   `/brainstorming triage auto`. It sorts up to 10 entries: fix, drop or design. Jev
   (a decision model on OpenRouter) checks each light decision. What does not pass gets
   `[owner]`.
2. **build** — `## Now` holds an open item that is not blocked. The session runs `/goal`
   with `autonomous-development`. It builds the items of `## Now`.
3. **design** — `## Discovered` holds an `[owner]` entry that is not a draft. The
   session designs that one entry, with no questions to you. The earliest phase goes
   first.
4. **end** — only entries that wait for you are left (drafts).
5. **end** — `## Now` holds only blocked items.
6. **end** — a phase design waits for you as a draft.
7. **phase** — nothing else is left. The session designs the next phase of `PLAN.md`.
   The run always ends after it, so you read the phase before it is built.

**Blocked items.** A build first does all the items it can. Then it may stop and
wait for you. Its open items now count as blocked. The run builds again only when:

- a later session adds an item to `## Now`, or changes one; or
- a design session decides the question that the build handed over.

The build's question goes to "Waits for you" at the end of the run. The next run forgets
the blocked items, so its first build may ask the same question once more.

**Parts.** A big item may need more than one build. When a build's context grows past
the context line (100,000 tokens), the skill's hook tells it to stop at the next clean
point. The build commits its work, writes what is done and what is left to
`HANDOVER.md`, and ends its reply with the line `PART DONE`. The script then checks four
things:

1. The build made a commit.
2. Its context really passed the line.
3. Its commits changed a file besides `HANDOVER.md` and `TODO.md`.
4. `HANDOVER.md` holds exactly one new part, for exactly one open item.

When all four hold, the part counts as progress. The next build goes on with the same
item, in a new session. When a check fails, the session failed, and its end line names
the check.

**The part 5 stop.** Before each build, the script reads `HANDOVER.md`. When an open
item is still open after 5 parts, the run stops before the build, with exit code 0. The
item goes to "Waits for you": split it in brainstorming, or build it by hand with
`/goal`. The count comes from the file, so it holds across runs. By hand, there is no
limit.

**Drafts.** A design that spends money, changes things outside the project, or deletes
data that git does not hold is not decided by the model. It stays a draft in
`docs/epics/`, and its entry gets `[draft]`. The run goes on with other work.

## ARGUMENTS

`SESSIONS`
: The most sessions this run may start. A whole number, 1 or more.
  Default: no cap. Without a cap, the run needs your plan numbers (see PLAN LIMITS).
  The run also ends earlier when a stop rule holds (see STOP RULES).
  Example: `auto_loop.py 10`.

`--until week|5h`
: What the run does when the 5-hour limit of your plan is close (90% used).
  - `week` (default): the run waits until the 5-hour limit resets, then goes on. It runs
    until the weekly limit reaches the week line, or the work runs out.
  - `5h`: the run stops. You start it again later.

  If your plan gives no reset time, the run stops in both modes.
  Example: `--until 5h`.

`--week-line N`
: The weekly limit line, in percent. A whole number from 1 to 100. Default: `80`.
  Before each session, the run stops when that session would likely bring your weekly
  plan use to N% or more. This works in both `--until` modes. Set it lower to keep part
  of your week for your own work.
  Example: `--week-line 60`.

`--b-effort LEVEL`
: The effort of brainstorming sessions: triage, design and phase. Default: `high`.

`--g-effort LEVEL`
: The effort of build sessions (`/goal`). Default: `medium`.

  Possible values for both effort options:

  | LEVEL | What it means |
  |---|---|
  | `low` | Least thinking. Fastest, fewest tokens. |
  | `medium` | Some thinking. |
  | `high` | Deeper thinking. |
  | `xhigh` | Deeper than `high`, just below the maximum. |
  | `max` | Most thinking. Slowest, most tokens. |

  More effort means more tokens per session. Both `--b-effort high` and
  `--b-effort=high` work. Write the level in lower case: `HIGH` is a wrong value.

`--pass LINE`
: The pass line of an auto triage. A number above 0 and at most 1. A comma works as a
  decimal point. Default: `0.65`, the line of `judge.py`.
  Jev gives each light decision a score. The model may decide alone only when the score
  is at least LINE. A higher LINE sends more entries to you; a lower one lets the model
  decide more.
  Example: `--pass 0.8`.

`--review LINE`
: The review line of a design session. A number above 0 and at most 1. A comma works as
  a decimal point. Default: `0.70`.
  Jev scores how complex a design is. At LINE or above, a Skeptic helper reviews the
  design before it is decided. A lower LINE means more reviews: safer designs, more
  tokens.
  Example: `--review 0.5`.

`--help`
: Prints the arguments and exits.

A wrong value of any argument stops the script before any session starts (exit code 2).

## TIME LIMITS

Each session has a time limit. A session that runs over it is stopped and counts as
failed.

| Step | Time limit |
|---|---|
| triage | 30 minutes |
| design | 90 minutes |
| phase | 120 minutes |
| build | none |

## PLAN LIMITS

Each session reports how much of your plan is used: the 5-hour limit, the weekly limit,
and any other limit your plan has. The script reads this for free.

**The start probe.** Before session 1, the script runs one tiny session on the small
model (haiku), with a time limit of 2 minutes. It only reads your plan numbers. It costs
about 20,000–40,000 units, an estimate, and they count in the run's total. With no
numbers, the run starts only when you gave a `SESSIONS` cap. This happens, for example,
when Claude Code logs in with an API key. Then every session costs real dollars.

**The headroom.** The script notes how much each session raised your plan use. For
each kind of step, it keeps the biggest rise of this run. A build usually needs the
most.

**Before each session:**

- The weekly limit (and any other long limit): the run stops when its use plus the
  headroom reaches the week line.
- The 5-hour limit: when its use is 90% or more, or its use plus the headroom reaches
  100%, `--until week` waits for the reset and `--until 5h` stops the run.
- A limit that is already reached counts the same way.
- The weekly check comes first: when both hold, the run stops and does not wait.

While the run waits, it checks the clock once a minute. One line says why and until
when it waits; one line says when it goes on.

During a session, a limit that comes close prints one warning line, for example
`Warning: the weekly limit is 76% used and close to its end.`

A session can still hit the plan limit in the middle of its work. Then it fails, its
work may stay uncommitted, and the run stops.

## STOP RULES

The run stops when one of these holds:

1. It has started `SESSIONS` sessions.
2. A session failed: it could not start, ran over its time limit, ended with an error,
   hit the plan limit, or ended with `PART DONE` and failed a check (see Parts).
3. After a session, files have uncommitted changes, or a new untracked file is there.
4. No progress: a build closed no item, did no part and did not wait; a triage handled
   no entry; two design sessions in a row left their entries as they were.
5. A phase session ran.
6. Nothing is left that the run may do (steps 4–6 of DESCRIPTION).
7. A plan limit (see PLAN LIMITS).
8. Before a build, an open item is still open after 5 parts (see The part 5 stop).

A build that waits for you does not stop the run.

## START CHECKS

Before the first session, the script checks:

- the arguments have valid values;
- the `claude` command is found;
- the current folder is the root of a git repo;
- `TODO.md` and `PLAN.md` are there;
- tracked files have no uncommitted changes;
- the user variable `OPENROUTER_API_KEY` is set;
- the `/goal` line can be read from the `autonomous-development` skill;
- the start probe brings plan numbers, or you gave a `SESSIONS` cap.

If a check fails, the script prints one line that names the problem and exits with
code 2. No session starts.

## OUTPUT

Every line starts with the time: `HH:MM |  sentence`. A long sentence goes on in the
next line, which starts with `      |  `. Lines are at most 100 characters; a word longer
than that, such as a long path, stays whole. Only ASCII signs: a dash prints as `-`.
Example:

```
10:47 |  Run started in MeshBowl. It runs until the weekly limit reaches 80%, and it waits for each
      |  reset of the 5-hour limit.
10:47 |  Builds use effort medium. Brainstorming sessions use effort high.
10:47 |  Plan used now: 5-hour 12%, week 31%.
10:47 |  Session 1 started: triage of 2 new queue entries. Effort high, up to 30 minutes.
10:47 |  Entry 1: [phase 4] No launch date of the daily pictures is recorded anywhere.
10:47 |  Entry 2: [phase 4] The store text names 90 pictures, and the plan names 100.
10:52 |  Decided the launch date entry as a fix: the date goes to the store epic
11:02 |  Session 1 finished after 15 minutes: 2 entries handled. Plan used: 5-hour 18%, week 33%.
11:02 |  Session 2 started: build of 1 open item. Effort medium, no time limit.
11:02 |  First in line: [phase 4] The launch date goes to the store epic - D41.
11:30 |  Generated 10 new images for World 1
12:15 |  Session 2 finished after 1 hour 13 minutes: 1 item closed. Plan used: 5-hour 91%, week 38%.
12:15 |  The 5-hour limit is 91% used. The run waits for its reset at 13:30.
13:31 |  The 5-hour limit is reset. The run goes on.
18:40 |  Run stopped: the weekly limit is 81% used, at or above your line of 80%.
18:40 |  Total: 9 sessions in 7 hours 53 minutes. Tokens: 3,912,400 units, a weighted count of
      |  tokens. Plan used: 5-hour 40%, week 81%.
18:40 |  Jev on OpenRouter: less than $0.01 for 6 checks.
```

- **Run start:** the project, how the run ends, the cap if you gave one, both efforts,
  and your plan use from the start probe.
- **Session start:** what the session does, its effort and time limit, then the full
  text of its work: the entries of a triage (at most 10, the earliest phase first), the
  first item of a build that is not blocked, the entry of a design. When `HANDOVER.md`
  holds parts of that item, the start line says so: `It continues the item after part 2.`
- **During a session:** short lines that the session writes when it finishes a piece of
  work, and a warning when your plan limit is close.
- **Session end:** how long it took, how it ended, and your plan use now. A part says
  `part 2 of <item> done`. A failure says why, for example `it failed with an error:
  <the first 200 characters>`.
- **Run end:** why the run stopped; after a cap, the next step; the totals; Jev's cost;
  what waits for you, with the full reply of each build that waits; what the run did,
  with each closed item, new item, new decision and new entry in full; the `git log`
  command that shows all its commits; and where the report is saved.

**Warnings under "Waits for you".** Besides the drafts, the builds that wait and an item
after 5 parts, two warnings can show there:

- `Session 3 passed the context line, but the hook did not fire.` The build's context
  grew past the line, but the hook left no mark for that session. The hook is the part
  of the skill that starts the stop at a clean point. Without it, the build ran on with
  no stop. Check that the hook still works.
- `HANDOVER.md holds a section for no open item: <heading>.` A section stayed in the
  file, but no open item has that name. Its item may be closed, or its first line may
  have changed.

**Units** are a weighted count of tokens: input 1, cache read 0.1, cache write 2,
output 5. They show how much of your plan the run used.

**Jev's cost** shows only when Jev ran: `Jev on OpenRouter: $0.04 for 6 checks.` This
is real money on your OpenRouter account. One check costs about $0.00002, so the line
usually says `less than $0.01`. If OpenRouter gives no number, the line counts the
checks only. Claude sessions show no dollars, because your plan covers them.

## FILES

`~/.claude/auto-loop-reports/<project>-<YYYYMMDD-HHMM>.txt`
: The report of a run: every line it printed. A second run in the same minute adds
  `-2`, `-3` and so on. Each line is written at once, so the file keeps what was
  printed even when the window is closed.

`~/.claude/auto-loop-reports/<project>-<YYYYMMDD-HHMM>.jev`
: Jev's log during a run: one line per check. The run reads it for Jev's cost and
  deletes it at the end.

`TODO.md`, `PLAN.md`, `docs/epics/`, `docs/epics/decision-log.md`
: What the sessions read and write in the project.

`HANDOVER.md`
: In the project root. One section per item in progress: its part, what is done, what
  is left. A build writes it at `PART DONE`; the close of the item removes the section.
  The script reads it for the part 5 stop, the start line and a warning.

## ENVIRONMENT

`OPENROUTER_API_KEY`
: Your OpenRouter key, for Jev. Required. Build sessions do not get it, so a project
  cannot spend from it.

`GOAL_CONTEXT_LINE`
: The context line in tokens, for the hook and for the script's checks of a part.
  Default: `100000`. Set it lower only for a test run.

## EXIT STATUS

| Code | Meaning |
|---|---|
| `0` | The run ended by its rules: the session cap, nothing left, a phase session, a plan limit, an item after 5 parts. |
| `1` | A session failed, left files behind or made no progress; or you pressed Ctrl+C. |
| `2` | A start check failed. No session started. This includes no plan numbers without a `SESSIONS` cap. |

## EXAMPLES

Run with the defaults: wait for 5-hour resets, stop at 80% of the week.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py"
```

Use one 5-hour window only, and at most 6 sessions.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" 6 --until 5h
```

Keep half of the week for your own work. Give builds more effort.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --week-line 50 --g-effort high
```

Let the model decide less alone: a higher pass line, more design reviews.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --pass 0.8 --review 0.5
```

## NOTES

- Keep the PowerShell window open. The script keeps Windows awake while it runs; the
  screen may still turn off. Closing the lid of a laptop can still put it to
  sleep.
- Don't work in the project while a run goes on. A session may commit your
  half-finished edits, or the run stops on them.
- Press Ctrl+C to stop a run. The session in progress stops too, and the run prints its
  summary.
- The run never pushes to a remote. Each session commits its own work.
- Every session counts toward your plan limits, like a session you run by hand.

## SEE ALSO

[auto-loop](epics/auto-loop.md), [auto-loop-unattended](epics/auto-loop-unattended.md),
[one-item-sessions](epics/one-item-sessions.md), [auto-triage](epics/auto-triage.md), `skills/brainstorming/auto-triage.md`,
`skills/brainstorming/auto-design.md`.
