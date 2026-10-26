# A cut session goes on after the reset

Designed 2026-10-26, reviewed the same day (REVISE, D128). Decisions D127–D128 in
[decision-log.md](decision-log.md).

This file changes the 5-hour rules of [auto-loop-unattended](auto-loop-unattended.md),
"Plan limits", for `--until week`. Where they differ, this file wins.

## Why

- `--until week` waits early. Before a session it waits at 90% use, or when the use plus
  the biggest rise of one session would reach 100%. nono-grid, 2026-10-26: the run waited
  at 72%, so up to 28% of the window stayed unused.
- The guess can miss. nono-grid, 2026-10-26, session 2: a build started at 68% with a
  borrowed rise of 3% and used 32% in 26 minutes. The limit cut it. It failed with 14
  files uncommitted, and the run stopped. The next run refuses to start on that tree.
- A session that Claude Code runs by hand does not lose its work at the limit. It waits,
  then sends this prompt to the same session (nono-grid session `79bdd48b`, 2026-10-19):
  "Your claude.ai usage limit has reset. Continue the task you were working on when the
  limit was reached; do not repeat work that is already complete."

## What the owner chose

With `--until week` the run uses each 5-hour window to 100%. A session that the 5-hour
limit cuts waits for the reset and goes on, like a session run by hand. The weekly rules
and `--until 5h` stay as they are.

## Before a session

With `--until week`, the 5-hour window holds the run only when the limit is reached: its
use is 100%, or its `status` is `rejected`. Then the run waits for the reset as before:
until `resetsAt` plus one minute, with the same lines. The 90% line and the headroom no
longer apply to the 5-hour window in this mode. A reached window with no reset time
stops the run, as before.

`--until 5h` keeps every rule of "Plan limits": the 90% line, the headroom and the stop.

The help text of `--until` says: near the 5-hour limit, wait for its reset and go on,
also in the middle of a session (week), or stop before it (5h).

## A cut

**How the run sees it.** A session part ends with an exit code other than 0 or an error
`result`, and during that part a `rate_limit_event` gave the `five_hour` window the
`status` `rejected`. Measured 2026-10-26, nono-grid session 2: the live event came first
("Warning: the 5-hour limit is reached."), then exit code 1 with the result text "You've
hit your session limit · resets 9:50am (America/Los_Angeles)". The result text is not
read: without the event the run has no reset time. The run's own time limit and Ctrl+C
are never a cut.

**What the run does.**

1. It checks whether the session is already done, as at its end: a build with a clean
   tree and a closed item, or a triage with a clean tree and a handled entry. Then the
   session finishes here, with no resume. A design or phase session always goes on: its
   outcome is in its final reply.
2. It prints: `Session 2 was cut by the 5-hour limit. The run waits for its reset at
   19:50. To go on by hand: claude --resume <session id>`. The report keeps the line.
3. It sleeps until `resetsAt` plus one minute, in steps of one minute, as the wait before
   a session does. Then it forgets the 5-hour use.
4. It checks the weekly-like windows, without the headroom: a window at or above the week
   line, or `rejected`, stops the run. The session counts as failed. The stop line names
   the session id and `claude --resume <session id>`.
5. It prints: `Session 2 goes on after the reset.`
6. It starts the next part: the same command as the session, with `--resume <session id>`.
   The same effort, settings and environment. The prompt: a build sends its `/goal` line
   again, so its goal is set whether or not the resume kept it. A triage, design or phase
   session sends the prompt of a session run by hand (see "Why").
7. A part that ends normally ends the session. The run then checks it once, as today:
   the exit code, a clean tree, the closed items or the handled entries.

**The session id.** Each part takes the id from its own stream: its `result` event, else
its `init` event. The next part resumes the id of the latest part, so a resume that
starts a new id still goes on from the latest work.

**Limits of a cut.**

- A session may be cut 3 times. A fourth cut fails it, so a cut cannot loop forever.
- A cut whose reset time is not in the future waits 5 minutes instead. It does not count
  toward the 3 cuts. Three such cuts in a row fail the session.
- A cut with no reset time, or no session id, fails the session, as a cut does today.
- A cut in `--until 5h`, or a cut by another window, fails the session as today.
- Ctrl+C during the wait stops the run as Ctrl+C during a session does, with its summary.
  The cut line already named the session id, so the owner can go on by hand.

**Counting.**

- A cut session is one session: one start line, one end line, one entry of the `sessions`
  cap and the report.
- Its time limit counts only the time of its parts, not the wait. Builds have none.
- Its rise of a weekly-like window is its last use minus its first, over all its parts.
  It keeps no 5-hour rise: the window resets in between, and `--until week` does not use
  the 5-hour headroom.
- Its end line adds the cuts: `Session 2 finished after 41 minutes, cut 1 time by the
  5-hour limit: 1 item closed. Plan used: 5-hour 12%, week 41%.` Its minutes are those of
  its parts. The plan use is the use now, in the new window.

## Helpers

No code of its own. A helper that hits the limit gives its main session an error. The
main session's next model call hits the same limit, so the main session is cut, and the
cut path above handles it.

## Assumptions

- Paid extra use (overage) is off. The logs of this account show `overageStatus:
  rejected`. With overage on, a `rejected` status may not end the session; then no cut
  is seen and the session runs on as paid use.
- The use number is fresh: one `rate_limit_event` comes per model call (measured
  2026-10-26). A session that starts at 99.5% and is cut at once costs little.

## Cost

- No extra cost for a session that is not cut.
- Each cut costs one new cache write of the session's context, because the cache is gone
  after the wait. Estimate: about 1.25 units per token of context, so about 250,000 units
  for a context of 200,000 tokens and about 40,000 for 30,000.
- A cut helper's work is lost: the resumed session may send it again from the start.
- A session that is done when it is cut costs nothing more: step 1 ends it.
- Without the resume a cut loses the session's work. nono-grid session 2 cost $3.96 and
  left 17 of 464 tests failing.

## Testing

**The live check, before any code.** Two tiny runs on haiku, in a scratch folder.
Estimate: 40,000–80,000 units in all.

1. `claude -p "Remember the word kiwi. Reply with ok." --model haiku --output-format
   stream-json --verbose`: note its session id.
2. `claude -p --resume <id> "Which word did I ask you to remember?" --model haiku
   --output-format stream-json --verbose`: note its session id and its answer.

It passes when run 2 answers "kiwi". Both a kept id and a new id are fine; the result
goes into this file. If run 2 does not know the word, the resume does not keep the work,
and this design fails: the build stops and hands the question over.

**Result, 2026-10-26: passed.** Run 2 answered "The word was **kiwi**." The resume kept
the id: both runs report `a3a8f2c2-5e98-4285-90a5-b93a1a4f4373`, in the `init` event and
in the `result`. Cost: about 22,600 tokens per run, about 45,000 in all, $0.0043.

**Unit tests,** `test_auto_loop.py`, with fake event streams:

- the check before a session with `--until week`: a start at 95% and at 99%, a wait at
  100% and at `rejected`, a stop with no reset time; `--until 5h` unchanged;
- a cut: the cut line with the session id, the wait, the command of the next part with
  `--resume`, the `/goal` line for a build and the hand-run prompt for the other steps,
  the same effort and environment;
- the session id of each part; a second cut resumes the latest id;
- a cut that is not one: another window, an error without `rejected`, the time limit,
  Ctrl+C, a cut in `--until 5h`;
- a cut session that is done: a build with a closed item, a triage with a handled entry;
  a design session goes on;
- the week line after the wait: the stop, the failed session, the id in the stop line;
- the 3-cut limit; a reset time in the past: the 5-minute wait, not counted, three in a
  row fail; a cut with no reset time and with no session id;
- one end line and one cap entry per cut session; the time limit without the wait; the
  weekly rise over all parts, no 5-hour rise;
- Ctrl+C during the wait of a cut.

No paid test of a real cut: it costs a whole 5-hour window. The first real cut of a
normal run is its live check. Its report lines go into this file.

The manual [auto-loop-manual](../auto-loop-manual.md) gets the new `--until week` rule
and how to go on by hand after a stop.
