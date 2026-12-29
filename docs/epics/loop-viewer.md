# A live viewer for the loop: `watch_loop.py`

Status: decided by the owner, 2026-12-29. Reviewed the same day: REVISE, all points
are built in (D207). Decisions: D202 to D207.

Status: decided by the model, 2026-12-29. This holds for D208 only: the 75-line rule in
"A blind viewer says so". Reviewed: REVISE, the accepted points are built in.

Status: decided by the owner, 2026-12-29. This holds for the section "Inside the loop:
`--watch`" (D222, D223). Reviewed the same day: REVISE, the accepted points are built in
(D224).

## The problem

`skills/brainstorming/auto_loop.py` prints a session's start, its end and its
`PROGRESS:` lines. Between them the owner sees nothing, for up to 20 minutes. A long
command and a crash look the same. Today a Claude session watches the run and explains
it. That costs tokens.

## What is built

`skills/brainstorming/watch_loop.py`: a read-only script for a second terminal. It
shows, live and in plain words, what the running session does. It uses no model and no
tokens.

It is a separate script (D202). It can start before, during or after a run. Closing it
does not touch the loop. A bug in it cannot stop a run. Since D222 the loop can also
show the same screen itself, in its own terminal: see "Inside the loop: `--watch`".

Not built:

- No control of the loop: no stop, no answer, no pause.
- No summary and no history browser. The report file is the history.
- No saved state. A restart shows the current session again from its start.
- No quiet mode and no detail levels (D203).
- No view of a helper's own work (D204).

## Measured, 2026-12-29

Three build sessions of the GTB run `GTB-20261228-2335`, read by a script:

| | Session 2 | Session 3 | Session 4, still running |
|---|---|---|---|
| Transcript size | 0.7 MB, 151 lines | 3.6 MB, 205 lines | 6.6 MB, 150 lines |
| Tool calls | 15 | 20 | 18 |
| Worker texts | 6, 2,099 characters | 8, 2,483 characters | 3, 290 characters |
| Shell calls without a description | 11 of 11 | 0 of 17 | 0 of 10 |
| Failed tool calls | 0 | 0 | 1 |
| Longest silence | 600 s, one command | 514 s, one command | 600 s, one command |
| Tool calls copied without a timestamp | 9 | 10 | 12 |
| Lines that are no JSON | 0 | 0 | 0 |

- A session prints about 30 to 50 lines in the viewer. So one detail level is enough.
- The copies without a timestamp stand in lines of other types, such as
  `api-request-blob`. Only lines of the types `assistant` and `user` carry the real
  calls, and all of them have a timestamp.
- The transcript holds no plan-use numbers. Only the loop's own stream has them.
- None of the three sessions used a helper. A helper writes its own file:
  `<session id>/subagents/agent-<id>.jsonl`, beside the transcript.
- Every transcript line with a `cwd` names the project folder.

## The two sources

1. **The report**: `~/.claude/auto-loop-reports/<project>-<YYYYMMDD-HHMM>.txt`, or the
   same name with `-2`, `-3`. A line is `HH:MM |  text`. A long sentence goes on in
   lines that start with `      |  `.
2. **The transcript** of the session that runs:
   `~/.claude/projects/<any folder>/<session id>.jsonl`. The viewer finds it by the id
   alone, with a search over the folders. It needs no rule for the folder's name.

Both files are read the same way: from a kept byte position, only whole lines. A last
line without its line end stays for the next read. Text is decoded as UTF-8, and a bad
byte becomes a replacement mark.

**A report sentence** is a line with a time and the continuation lines after it. The
loop writes each line with its own write, so the viewer can read between two of them.
A sentence is complete when the next line with a time comes, or when one read a second
later brings no new line. Only a complete sentence is printed. The viewer wraps it
again for its own width.

**The order.** Each second the viewer reads the transcript first, then the report. When
a report sentence ends a session or replaces its id, the viewer reads the old
transcript one last time before it lets it go. So a session's last text is never lost.
The tool calls that still wait for a result are dropped then.

### What the viewer takes from report sentences

The text of a sentence is what follows `HH:MM |  `. Each rule matches at the start of
the text.

| Text starts with | What it gives |
|---|---|
| `Process id: <N>.` | the loop's process, see "The loop's one change" |
| `Session <N> started: <step> of ` | the session's number and its step: `build`, `triage` or `design` |
| `Entry: ` | the entry of a design session |
| `Session <N> id: <id>` | the transcript to follow; a later id of the same session replaces it |
| `Session <N> finished after `, `Session <N> was cut `, `Session <N> stopped by Ctrl+C` | the session's part is over |
| `Session <N> goes on ` | the session runs again, after a reset or an answer. The loop prints its id only when it changed, so the viewer reads on in the same transcript |
| `Run stopped: ` | no session runs any more |
| `The report is saved in `, `The report could not be saved in ` | the report's end line: the run ended in the normal way |

The plan use is the text between `Plan used: ` or `Plan used now: ` and the next full
stop, anywhere in a sentence. It is kept with the sentence's time.

Every report sentence is printed, whether the viewer knows it or not.

### What the viewer takes from transcript lines

A line counts only when all of these hold: it is a JSON object; its `type` is
`assistant` or `user`; it has a `timestamp`; `isSidechain` is not true; its
`message.content` is a list. Every other line is skipped. A block inside the list that
has an unknown type, or lacks a field, is skipped the same way. No line can make the
viewer stop.

- A `text` block of an `assistant` line is the worker's text.
- A `tool_use` block is a tool call. The viewer keeps its id, tool, label and time
  until the result comes.
- A `tool_result` block ends the call with its `tool_use_id`. With `is_error` true the
  call failed. Its `content` is a text, or a list of blocks; of a list, the `text`
  values are joined.

Timestamps are in UTC. The viewer shows local time, as `HH:MM:SS`.

**A blind viewer says so.** A format change must not look like a quiet session:

- No transcript file 60 seconds after its id sentence: the viewer prints, once per
  session, that it finds no transcript for this id and shows only the report.
- The first 75 whole lines of a session's transcript are there and none of them
  counted: the viewer prints, once per session, that it understands no line of the
  transcript and that Claude Code may have changed its format. The lines are counted
  from the start of the transcript file, over all reads. One line that counts ends the
  rule for this transcript: a later run of lines that do not count never warns. A new
  id sentence names a new file, and the count starts again there.

**Why 75, and not 20 (D208).** The first rule said 20 lines (D207, point 1). It gave
false alarms. Measured 2026-12-29 on the 638 loop sessions whose transcript is still
there:

- Claude Code writes up to 37 lines before the first line that counts. The median is 26.
- In 363 sessions this start has 20 lines or more. In 222 of them the first counted
  line comes more than 1 second after line 20, at most 4.5 seconds. A viewer that looks
  once a second warns falsely there.
- All 638 transcripts have a line that counts.

75 is twice the largest start that was measured, rounded up. The rule stays one
number, `BLIND_LINES` in `watch_loop.py`. Its tests need no clock.

What it costs: after a real format change the warning comes later. Measured 2026-12-29
on all 833 transcripts of this machine: the median has 157 lines, and 133 of them (16%)
have fewer than 75. So the warning comes near the middle of a usual session, not at its
start. That can be many minutes into the session. A session with fewer than 75 lines
never warns. A format change holds for every session of a run, so the first session
with 75 lines says it.

Accepted limits:

- The 37 lines were measured on one machine, with its hooks and the Claude Code
  versions of that time. A start that grows past 75 lines brings the false alarm back.
  Then the number is raised; that is a finding for `## Discovered`.
- The number 75 stands between two soft bounds: 37 measured at the start, and 16% of
  the sessions that are shorter than 75 lines.

Not picked:

- A time rule: 20 lines, and still none counted 60 seconds later. The model's first
  thinking block can take longer than any fixed time. The tests would need a clock.
- 100 lines. 25% of the 833 transcripts are shorter than that and would never warn.
- Counting only lines of the types `assistant` and `user`. A format change may rename
  the type, and then the rule would never warn.
- No warning at all. A format change would look like a quiet session.

## What it prints

### The three levels

```
17:35     Run started in GTB. It runs until the weekly limit reaches 100% …
━━ Session 4 · build ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
│ 00:17     Session 4 started: build of 14 open items. Opus, effort medium …
│ 00:17:42      Skill   autonomous-development
│ 00:18:03      Read    TODO.md
│ 00:18:40    I start item 1.8. First I read the tests of the car model.
│ 00:19:02      Bash    Run the replay tests
│ 00:21:10      FAILED  Bash  Run the replay tests: AssertionError: 3 != 4 …
│ 00:25:31      COMMIT  1.8 The bot steals a car
│ 00:37     Session 4 finished after 20 minutes: 1 item closed. Plan used: …
```

1. **The run.** Report sentences outside a session have no bar: the start lines and
   the end of the run.
2. **A session.** A header line opens it, as wide as the terminal, with the session's
   number and step. Every line of the session starts with a bar. A session's block
   starts at `Session <N> started` and ends before the next `Session <M> started` with
   another number, or before `Run stopped:`. So the changes that a session's end lists
   stand inside its block.
3. **Inside a session.** A report sentence stands at the bar. The worker's text is
   moved in by 2 columns. A tool call is moved in by 4 columns. A text of several rows
   keeps its indent in every row.

The time column is 8 characters wide: `HH:MM` of a report sentence is filled with
spaces, so all texts start in one column.

### The lines

- **Report sentences**, in full.
- **The worker's text**, in full, wrapped to the terminal's width. Lines that start
  with `PROGRESS:` are left out: the report shows them.
- **One line per tool call**: the time, the tool, a label. The label is the first of
  these that the call has: `description`, `file_path`, `pattern`, `skill`, `command`,
  `prompt`, then the first text value of its input. A path inside the project folder is
  shown from that folder. Line breaks become spaces. The line is cut to one row.
- **`FAILED`**: a call whose result has `is_error` true. The tool, its label, and the
  first 200 characters of the error.
- **`COMMIT`**: a shell call whose command holds `git commit`, whose result is no
  error, and whose result has a line `[<branch> <hash>] <subject>`. The viewer shows
  the subject. Without such a line there is no `COMMIT`. A failed commit prints
  `FAILED` only.
- **`WAITS FOR YOU`**: after a worker text whose last line that is not empty holds
  `AWAITING USER DECISION`.
- **A helper** (the tool `Agent`) is a normal tool line. Nothing more is shown of it
  (D204).
- **`RUN ENDED`**: see "How a run ends".
- **`LOOP PROCESS IS GONE`**: see "How a run ends".

**A report mark.** A report sentence is a warning when its text starts with
`Warning:`, `Run stopped:` or `Waits for you:`, or fits `Session <N> was cut`,
`Session <N> stopped by Ctrl+C` or `Session <N> asks:`, or is a
`Session <N> finished after …: ` sentence whose part after the colon starts with
`it failed`, `it ran over`, `it ended without`, or another outcome with which the loop
ends a session as failed (the pattern `WARNING` in `watch_loop.py`). The build checks these words against
the `say` calls of `auto_loop.py` with a search, and corrects the list where the loop
says it another way.

### The colours (D206)

The owner's wish, 2026-12-29: sessions and the actions inside them are easy to tell
apart; the levels above do it without colour, and colour is added on top.

| What | Colour | ANSI code |
|---|---|---|
| A session's header, its bar and the status line | the session's colour: bright cyan, bright magenta, bright blue, in turn by the session's number | `96`, `95`, `94` |
| Times | grey | `90` |
| Report sentences | bold | `1` |
| Report sentences that are a warning | bold yellow | `1;93` |
| The worker's text | bright white | `97` |
| A tool that looks: `Read`, `Grep`, `Glob` | the whole line grey | `90` |
| A tool that runs: `Bash`, `PowerShell` | the tool's name bold white | `1;97` |
| A tool that changes files: `Edit`, `Write`, `NotebookEdit` | the tool's name orange | `38;5;208` |
| `Skill` and `Agent` | the tool's name violet | `38;5;141` |
| Any other tool | no colour | |
| `FAILED` and its line | bright red | `91` |
| `COMMIT` and its line | bright green | `92` |
| `WAITS FOR YOU` | bold yellow | `1;93` |
| `RUN ENDED` | bold | `1` |
| `LOOP PROCESS IS GONE` | bold bright red | `1;91` |
| The two "blind viewer" lines | bold yellow | `1;93` |

Red, green and yellow belong to the marks alone. No session and no tool uses them. Two
sessions that follow each other never have the same colour.

Without colours the output reads the same: the levels, the header and the words of the
marks stay. The header is then `== Session 4 · build ==`, and the bar is `|`.

### The status line

One line at the bottom, drawn again every second, in the session's colour:

`Session 4 · build · likely: 1.8 Steal a car · 12 min · quiet 0:40 · plan: 5-hour 1%, week 55% (00:17)`

- **Session and step**: from the report.
- **Item**: for a build, the word `likely:` and the title of the first open item under
  `## Now` in the project's `TODO.md`, read once when the session starts. An open item
  is a line that starts with `- [ ]`. Its title is the bold text at its start, after tags
  such as `[phase 2]`, or else
  its first 40 characters. The project folder is the `cwd` of the transcript. It is a
  guess: the worker picks its item itself. For a design: the first 40 characters of
  its entry. For a triage: nothing.
- **Time in this session**: since the first timestamp of the transcript. Before the
  transcript is there: since the session's start sentence, with its `HH:MM` taken as
  the last such time that is not in the future.
- **Quiet**: the time now, less the newer of these two: the timestamp of the last
  transcript line that counted, and the time of the report file's last change. So it
  is right at once when the viewer starts in the middle of a silence.
- **Plan**: the last plan use of the report, and the time of that sentence.
- **`still running: <label>, N min`**: added when a tool call has had no result for
  more than 2 minutes. It names the newest such call.

Between sessions the line says `between sessions` in place of the session's parts.
Before the first report and after a run's end there is no status line.

**How it is drawn.** The line is cut to the terminal's width less one column, and the
width is read again at every drawing. So it never wraps, and a resize is followed.
Before a normal line is printed, the viewer goes to the row's start and clears the
row; after it, it draws the status line again.

**Where it is not drawn.** At its start the viewer turns on the ANSI codes of the
Windows console with `ctypes` (`SetConsoleMode`, virtual terminal processing). When
the output is no terminal, or this call fails, there are no colours and no status
line. Then `still running: <label>, N min` is printed as a normal line: when the call passes
2 minutes, then every 5 minutes.

## How it starts

`python ~/.claude/skills/brainstorming/watch_loop.py [project]`

The project is the name of the current folder, or the argument. The viewer takes the
project's newest report, by the stamp in its name, then by its number. A name must fit
`<project>-<8 digits>-<4 digits>` with an optional `-<number>`, so `GTB` never takes a
report of `GTB-tools`.

- **The run is live.** The viewer prints the report from the last
  `Session <N> started` sentence, or the whole report when no session started yet.
  Then it prints that session's transcript from its start. Then it follows both files.
  One limit: after such a start, the session's progress sentences stand above the tool
  calls that led to them. From then on the order is right to a second.
- **The run has ended.** The viewer prints the report from the last
  `Session <N> started` sentence to its end, without the transcript. Then the end
  line, see "How a run ends". Then it waits for the next run.
- **No report yet.** It says that it waits for a run of this project.

While it waits or follows, it looks once a second for a newer report of the project.
When one comes, it says `New run` and follows that one. Ctrl+C closes the viewer with
one line and exit code 0.

## How a run ends

- **The normal end is read from the report alone.** The report has its end line, and no
  new line came for 5 seconds: the viewer prints `RUN ENDED`, with the date and time
  of the report's last change. So an old run never looks live. The process is not
  asked.
- **The death is read from the process.** The report has no end line, and two process
  checks in a row say that the process is not there. The viewer reads the report one
  more time. Still no end line: it prints `LOOP PROCESS IS GONE`, says that the run
  died, and names the report file.
- A process check that fails, takes more than 10 seconds or prints nothing counts as
  "unknown". It never counts as "not there".

After either end the viewer waits for the next run.

## The loop's one change (D205)

The loop writes one sentence into its report, not on the console, as the last of its
start lines (`start_lines` in `auto_loop.py`):

`Process id: 1234.`

The viewer asks Windows with `tasklist /FI "PID eq 1234" /FO CSV /NH`, every 15
seconds. The process is there when a row has this id and its name starts with
`python`. On another system it uses `os.kill(pid, 0)`.

Two limits, both accepted:

- A report of an older loop has no such sentence. Then the viewer cannot see a death.
  The status line shows the quiet time, and no more.
- Windows can give the id of a dead loop to another Python program. Then the viewer
  never says that the process is gone. The quiet time grows, and that is the sign.

## Inside the loop: `--watch` (D222, D223)

The owner's wish, 2026-12-29: one terminal, not two. `auto_loop.py` gets the option
`--watch`, short `-w`. With it the loop's own terminal shows the viewer's screen. It
supersedes one part of D202: a viewer inside the loop was rejected there.

`python ~/.claude/skills/brainstorming/auto_loop.py 5 --watch`

Without the option nothing changes: the loop does not load `watch_loop.py`. The
separate script stays, for a run that is already going and for a run that has ended.

### What the owner sees

The same screen as `watch_loop.py`: headers, bars, tool lines, the marks, the colours
and the status line. Three differences:

- The loop's plain lines are not printed a second time. The viewer shows every report
  sentence. So the sentences that the plain console leaves out are on the screen too:
  `Process id`, `You answered` and the full replies at the run's end.
- No `RUN ENDED` and no `LOOP PROCESS IS GONE`. The loop is the process. Its last
  sentences end the screen.
- A report sentence is shown at once, not after one quiet read.

### How it works

The viewer runs inside the loop's process (D222). The loop calls it; it has no thread
and no process of its own.

1. `main` makes the report file, as today. With `--watch` it then sets standard output
   to UTF-8 with replacement, loads `watch_loop.py`, and makes one `Viewer` for this one
   report file. With a terminal that takes ANSI codes the viewer gets a `Screen`;
   without one it prints its lines without colours and without a status line.
   The order: the report file, then the viewer, then `loop`. The loop says nothing
   before its report file is there (`probe` and `choose` hold no `say`; checked
   2026-12-29). So no start line is printed twice, and none is lost.
2. The viewer follows the report it was given. It does not look for a newer report of
   the project (`Viewer` takes an optional report path).
3. The loop already wakes once per `POLL_SECONDS` at two places, where it checks
   Ctrl+X: the read loop of a session, and `sleep_until`. At both it also calls the
   viewer's `tick`.
4. `say` writes a sentence's lines into the report, as today. With a viewer it prints
   nothing itself. After the last line it calls the viewer's `show`: one look at the
   transcript, then at the report, and the newest sentence is printed without the quiet
   read. The loop wrote it whole.
5. Before `read_answer` of `--ask`, the loop clears the status line. No call of the
   viewer comes during the answer, so nothing is drawn on the row where the owner
   types: `read_answer` waits with its own sleep and calls no tick (checked
   2026-12-29). The status line comes back with the next call.
6. At every end of the run the status line is cleared: in the `finally` of `main`, so
   after an error and after Ctrl+C too.
7. The viewer's process check is a stand-in that always says "there". No `tasklist`
   call is made.

### When the viewer fails

Every call of the viewer stands in one guard, the load in `main` too. On any
`Exception` the loop:

1. drops the viewer for the rest of the run;
2. clears the status line, guarded too;
3. says `Warning: the viewer failed: <error>. The run goes on with plain lines.`;
4. prints every later sentence plainly. The sentence on which the viewer failed is
   printed plainly too, and it stands above the warning, on the console as in the
   report. It may be on the screen twice, when the viewer failed after it printed it.
   It is never lost.

`KeyboardInterrupt` is no `Exception`: Ctrl+C goes through as today. No code of the
`Viewer` class catches it (checked 2026-12-29).

**The report stops.** The viewer reads the report, so without it the screen would
stand still and no error would come. When the report file cannot be made, there is no
viewer. When a write to it fails in the middle of a run (`unsaved`), the loop drops the
viewer in the same way. Both times it says so in one line and prints plain lines.

After a failure the console is not quite as without the option: standard output stays
UTF-8 with replacement, and the console keeps its ANSI mode. Plain lines print the same
with both.

Accepted limits:

- The guard catches an error, not a hang. A call of the viewer that never returns
  would hold the run. The viewer reads files and matches text patterns; a read of a
  6 MB transcript takes about a second and holds the loop's clock check that long.
- **A text selection can hold the run.** In the classic Windows console a mouse
  selection blocks every write to it. Without the option the loop writes a few lines
  per session; with it, the status line every second. So the loop stands still within
  a second, until the selection ends. The session itself goes on, and its stream is
  still read; the time cut of a session and Ctrl+X come late. Windows Terminal does
  not block. With two terminals a selection in the viewer never touches the loop.
- Between two sessions the status line can stand still for some seconds: the loop
  calls the viewer only in a session and in a wait for a reset, not during its own
  work, such as the check of the limits.
- `--w` alone is no longer clear, since `--week-line` starts the same way. `-w` and
  `--watch` work.

### Cost

- Tokens per use: 0. Tokens per session: 0. No session loads any new text.
- `auto_loop.py` grows by about 60 lines, about 900 tokens of its about 22,000 (an
  estimate; the first one said 35 lines, and the review called it too low).
  `watch_loop.py` grows by about 10 lines.

### Not picked

- The viewer as a child process in the same terminal. Its status line is drawn every
  second on the row where the owner types an `--ask` answer; a viewer that died leaves
  a silent terminal; Ctrl+C reaches both.
- The loop's own stream as the viewer's source, in place of the transcript file. The
  viewer would need a second reader for it. More code in both files, and the screen is
  the same.
- The option on by default. The owner asked for an option.
- The names `--verbose` / `-v` (it promises more log lines, and the screen is another
  one) and `--live` / `-l`.

## Errors and edge cases

- A file that cannot be opened or read is tried again at the next read.
- The transcript appears some seconds after its id sentence. Until then the viewer
  waits; after 60 seconds it says so.
- At its start the viewer sets its output to UTF-8 with replacement, so no character
  stops it.
- A transcript line can be several megabytes. The viewer reads files in binary and
  parses each whole line once. A start in a 6 MB transcript takes about a second.
- Two runs of one project at the same time: the viewer follows the newest.

## Cost

- Tokens per use: 0. Tokens per session: 0. No session loads any new text.
- The loop's file grows by about 2 lines.
- The viewer reads a few megabytes per session from disk, once.

## Testing

`skills/brainstorming/test_watch_loop.py`, run as `python test_watch_loop.py`, with
`unittest` and no network, like `test_auto_loop.py`. The tests build a report and a
transcript in a temporary folder and call the viewer's functions on them. The clock,
the terminal's width and the process check are stand-ins.

1. A half-written last line is not read; after its end comes, it is read once.
2. Report sentences: continuation lines are joined; a sentence whose continuation
   comes in a later read is printed once and whole; the newest sentence is printed
   after one quiet read.
3. Report facts: a session's number, step, id, a replaced id, its end, the plan use,
   the process id, the end line; an unknown sentence is printed as it is.
4. Report names: `GTB` does not take `GTB-tools-…`; the newest stamp wins, then the
   number.
5. Transcript: a copy without a timestamp, a sidechain line, a line of another type, a
   line that is no JSON and a block without its fields print nothing and raise nothing.
6. Tool line: each label source; a shell call without a description shows the start of
   its command on one row; a path inside the project is shown from its folder; UTC
   becomes local time.
7. `FAILED` with a result as text and as a list; `COMMIT` with its subject; no
   `COMMIT` for `git commit --dry-run` without the `[branch hash]` line; a failed
   commit prints `FAILED` only; `WAITS FOR YOU` also for `**AWAITING USER DECISION**`.
8. `PROGRESS:` lines are left out of the worker's text.
9. The order: a session's last text and its end sentence that come in the same second
   are both printed, the text first; open tool calls are dropped at the session's end.
10. The blind viewer: no transcript after 60 seconds; 75 lines of which none counts,
    and no warning at 74. These tests take the number from `BLIND_LINES`. One test
    pins the measured fact with its own number: 37 lines that do not count, then one
    that counts, then 100 that do not, give no warning. Another writes the 75 lines
    over several reads.
    Each prints once.
11. The levels: the header, the bar and the three indents; a report mark for each kind
    of warning sentence, and none for `No test failed.` or `Two tasks: …`.
12. The colours: each row of the table; two sessions in a row differ; no red, green or
    yellow for a session or a tool.
13. The status line: its parts, `likely:`, its cut to the width less one, the time over
    midnight, the quiet time at a start in the middle of a silence, `still running`
    after 2 minutes, `between sessions`.
14. The run's end: `RUN ENDED` from the report alone, with a living process;
    `LOOP PROCESS IS GONE` only after two checks; an "unknown" check prints nothing; a
    report without a process id.
15. The start: a live run, an ended run, no report, and a newer report that appears.
16. No terminal, and a terminal whose ANSI call fails: no ANSI code in the output, and
    `still running` as a line every 5 minutes.

`test_auto_loop.py` gets one test: the report holds `Process id: <number>.` as the last
start line, and the console does not.

For `--watch`, `test_watch_loop.py` gets:

17. A viewer with a given report follows it, and does not change to a newer report of
    the project.
18. `show` prints the newest sentence without a quiet read, once; a later read does not
    print it again.

And `test_auto_loop.py`, with a stand-in viewer that notes its calls:

- Without `--watch` no viewer is made, and the console is as today.
- With it: `say` prints no line itself and calls `show` once per sentence; the report
  is the same as without the option.
- `tick` is called from a session's read loop and from `sleep_until`.
- The status line is cleared before `read_answer`, and when the run ends.
- A viewer whose `show` raises, and one whose `tick` raises: the run goes on to its
  normal end, the warning is said once, the failed sentence and every later one are on
  the console, and the viewer gets no further call.
  On the console and in the report the failed sentence stands above the warning.
- A viewer that cannot load, a report file that cannot be made, and a report write
  that fails in the middle of a run: plain lines, and one line that says why.
- A run that ends with an error out of `loop`: the status line is cleared.

Two more tests run the real `Viewer` on a real report file of a short stand-in run.
In the first, the session's header and its report sentences are in the output, each
once, the start lines too. In the second, the viewer's output stream raises at a
later sentence: the run ends in the normal way, and the lines after it are plain.

## Proof

1. Both test files pass.
2. The build calls the viewer's functions from a small throw-away script on a real
   ended report of `~/.claude/auto-loop-reports` and on the transcript of one of its
   sessions. No error; at least one tool line, one worker text and one report sentence
   are printed; no "blind viewer" line. The script is not committed.
3. The owner runs the viewer beside one real run and says that it is good. Until then
   the last item stays open.
4. For `--watch`: the owner starts one real run with it, in a Windows console, and says
   that it is good. Unit tests cannot show the status line and the `--ask` row of a
   real console.
