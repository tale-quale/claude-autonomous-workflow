# Ctrl+X stops the run after the current session

Designed 2026-12-19. Decisions D158–D160 in [decision-log.md](decision-log.md).

This file adds a stop rule and a key to the loop of [auto-loop](auto-loop.md) and
[auto-loop-unattended](auto-loop-unattended.md). Where they differ, this file wins.
Ctrl+C keeps every rule it has there.

## Why

- Ctrl+C is the only way to end a run by hand. It kills the running session, so the
  session's work is lost or left half done.
- 5 of the last 17 real runs ended by Ctrl+C ([loop-order](loop-order.md)).
- The owner wants to end a run cleanly: the current session finishes, and no new one
  starts.

## What the owner chose

- **Ctrl+X** asks for the stop. Ctrl+C stays as it is (D158).
- Ctrl+X never changes how a session ends. A session that the 5-hour limit cuts still
  waits for the reset and goes on; the run stops after it (D159).

## The rules

1. **The key is on** when the script runs on Windows and its standard input is a
   console. Otherwise it is off: no key check, and no line about the key.
2. **A session is running** from its start line to its end line. This holds all its
   parts: its review, its resume after a cut and the wait before it, its `--ask`
   question and the part after the answer.
3. **Ctrl+X while a session runs:** the run prints the line of "Lines" at once, and it
   remembers the request. The session goes on and ends by its usual rules. Then the run
   stops.
4. **Ctrl+X while no session runs** — before session 1, in the wait for a reset between
   two sessions, in the script's own work between two sessions: the run stops at once.
   A wait ends at once, without its "is reset" line.
5. **The stop:** exit code `0`, the reason `you pressed Ctrl+X`, and under it the line
   of the next step, as the session cap gives it (`Run.next_step`). The summary follows
   as after any stop.
6. **Other rules win.** `Run.sessions` checks the request as the first thing of each
   pass. So a failed session, no progress and the session cap give their own reason and
   exit code, as today. When nothing is left, Ctrl+X still gives the reason, and the
   next-step line says that nothing is left.
7. **One request.** A second press, or a held key, prints nothing and changes nothing.
   There is no way to take the request back; the owner starts a new run.
8. **Ctrl+C after Ctrl+X** works as Ctrl+C does today.
9. **The `--ask` question.** The run checks no key while `read_answer` runs: a check
   would take keys from the answer. A request from before the question stays; the
   question is still asked. Ctrl+X typed into the answer is part of the answer's text.

## Lines

All three go through `Run.say`, so the report file holds them too.

- The last start line, only when the key is on:
  `Ctrl+X stops the run after the current session. Ctrl+C stops it at once.`
- At the key, while session N runs:
  `Ctrl+X: the run will stop after session N. Ctrl+C stops it now.`
- The stop line: `Run stopped: you pressed Ctrl+X.`

## The code

All in `skills/brainstorming/auto_loop.py`.

- `stop_key()`, a module function that the tests replace, like `read_answer`. It reads
  and drops every key that waits in the console, with `msvcrt.kbhit` and
  `msvcrt.getwch`. It returns whether one of them was Ctrl+X, the character `\x18`. A
  special key gives two codes; both are dropped. Dropping keys loses nothing:
  `forget_typed` drops them today before a question.
- The run calls `stop_key()` only when the key is on, and no more after a request.
- Where the run checks the key:
  - `start_session` gets one more optional argument, `tick`, and calls it at each pass
    of its read loop, so at least once per `POLL_SECONDS`. `Run.session` passes it.
  - `Run.sleep_until` sleeps in steps of `POLL_SECONDS`, not of one minute, and checks
    the key at each step. Both waits use it: the wait between sessions (rule 4) and the
    wait of a cut (rule 3).
  - `Run.sessions`, first in each pass (rules 4 and 6).
- No new option. The module's list of designs names this file.

## Edge cases

- **Before session 1.** A key pressed during the start probe waits in the console. The
  first pass of `Run.sessions` finds it: no session starts, and the summary says so.
- **Pressed, then cut.** The cut line prints, the wait runs to the reset, and the
  session goes on. The owner who does not want the wait presses Ctrl+C; the cut line
  already names the command to go on by hand.
- **Pressed in the wait of a cut.** The line prints, and the wait goes on.
- **Pressed, and the build waits for the owner.** With `--ask`, the question comes. With
  an answer the session goes on, and the run stops after it. With no answer, and
  without `--ask`, the session ends as waiting, and the run stops.
- **A terminal that keeps Ctrl+X for itself**, or a tool of the session that reads the
  console: the key does not reach the script, and no line prints. The missing line
  tells the owner that the request did not arrive.

## Cost

No model tokens: no session reads or writes anything new. One more start line in the
console and the report. One key check per second.

## Testing

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-ins. No headless
run. The tests replace `stop_key` and set the key on or off themselves.

1. Ctrl+X during session 1, with open work for more sessions: the key line prints once
   and names session 1; session 1 ends as usual; no session 2 starts; the stop line and
   the next-step line; exit code 0; the report holds the three lines.
2. Two presses in one session: one key line.
3. Ctrl+X, and the session fails: the failure's reason and exit code 1.
4. Ctrl+X, and the session is the last that the cap allows: the cap's reason, exit
   code 0.
5. Ctrl+X before session 1: no session starts; the stop line; exit code 0.
6. Ctrl+X in the wait between two sessions: the wait ends at once, with no "is reset"
   line; no session starts; exit code 0.
7. Ctrl+X in the wait of a cut: the key line; the wait runs to its end; the session
   goes on; the run stops after it.
8. Ctrl+X, then the limit cuts the session: the same end as test 7.
9. `--ask`, Ctrl+X during a build that then waits: the question is asked; with an
   answer the session goes on and the run stops after it; with Enter the run stops.
10. The key off: no start line about the key, and `stop_key` is never called.
11. The key on: its start line is the last start line.
12. `stop_key` itself, with stand-ins for `msvcrt.kbhit` and `msvcrt.getwch`, on Windows
    only: no key gives False; `\x18` gives True; other keys give False and are gone; a
    special key's two codes give False and are gone; `\x18` among other keys gives True,
    and all are gone.
13. The real `start_session`, on a short stand-in command, calls `tick` at least once.
14. The old tests of the waits that count the sleeps: changed for the one-second step.

## The owner's check

Unit tests cannot press a key in a real console. The owner checks it in his next real
run, in the window he uses:

1. The start lines end with the Ctrl+X line.
2. He presses Ctrl+X while a session runs. The key line comes within about a second.
3. The session ends as usual, and the run stops with `Run stopped: you pressed Ctrl+X.`

If the key line does not come, the terminal kept the key; that is a finding for
`## Discovered`.

Result, reported by the owner on 2026-12-27: it works.

## Out of scope

- The key on Linux and macOS. It needs another terminal mode for the whole run.
- A way to take the request back.
- An option that turns the key off or changes it.
- A stop file, for a run without a console.
