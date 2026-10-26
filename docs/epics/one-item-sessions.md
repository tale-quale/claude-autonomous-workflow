# One item per build session

Designed 2026-10-26, reviewed the same day (REVISE, D123). Decisions D118–D126 in
[decision-log.md](decision-log.md). The safety stop and `HANDOVER.md` were built, then
removed the same day (D126); see "The safety stop, removed".

This file changes the build step of [auto-loop](auto-loop.md) and
[auto-loop-unattended](auto-loop-unattended.md). Where they differ, this file wins.

## Why

- Every step of a session sends its whole context again. The longer the session, the
  more each new step costs.
- One `/goal` session builds many items today. Its line says "the current outcome", and
  one outcome holds many items. nono-grid, about 2026-10-10: one session closed 14 items
  in 21 commits. Its context grew to 564,000 tokens; it cost 11.0 million units.
- One item can be too big for one session. nono-grid, 2026-10-26, session 2 of a loop
  run: the item "Shaded grids in the pipeline" grew the context to 199,000 tokens in 49
  steps and 26 minutes. It took the 5-hour limit from 68% to 100% and was cut by it, with
  14 files uncommitted and 17 of 464 tests failing.
- Session 2's test runs: all 479 tests passed at 90,000 tokens, before its first change.
  From there to 185,000 it ran no test. Every full run after that failed, with up to 22
  failures.
- The loop could not predict session 2. Its first build of the run borrowed the triage's
  rise of 3%.

Measured from the logs of 21 `/goal` sessions on this machine, 2026-10-26, with the
weights of `auto_loop.py`. The weights are API price ratios; how the plan weighs tokens
is not published, so the results are estimates.

- Session 2: re-sent context was 50% of its weight, new cache text 29%, Claude's own
  output 21%.
- One item per session: about 11% less in all, 33% less for the 14-item session, about
  3% more for the other sessions. Each extra session start costs up to about 100,000
  units.
- A safety stop at the first passing test run after 100,000 tokens would have saved at
  most 1.7–3.8 points more, an upper estimate, and nothing for session 2. It was removed
  (D126).
- A new session restarts at about 22,500 tokens plus its reads.

## The two parts

1. **One item per session** (D118): a `/goal` session builds one item, then stops.
2. **Smaller items** (D119): brainstorming splits big work into small items before any
   build. Each small item closes in its own session.

Part 2 is the fix for sessions like session 2. An item that still turns out too big
makes one long session, as before phase 8.

```
Brainstorming (planning)            /goal (building)
big work → items A, B, C       →    session 1: item A → closed
                                    session 2: item B → closed
                                    session 3: item C → closed
```

## What the owner chose

1. One `/goal` session builds one `## Now` item, then stops.
2. Brainstorming writes items small enough for one session under about 100,000 tokens
   of context.
3. No safety stop, no `HANDOVER.md`, no parts in the loop (D126): they added much
   complexity for a gain that was never measured.

## One item per session (D118)

The `/goal` line in `skills/autonomous-development/SKILL.md` becomes:

```
/goal Follow the autonomous-development skill: build the next open item of
TODO.md ## Now until its acceptance criteria pass and verification is green,
then stop. The goal is equally met when the response ends with the literal
line AWAITING USER DECISION. End with a report of what changed, the evidence,
and any new ## Discovered entries with their phase.
```

- The next open item: earliest phase first, as the skill says today. An item that waits
  for something is skipped.
- After the item is closed and committed, the session reports and stops. It starts no
  second item.
- By hand: when open items are left, the report's last line is "Next: `/clear`, then the
  `/goal` line." The loop starts a new build by itself while open items are left, as
  today.
- Seen in live check run 2, 2026-10-26: session 42801c1a built the rest of the toy's item,
  closed it and stopped.

## Smaller items (D119)

`brainstorming` step 4, the `TODO.md ## Now` bullet, has the rule:

- Each item fits one `/goal` session: about 100,000 tokens of context in all, about
  75,000 for the work after the start. A guide, to be checked against real runs: an item
  changes at most about 3–4 code files of normal size, with their tests. Bigger work
  becomes several items in build order. Each item ends with its tests passing.

The auto triage and the auto design persist "as step 4 says", so they follow the rule
too.

## The safety stop, removed (D126)

Built 2026-10-26 (D120–D122) and removed the same day. What it was:

- `context_line.py`, a `PostToolUse` hook, read the context size from the session log
  after each tool call. Past 100,000 tokens it asked the session to stop where the item's
  own tests pass, write the item's section of `HANDOVER.md` and end with `PART DONE`.
- `auto_loop.py` checked each part, stopped the run at part 5 and warned when the hook
  did not fire. `move_done.py` removed a closed item's section.

Why it went: the owner judged the complexity too high for its gain. The gain was never
measured: at most 1.7–3.8 points over one item per session, an upper estimate, and none
for nono-grid session 2, which had no passing test run after the line.

What the live check showed, kept because it holds for any skill or hook:

- Run 1: with a hook declared in its frontmatter, `autonomous-development` was rejected
  three times in a headless build (`"decision":"reject"`, `"source":"config"`; the loop
  allows only `Bash,PowerShell,Read`). Neither the skill nor its hook loaded. Without the
  hook, the same options load the skill.
- Run 2, hook in `~/.claude/settings.json`: the stop, the handover and the next session
  worked. Its one failure was the loop's own warning. A hook that runs after a tool call
  never sees the context of a session's final reply: session 42801c1a was at 33,171
  tokens at its last tool call and 35,239 at its final reply, with a line of 35,000.

Removed in the build items of D126: the hook and its tests, the hook in
`~/.claude/settings.json`, the part checks, the part 5 stop, the start line about parts
and both warnings in `auto_loop.py`, the `HANDOVER.md` code in `move_done.py`, and every
line about them in the two skill files and `docs/auto-loop-manual.md`.

## Testing

Unit tests, no Claude session: `python skills/brainstorming/test_auto_loop.py` and
`python skills/autonomous-development/test_move_done.py` pass.

Text checks after the removal:

1. `grep -rlE "HANDOVER|PART DONE|context_line|Context line|part 5|hook did not fire"
   skills docs/auto-loop-manual.md` prints nothing.
2. `grep -c "context_line" ~/.claude/settings.json` prints 0.
3. In `skills/autonomous-development/SKILL.md`: `grep -c "One item per session"` prints
   1; ``grep -c 'Next: `/clear`, then the `/goal` line'`` 1.
4. In `skills/brainstorming/SKILL.md`: ``grep -c 'one `/goal` session'`` prints 1;
   `grep -c "75,000 for the work after the start"` 1; `grep -c "3–4 code files"` 1.
5. `goal_line()` of `auto_loop.py` reads the new block from the real file.
   `git ls-files --eol` shows CRLF and LF as before.

No live check: run 2 already showed one item per session.

## Cost

Estimates, except where it says measured.

- Skill text: one item per session and the size rule cost under 0.5% of a median
  session. The removal takes back most of the 819 bytes, about 200 tokens, that the
  stop's text added to `autonomous-development` (measured 2026-10-26).
- No hook: no process start after each tool call, in any session.
- Tiny items: each extra session start costs up to about 100,000 units. The owner
  accepted this (D118).
- The savings: see "Why".

## Risks

1. Brainstorming guesses an item's size wrong. The session then runs long, as before
   phase 8. The safety stop would not have helped a session like nono-grid session 2.
2. The removal misses a reference and breaks a test or the loop. Text check 1 covers it.

## Not in scope

- A session cut by the plan limit still leaves its work uncommitted, and the next run
  refuses to start. Smaller sessions make this rarer. The phase 7 entry in
  `## Discovered` stays.
- Models and effort.
