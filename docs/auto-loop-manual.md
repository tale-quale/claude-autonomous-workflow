# auto_loop.py — manual

Design and reasons: [auto-loop](epics/auto-loop.md),
[auto-loop-unattended](epics/auto-loop-unattended.md), decisions D111–D116, and
[review-effort](epics/review-effort.md), decisions D131–D132.

## NAME

`auto_loop.py` — runs the workflow of a project without you. It starts one new Claude
session per step: triage, build or design.

## SYNOPSIS

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" [SESSIONS]
       [--until week|5h] [--week-line N]
       [--b-effort LEVEL] [--g-effort LEVEL] [--r-effort LEVEL]
       [--pass LINE] [--review LINE] [--ask] [--watch]
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --help
```

Run it in PowerShell, in the root folder of the project.

## DESCRIPTION

The script is the loop. It holds no model and uses no tokens itself. Each step runs in
a new headless Claude session, one after another. "Headless" means the session runs with
no chat window and asks you nothing.

Before each session, the script reads `TODO.md` and picks the first step that fits:

1. **triage** — `## Discovered` holds an entry without `[owner]` that is not held. The session runs
   `/brainstorming triage auto`. It sorts up to 10 entries: fix, drop or design. Jev
   (a decision model on OpenRouter) checks each light decision. What does not pass gets
   `[owner]`.
2. **build** — `## Now` holds an open item that is not blocked and has no `[phase 999]`
   mark. The session runs `/goal` with `autonomous-development`. It builds one item.
3. **design** — `## Discovered` holds an `[owner]` entry that is not a draft and not
   held. The session designs that one entry, with no questions to you. An entry that an
   open item waits for goes first, then the earliest phase.
4. **held entries** — a held entry is left: steps 1 and 3 again, now with the held
   entries.
5. **end** — only entries that wait for you are left (drafts).
6. **end** — `## Now` holds only blocked or `[phase 999]` items.
7. **end** — nothing is left to do.

Steps 5–7 cost no session. Each prints one more line: `The loop starts no new plan work:
that needs your /brainstorming.` The loop never designs a phase. Only you shape a phase,
by hand in `/brainstorming`.

**Blocked items.** A build tries one item, and it may stop and wait for you. The open
items whose text it changed now count as blocked. If it changed none, every open item
counts as blocked. A new item is free at once, and the run builds it. A blocked item is
free again when:

- a later session gives it a new title (this frees that item alone). A new text under the
  old title does not free it;
- a design session decides an entry that the item names, by the first 4 words of the entry
  (this frees the items that name it); or
- a design session decides a question that a build handed over (this frees all of them).

The build's question goes to the list "Waits for you" at the very end of the run. The
next run forgets the blocked items, so its first build may ask the same question once more.

**Answers during the run.** With `--ask`, a build that waits asks you at once, and the
run stands still:

```
Session 4 asks: Do you approve the crosses, ticks and glow?
Answer, or Enter to go on (50 minutes):
```

- Type one line and press Enter: the same session goes on with your text inside a fixed
  prompt, at the same effort. It counts as one session, with the units and time of all
  its parts. It then ends like any build: it closes the item, or it asks again.
- An answer to a design question is the decision. The build writes it to the decision
  log as a new decision that quotes your words, deletes its `[design]` entry, and goes
  on with the item. If your answer does not settle the question, the build adds your
  words to the entry and asks again.
- Press Enter, or give no answer for 50 minutes: the run goes on. The session goes to the
  list and its items count as blocked, as without `--ask`.
- Press Ctrl+C: the run stops, and the session stays on the list.

Your answer goes into the report as `You answered: <text>`. An answer inside the hour is
cheap, because the cache still holds the session: about 20,000 units against
240,000–330,000 a day later. For a long discussion, use `claude --resume`. A session
with no known id cannot go on, so the run does not ask and only lists it. Keys that you
press while a session runs do not count as an answer. The pause counts in no session's
time.

**`[phase 999]` items.** An item that starts with `[phase 999]`, with or without `**` in
front, starts no build. It waits until you say so. It still counts as an open item. The
list at the end of the run counts these items in one line.

**Entries that an open item waits for.** An entry counts as waited for when the text of
an open item holds its first 4 words, without its marks. Such an entry goes first among
designs, ahead of an earlier phase.

**Held entries.** The entries that a design session adds are held for the rest of the
run. They start no triage and get no design while anything else can run. Then step 4
gives them their turn, and the run goes on. The next run forgets what was held.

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
: What the run does at the 5-hour limit of your plan.
  - `week` (default): the run uses each 5-hour window to 100%. At the limit it waits
    until the limit resets, then goes on. A session that the limit cuts in the middle
    also waits, then goes on (see PLAN LIMITS, "A cut session"). The run goes on until
    the weekly limit reaches the week line, or the work runs out.
  - `5h`: the run stops when the 5-hour limit is close (90% used). You start it again
    later.

  If your plan gives no reset time, the run stops in both modes.
  Example: `--until 5h`.

`--week-line N`
: The weekly limit line, in percent. A whole number from 1 to 100. Default: `100`.
  Before each session, the run stops when that session would likely bring your weekly
  plan use to N% or more. This works in both `--until` modes. With the default, the run
  may use your whole week. To keep part of the week for your own work, set a lower
  line: `--week-line 80` keeps about a fifth of it.
  Example: `--week-line 60`.

`--b-effort LEVEL`
: The effort of brainstorming sessions: triage and design. Default: triage `medium`;
  designs `high`, on a Max plan `medium`. When you give it, it sets both.
  The review of a design runs at `--r-effort`.
  On a Max plan, `--b-effort high` sets triage to `high` too. Designs then run at the
  same effort as the review, so the review starts at once, with no pause.

`--g-effort LEVEL`
: The effort of build sessions (`/goal`). Default: `medium`.

`--r-effort LEVEL`
: The effort of the design review in design sessions. Default: `xhigh`, on a Max
  plan `high`.
  When it differs from `--b-effort`, such a session pauses before its review. The run
  then resumes the same session at this effort with the prompt `review it`, as you do
  by hand. Both parts count as one session, with one time limit. When both efforts are
  the same, the session reviews at once, with no pause. Triage has no review.
  Example: `--r-effort high`.

  Possible values for all three effort options:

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

`--ask`
: When a build waits, ask you at once and pause up to 50 minutes for a one-line answer.
  See "Answers during the run". It needs a console. Without it the run never pauses.
  Example: `--ask`.

`--watch`, `-w`
: Show live what each session does, in this terminal. The screen of the viewer takes the
  place of the plain lines. See "WATCH A RUN". Without it the run prints plain lines.
  Example: `--watch`.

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
| build | none |

## MODELS

The plan picks the models. At its start, before the probe, the script reads your plan
tier from Claude Code's own file `~/.claude.json`. This costs no tokens.

- On a Max plan, designs and their reviews run on Fable. Builds and triage run on Opus.
- On any other plan, every session runs on Opus.
- When the file has no tier, or the start probe finds no plan numbers, the plan is
  unknown. Then every session runs on Opus. A login with an API key is such a case.

The run reads the tier once and keeps it to its end. All parts of one session use the
same model. When Fable is busy, the session fails; there is no fallback model. A Fable
token costs your plan about twice an Opus token. The token units in the report do not
show this; the plan use in percent does.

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
- The 5-hour limit with `--until week`: the run waits for the reset only when the limit
  is reached (100% used). There is no 90% line and no headroom.
- The 5-hour limit with `--until 5h`: when its use is 90% or more, or its use plus the
  headroom reaches 100%, the run stops.
- A limit that is already reached counts the same way.
- The weekly check comes first: when both hold, the run stops and does not wait.

While the run waits, it checks the clock once a minute. One line says why and until
when it waits; one line says when it goes on.

During a session, a limit that comes close prints one warning line, for example
`Warning: the weekly limit is 76% used and close to its end.`

**A cut session.** With `--until week`, a session may reach the 5-hour limit in the
middle of its work. Claude Code then ends it with an error. The run calls this a cut.

1. A build or a triage that is already done ends there: its tree is clean, and it
   closed an item or handled an entry. A design session always goes on.
2. The run prints the cut line with the session id, for example
   `Session 2 was cut by the 5-hour limit. The run waits for its reset at 19:50. To go on
   by hand: claude --resume 3f2a...`.
3. It waits until the reset plus one minute.
4. It checks the weekly limit again, without the headroom. At the week line, or when the
   limit is reached, the run stops, and the session counts as failed.
5. Otherwise it resumes the same session: the same command plus `--resume <id>`. A build
   gets its `/goal` line again. Other sessions get the prompt that Claude Code sends to a
   session you run by hand after a reset.

Limits of a cut:

- A session may be cut 3 times. A fourth cut fails it.
- When the reset time is already past, the run waits 5 minutes instead. Such a cut does
  not count toward the 3. Three of them in a row fail the session.
- A cut with no reset time or no session id fails the session.
- With `--until 5h`, or when another limit cuts the session, the session fails.
- The run's own time limit and Ctrl+C are never a cut. Ctrl+C during the wait stops the
  run with its summary.
- Ctrl+X does not change a cut. After Ctrl+X, a cut session still waits for its reset
  and goes on; the run stops after it (D159).

A cut session counts as one session. Its time limit counts only its working time, not
the wait. Its end line says how often it was cut, for example `Session 2 finished after
41 minutes, cut 1 time by the 5-hour limit: 1 item closed.` Each cut costs one new cache
write of the session's context, because the cache is gone after the wait.

**Go on by hand after a stop.** When a cut session fails or the run stops after a cut,
the session's work is not lost. The cut line and the stop line name the session id.

1. Wait until the limit resets.
2. In the project folder, run `claude --resume <session id>`.
3. Tell it to go on. For a build, send the `/goal` line again.
4. When it is done and the tree is clean, start `auto_loop.py` again.

## STOP RULES

The run stops when one of these holds:

1. It has started `SESSIONS` sessions.
2. A session failed: it could not start, ran over its time limit, ended with an error,
   or hit a plan limit that the run does not wait for (see PLAN LIMITS, "A cut
   session").
3. After a session, files have uncommitted changes, or a new untracked file is there.
4. No progress: a build closed no item and did not wait; a triage handled no entry; two
   design sessions in a row left their entries as they were.
5. Nothing is left that the run may do (steps 5–7 of DESCRIPTION).
6. A plan limit (see PLAN LIMITS).
7. You pressed Ctrl+X. While a session runs, the run lets it end by its usual rules and
   then stops. With no session running, it stops at once; a wait for a reset ends at
   once. Rules 1–4 come first: after a failed session, for example, the run stops with
   that reason and exit code.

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
- with `--ask`, standard input is a terminal (Git Bash's window is not one: use PowerShell);
- the start probe brings plan numbers, or you gave a `SESSIONS` cap.

If a check fails, the script prints one line that names the problem and exits with
code 2. No session starts.

## OUTPUT

Every line starts with the time: `HH:MM |  sentence`. A long sentence goes on in the
next line, which starts with `      |  `. Lines are at most 100 characters; a word longer
than that, such as a long path, stays whole. Only ASCII signs: a dash prints as `-`.
Example:

```
10:47 |  Run started in MeshBowl. It runs until the weekly limit reaches 100%, and it waits for
      |  each reset of the 5-hour limit.
10:47 |  Plan tier: default_claude_max_5x, so designs use Fable.
10:47 |  Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Fable at
      |  effort medium. Reviews use Fable at effort high.
10:47 |  Plan used now: 5-hour 12%, week 31%.
10:47 |  Ctrl+X stops the run after the current session. Ctrl+C stops it at once.
10:47 |  Session 1 started: triage of 2 new queue entries. Opus, effort medium, up to 30 minutes.
10:47 |  Entry 1: [phase 4] No launch date of the daily pictures is recorded anywhere.
10:47 |  Entry 2: [phase 4] The store text names 90 pictures, and the plan names 100.
10:52 |  Decided the launch date entry as a fix: the date goes to the store epic
11:02 |  Session 1 finished after 15 minutes: 2 entries handled. Plan used: 5-hour 18%, week 33%.
11:02 |  Session 2 started: build of 1 open item. Opus, effort medium, no time limit.
11:30 |  Generated 10 new images for World 1
12:15 |  Session 2 finished after 1 hour 13 minutes: 1 item closed. Plan used: 5-hour 100%, week 38%.
12:15 |  - Closed item: [phase 4] The launch date goes to the store epic. (D41)
      |    Done: the store epic names the launch date of the daily pictures.
12:15 |  The 5-hour limit is 100% used. The run waits for its reset at 13:30.
13:31 |  The 5-hour limit is reset. The run goes on.
18:40 |  Run stopped: the weekly limit is 97% used, and the next build would likely bring it to your
      |  line of 100%.
18:40 |  Total: 9 sessions in 7 hours 53 minutes. Tokens: 3,912,400 units, a weighted count of
      |  tokens. Plan used: 5-hour 40%, week 97%.
18:40 |  Jev on OpenRouter: less than $0.01 for 6 checks.
```

- **Run start:** the project, how the run ends, the cap if you gave one, your plan tier
  and what it means for the models, the model and effort of builds, triage, designs and
  reviews, and your plan use from the start probe. Without a Max tier the tier line
  says `so all sessions use Opus.`; without a tier it says `Plan tier: unknown`. When
  Ctrl+X works (see NOTES), the last start line says so:
  `Ctrl+X stops the run after the current session. Ctrl+C stops it at once.`
- **Ctrl+X:** while session N runs, one line comes at once:
  `Ctrl+X: the run will stop after session N. Ctrl+C stops it now.` The run then stops
  with `Run stopped: you pressed Ctrl+X.` and the next step under it.
- **Session start:** what the session does, its model, its effort and time limit. A triage then
  shows the full text of its entries (at most 10, the earliest phase first), and a design
  the full text of its entry. A build shows only how many items are open.
- **During a session:** first its session id, for example `Session 4 id: ba74678d-...`.
  Its transcript is `~/.claude/projects/<project folder>/<session id>.jsonl`. A resumed
  part prints the line again only for a new id. Then short lines that the session
  writes when it finishes a piece of work, and a warning when your plan limit is close.
- **Roles:** only in a project with a roles list, `docs/business/roles.md`. A design
  session writes one line per role that looked at its design. After the role stands the
  result: `changed`, `waits` or `no change`. For example
  `Role /ciso changed: the login page, the reset link must expire`. When no role fits,
  the line is `Roles: none fits.` These lines come at the end of the design session,
  directly before its outcome.
- **The review:** when a design session pauses for its review, one line says
  so, with its model, for example `Session 2 starts its review on Fable at effort high.` If the session starts
  its Skeptic helper before the pause, one warning says that the review ran at the lower
  effort, for example `Warning: session 2 started its review without the pause, at
  effort high.` The session goes on.
- **Session end:** how long it took, how it ended, and your plan use now. A failure
  says why, for example `it failed with an error: <the first 200 characters>`. Under
  it stand the session's item lines, as in "What the run did"; a session that changed
  nothing has none.
- **Run end:** why the run stopped; after a cap, the next step; after steps 5–7, the line about
  `/brainstorming`; the totals; Jev's cost; the count of the roles; what the run did; the `git log` command that
  shows all its commits; where the report is saved; and, as the last lines, what waits
  for you.
- **Count of the roles:** how often roles looked at the designs of this run, and what
  their answers did. It stands only with a roles list and at least one finished design:
  `Roles in 5 of 14 designs: /ciso 4, /lawyer 1, /ops 1. Answers: 3 changed the design, 1 made it wait, 2 changed nothing. No role fit 8 designs. 1 design wrote no roles line.`
  A design that wrote no roles line did not follow the rule, or wrote its line in a
  wrong form.
- **Waits for you:** only what you must act on, at the very end, so you need not scroll up:

  ```
  Waits for you:
  - Session 4: Do you approve the crosses, ticks and glow?
    claude --resume d4d450a7-0655-4cf8-b8f7-0097315bfe16
  - Draft: The cost log has no run identifier.
    /brainstorming
  2 items wait until you say so. No session asks about them.
  ```

  A build that waits gives its question and the command that resumes it. The question is
  the build's `Asks:` line; with none, the last line of its reply above `AWAITING USER
  DECISION`, cut to 200 characters. With no session id the line under it says `its session
  id is unknown`. A draft gives its first sentence, and its full text stays in `TODO.md`.
  The last line counts the `[phase 999]` items. With nothing to list, the last line is
  `Nothing waits for you.` A failed or cut session is not listed: it keeps its "To go on by
  hand" line. A build is not listed either when design sessions of the run decided every
  `[design]` entry that it added. Its reply stays in the report file, and the last such
  session prints `Session 8 no longer waits: session 31 decided what it handed over.`
  Of the builds that found nothing to do (they made no commit), only the latest is listed.
  A line under it names the others: `Sessions 13 and 28 also found nothing to do. Their
  replies are in the report.`
- **Full replies:** the report file holds the full reply of each build that waits, in a
  part above "What the run did". The console does not show this part.
- **What the run did:** under each session's end, again, its closed, new, changed and removed
  items by title. A title is the bold text at the start of an item, with its decision
  numbers, or else its first sentence. Under a closed item stands the build's `Done:`
  line, which says what now works differently. New decisions and new entries follow in
  full. Removed item: the item left `## Now` without being closed; a renamed item shows
  as removed and new.

**Units** are a weighted count of tokens: input 1, cache read 0.1, cache write 2,
output 5. They show how much of your plan the run used. Helpers count too, so totals
from before 2026-12-20 are about 7% lower.

**Jev's cost** shows only when Jev ran: `Jev on OpenRouter: $0.04 for 6 checks.` This
is real money on your OpenRouter account. One check costs about $0.00002, so the line
usually says `less than $0.01`. If OpenRouter gives no number, the line counts the
checks only. Claude sessions show no dollars, because your plan covers them.

## WATCH A RUN

There are two ways to see live what the running session does. Both show the same screen,
and both use no tokens.

**One terminal:** start the loop with `--watch`.

`python ~/.claude/skills/brainstorming/auto_loop.py --watch`

The loop's own terminal shows the screen. Ctrl+C stops the run here, as always. If the
viewer fails, the run says so in one line and goes on with plain lines. Its limits:

- In the classic Windows console, a text selection with the mouse holds the loop until the
  selection ends. The session itself goes on. Windows Terminal does not have this problem.
- The short form is `-w`. `--w` alone is not clear, because `--week-line` starts the same
  way.
- Between two sessions the bottom line can stand still for some seconds.

**Two terminals:** use this for a run that already goes on, or for one that has ended.

`python ~/.claude/skills/brainstorming/watch_loop.py [project]`

Run it in a second terminal, in the project's folder or with the project's name. It only
reads files. Ctrl+C closes the viewer, never the loop.

Three levels:

1. **The run:** the report's start and end lines, with no bar.
2. **A session:** a header line, then a bar in the session's colour before each line.
3. **Inside a session:** the report's sentences stand at the bar. The worker's text is moved
   in, and its tool calls are moved in further.

The marks:

- `FAILED` (red): a tool call failed. The start of its error follows.
- `COMMIT` (green): the session made a commit.
- `WAITS FOR YOU` (yellow): the worker needs your answer. Warnings are yellow too.
- `RUN ENDED`: the run ended in the normal way.
- `LOOP PROCESS IS GONE` (red): the loop died without its end line.

The last two marks come only in a second terminal, not with `--watch`.

The line at the bottom shows the session, its time, how long nothing new came (`quiet`)
and the plan use. `likely:` is a guess: the first open item of `TODO.md`. `still running:`
names a command that has run for more than 2 minutes. Without a terminal there are no
colours and no bottom line; `still running:` then comes as a normal line every 5 minutes.

Two limits of the second terminal. In both cases a growing `quiet` time is the only sign of a dead loop:

- The report of an older loop has no process id, so the viewer cannot see that it died.
- Windows can give the id of a dead loop to another Python program. Then the viewer takes
  that program for the loop.

## MANUAL SESSIONS DURING A RUN

While a run goes on, a hook holds your other Claude sessions off the project. You install
it once: `README.md`, "Install". The run touches the lock file every 10 seconds, also
while it waits for a plan limit.

- **Refused:** the file tools inside the project, and git commands that change the repo,
  such as `git add`, `git commit` and `git push`. The session tells you that the loop runs.
- **Passes:** reading, tests, scripts, files outside the project, and `git status`, `log`,
  `diff`, `show`, `blame`, `grep`, `ls-files` and `rev-parse`.
- **To write anyway:** stop the loop with Ctrl+X or Ctrl+C. Writes work again when the run
  ends. After a killed loop they work again within 30 seconds.

The limits:

- Other shell writes pass: `echo > file`, a script that commits, a git alias, `gh`.
- The hook looks at the folder where the session started. A session from another project
  can still write here by a full path or `git -C`. A session started here is also refused
  `git -C ../other commit`.
- A session that is in the middle of an edit when the loop starts leaves its half-done
  files in the project.
- File tools of MCP servers are not checked.
- For up to 10 seconds after the computer wakes from sleep, the hook lets writes pass.
- A rare reading command, such as `git shortlog`, is refused.
- With no folder `.git` in the project (a worktree or a submodule has a file), the run
  makes no lock and says so at its start.
- It is tested on Windows only.

Design: [loop-lock](epics/loop-lock.md).

## FILES

`~/.claude/auto-loop-reports/<project>-<YYYYMMDD-HHMM>.txt`
: The report of a run: every line it printed. A second run in the same minute adds
  `-2`, `-3` and so on. Each line is written at once, so the file keeps what was
  printed even when the window is closed. Its start lines end with `Process id: <N>.`,
  which the console does not show; the viewer uses it.

`~/.claude/auto-loop-reports/<project>-<YYYYMMDD-HHMM>.jev`
: Jev's log during a run: one line per check. The run reads it for Jev's cost and
  deletes it at the end.

`.git/auto-loop.lock`
: The lock of a run, an empty file. The run deletes it at its end.

`TODO.md`, `PLAN.md`, `docs/epics/`, `docs/epics/decision-log.md`
: What the sessions read and write in the project.

`.mcp.json`
: Read before each session and each resume. Sessions may call every tool of each server in it.

## ENVIRONMENT

`OPENROUTER_API_KEY`
: Your OpenRouter key, for Jev. Required. Build sessions do not get it, so a project
  cannot spend from it.

`AUTO_LOOP_WORKER`
: The run sets it for its own sessions, so that the hook lets them work. Do not set it
  yourself.

## EXIT STATUS

| Code | Meaning |
|---|---|
| `0` | The run ended by its rules: the session cap, nothing left, a plan limit; or you pressed Ctrl+X. |
| `1` | A session failed, left files behind or made no progress; or you pressed Ctrl+C. |
| `2` | A start check failed. No session started. This includes no plan numbers without a `SESSIONS` cap. |

## EXAMPLES

Run with the defaults: wait for 5-hour resets, use the whole week.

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

Stay near the run and answer the builds that wait, while the cache still holds them.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --ask
```

A cheaper run on a plan without Max: design reviews at effort `high`, not `xhigh`.

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" --r-effort high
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
- Press Ctrl+X to stop a run cleanly: the session in progress ends as usual, and no new
  one starts. Its limits (D160):
  - It works only on Windows, with the console as standard input. Otherwise the start
    line about it does not print.
  - You cannot take it back, and a second press does nothing. Ctrl+C still works after it.
  - While `--ask` waits for your answer, the run reads no Ctrl+X: the key is part of the
    answer. A Ctrl+X from before the question still holds.
  - If the key line does not come, your terminal kept the key for itself.
- The run never pushes to a remote. Each session commits its own work.
- Every session counts toward your plan limits, like a session you run by hand.

## SEE ALSO

[auto-loop](epics/auto-loop.md), [auto-loop-unattended](epics/auto-loop-unattended.md),
[loop-order](epics/loop-order.md), [loop-lock](epics/loop-lock.md), [soft-stop](epics/soft-stop.md),
[auto-triage](epics/auto-triage.md), `skills/brainstorming/auto-triage.md`,
`skills/brainstorming/auto-design.md`.
