# One item per build session

Designed 2026-10-26, reviewed the same day (REVISE, D123). Decisions D118–D125 in
[decision-log.md](decision-log.md).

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
  failures. A stop at a clean point would have found none.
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
- A safety stop at the first passing test run after 100,000 tokens, with the split and
  the new start counted: 12.8% less in all with normal reads, 14.9% when the next session
  reads only the named parts; that is 1.7 or 3.8 points more than one item per session.
  An upper estimate: some passing runs in the logs ran only a few tests. Session 2: no
  gain.
- A new session restarts at about 22,500 tokens plus its reads, so a line must stay well
  above that.

## The three parts

1. **One item per session** (D118): a `/goal` session builds one item, then stops.
2. **Smaller items** (D119): brainstorming splits big work into small items before any
   build. Each small item closes in its own session and needs no handover.
3. **The safety stop** (D120–D122): an emergency split while building, for an item that
   turns out bigger than planned. The session stops at a clean point and writes
   `HANDOVER.md`; the next session continues the same item.

Part 2 is the fix for sessions like session 2. Part 3 is the safety net when the
planning is wrong.

```
Brainstorming (planning)            /goal (building)
big work → items A, B, C, D    →    session 1: item A → closed
                                    session 2: item B → closed
                                    session 3: item C → too big!
                                       stops at a clean point, writes HANDOVER.md
                                    session 4: item C, part 2 → closed, HANDOVER.md removed
                                    session 5: item D → closed
```

## What the owner chose

1. One `/goal` session builds one `## Now` item, then stops.
2. Brainstorming writes items small enough for one session under about 100,000 tokens
   of context.
3. A safety stop near 100,000 tokens of context, at a point where the item's own tests
   pass, never with failing tests. Brainstorming sessions have no line.
4. The stop writes `HANDOVER.md`: about one page per item, with pointers to the parts of
   files to read (file, name, lines). The next session reads those parts, not whole
   files. An item's section goes when the item closes.
5. The loop counts a committed part as progress. An item at part 5 stops the run.
6. The review's changes (D123), all as proposed, with one change by the owner: at a
   part the item's own tests run, not every test of the project.

## One item per session (D118)

The `/goal` line in `skills/autonomous-development/SKILL.md` becomes:

```
/goal Follow the autonomous-development skill: build the next open item of
TODO.md ## Now until its acceptance criteria pass and verification is green,
then stop. The goal is equally met when the response ends with the literal
line AWAITING USER DECISION or the literal line PART DONE. End with a report
of what changed, the evidence, and any new ## Discovered entries with their phase.
```

- The next open item: earliest phase first, as the skill says today. An item that waits
  for something is skipped.
- After the item is closed and committed, the session reports and stops. It starts no
  second item.
- By hand: when open items are left, the report's last line is "Next: `/clear`, then the
  `/goal` line." The loop starts a new build by itself while open items are left, as
  today.

## Smaller items (D119)

`brainstorming` step 4, the `TODO.md ## Now` bullet, gets two rules:

- Each item fits one `/goal` session: about 100,000 tokens of context in all, about
  75,000 for the work after the start. A guide, to be checked against real runs: an item
  changes at most about 3–4 code files of normal size, with their tests. Bigger work
  becomes several items in build order. Each item ends with its tests passing.
- When brainstorming replaces or splits an item that has a section in `HANDOVER.md`, it
  carries what the new items need from that section into them, then deletes the
  section.

The auto triage and the auto design persist "as step 4 says", so they follow the rules
too.

## The safety stop (D120)

A hook script, `skills/autonomous-development/context_line.py`, runs after every tool
call (`PostToolUse`).

- It is declared in the skill's frontmatter, so it runs only in sessions that loaded
  `autonomous-development`. Read from Claude Code 2.1.310, 2026-10-26: a skill's
  frontmatter may hold `hooks`, and a `PostToolUse` hook may return `additionalContext`,
  which Claude reads.
- It is started with the `py` launcher, `py -3`. Measured 2026-10-26: `py` 166 ms per
  start, no pyenv version in its path; the `python` on PATH, a pyenv shim, 915 ms. It
  must take under 0.2 s per tool call.
- It stays silent unless the first `user` line with text in the session log holds
  `/goal` and `Follow the autonomous-development skill`. So it stays silent in a
  brainstorming session, wherever it is registered and whatever `/clear` does.
  Built 2026-10-26: the first prompt is the main agent's `user` lines with text before
  its first reply, meta lines aside. Measured the same day: in 93 of 119 `/goal` logs on
  this machine, `/clear` wrote a line of its own first, `<command-name>/clear`; the
  first such line alone would keep the hook silent in those sessions.
- It reads the hook input: `transcript_path`, `session_id`, `agent_id`. A helper's tool
  call, one with an `agent_id`, is ignored.
- It reads the end of the session log, at most the last 256 KB, and takes the last
  `assistant` line that is not a helper's (`isSidechain`), not `<synthetic>` and has
  `usage`. The sum of `input_tokens`, `cache_read_input_tokens` and
  `cache_creation_input_tokens` is the context size.
- The line is 100,000. The variable `GOAL_CONTEXT_LINE` changes it, for the tests.
- At or above the line it prints the first message below as `additionalContext`, once.
  Then a reminder each time the context has grown by 25,000 more. The marker file
  `<system temp>/goal-context-line/<session_id>` holds the size at which it last spoke.
- Any error (no log, a log it cannot read, no `usage`) prints nothing and exits 0. The
  session then works as today, and the loop warns (see "The loop").
- If the live check shows that a skill's hook does not fire in a headless session, the
  hook goes into `~/.claude/settings.json` instead. The first-prompt check keeps the
  behavior the same.
- Built 2026-10-26: the frontmatter runs
  `py -3 "C:/Users/taleq/.claude/skills/autonomous-development/context_line.py"` for
  every tool (`matcher: "*"`). The path is written out, the one the skill's
  `${CLAUDE_SKILL_DIR}` gives on this machine. The Claude Code code shows no sign that it
  fills in that name in a hook command. Left empty, `py` would not find the file and
  exit with code 2, and Claude would read that error after every tool call.
- Moved 2026-10-26, after live check run 1: a headless build rejected the skill while it
  declared the hook, so the same command now lives in `~/.claude/settings.json` and the
  frontmatter holds no hook. Text check 1 below now gives 0 for each count.

The first message, about 200 tokens. `{N}` is the context size, `{LINE}` the line:

> Context line: this session's context is about {N} tokens, past the line of {LINE}.
> Finish the step you are on. Then work toward the next point where the item's own
> tests, those its "Done when" names, pass. Never commit failing tests to make a stop.
> At that point:
> - If the item's acceptance criteria pass, close it as usual.
> - Otherwise: 1. Commit the work. 2. Write this item's section of HANDOVER.md in the
>   project root, at most one page: the heading "## " and the item's bold title word for
>   word (without one: its first line without the box); the line "Part N of this item.
>   Code at commit <the hash of step 1>.", where N is one more than the section's part,
>   or 1; then Done, Left, Choices made in the code, Tests, and Read first: for each part
>   to read, the file, the function or section, and its lines at that commit.
>   3. Commit HANDOVER.md. 4. Report the part number, what is done and what is left.
>   End with the line "Next: /clear, then the /goal line." and then the line PART DONE.

The reminder, about 30 tokens:

> Context line: about {N} tokens now. At the next point where the item's own tests
> pass, make the stop that the first Context line message describes.

The skill itself holds only one line about the stop: a message that starts with
`Context line:` comes from the skill's hook, and the session follows it. The stop's
rules live in the message, so only sessions past the line load them.

## HANDOVER.md (D121)

In the project root. One section per item in progress, normally one. An item that waits
for a decision keeps its section while another item is built.

```
# Handover

## [phase 4b] Shaded grids in the pipeline.

Part 2 of this item. Code at commit 1a2b3c4.

- Done: ...
- Left: ...
- Choices made in the code: ...
- Tests: the pipeline suite passes, 464 tests.
- Read first: `tools/pipeline/shrink.py`, `merge_shades()`, lines 120–185;
  `docs/epics/shaded-grids.md`, section 2.
```

- In nono-grid the phase mark is part of the bold title, so it is part of the heading.
- At most about one page, under 1,000 tokens. It is not a log of the session.
- "Part N" means N parts are done. The first stop of an item writes part 1.
- The match: `move_done.py` and `auto_loop.py` clean a heading and an item's first line
  the same way: remove `**` and backticks, make each run of spaces one space, and drop
  dots, colons and spaces at the end. A heading matches an item when the item's cleaned
  first line starts with the cleaned heading. A heading that matches two open items is
  an error.
- At its start the skill reads `HANDOVER.md`, when it exists, in the same turn as
  `PLAN.md` and `TODO.md`. For a section of the item it takes, it runs one
  `git diff --stat <commit> HEAD -- <the files the section names>`. If the files are
  unchanged since that commit, it reads the named parts by line range; if they changed,
  it finds the parts by name. It reads more of a file only when the work needs it. It
  ignores the sections of other items.
- When the section and the item disagree, the item, the epics and the decision log win.
- When an item closes, `move_done.py` removes its section in the same run and deletes
  the file when no section is left. It prints a line for each change, and the commit
  then names `HANDOVER.md`. A section that matches no open item stays, and the script
  prints a warning line for it.
- Built 2026-10-26: the match is `names()` in `move_done.py`. It compares a heading with
  the boxed items of `## Now`, closed and open. A heading that names two of them, even
  one closed and one open, keeps its section, with an error line and exit code 1. A dry
  run leaves `HANDOVER.md` alone.

## The loop (D122)

`auto_loop.py`. The checks of [auto-loop-unattended](auto-loop-unattended.md) stay; this
adds cases.

After a build session:

- Fewer open items: `ok: 1 item closed`, as today.
- The reply's last line is `PART DONE`, and all of these hold:
  1. HEAD moved.
  2. The session's context passed the line: the largest sum of the three input numbers
     of `usage` over its main-agent `assistant` events in the stream. If the stream
     carries no `usage`, the script reads the same numbers from the session's log, as
     the hook does.
  3. Its commits changed at least one file besides `HANDOVER.md` and `TODO.md`
     (`git diff --name-only <before> HEAD`).
  4. In `HANDOVER.md`, compared with before the session, exactly one section is new
     with part 1, or has a part number one higher, and its heading matches exactly one
     open item.

  Then it is progress: `part N of <item> done`, and the next step is a build again, in a
  new session. If a check fails, the session failed, and the end line says which check,
  e.g. "it ended with PART DONE, but its context stayed under the line".
- Otherwise: `no item closed`, no progress, as today.

Before a build: when `HANDOVER.md` holds a section at part 5 or more for an open item
that is not blocked, the run stops before the session, with exit code 0. Under "What
waits for you": "The item <title> is still open after 5 parts. HANDOVER.md tells what is
done. Split it in brainstorming, or build it by hand with /goal." The count comes from
the file, so it holds across runs. By hand there is no limit; the owner sees each part.

Also:

- A build's start line names the part it continues: "It continues the item after part
  2."
- Under "What waits for you": "Session <N> passed the context line, but the hook did not
  fire." when its context passed the line and no marker file exists for its session id;
  and "HANDOVER.md holds a section for no open item: <heading>."
- The line and the marker folder come from `context_line.py`: one source. The session id
  comes from the stream.
- The session cap counts sessions as today; each part is one session.
- Built 2026-10-26, the four checks: `Run.part()` in `auto_loop.py`. It takes the line and
  the sum of the three numbers from `context_line.py`, and the cleaning and the match of a
  heading from `move_done.py`. The session log is `~/.claude/projects/*/<session id>.jsonl`;
  read whole, a 38.7 MB log took 0.08 s. A failed check names its numbers, e.g. "its
  context stayed under the line: at most 99,999 of 100,000 tokens". A section counts as
  changed when it is new or its part differs; two such sections fail check 4.
- Built 2026-10-26, the stop, the start line and the warnings: `long_item()`, `orphans()`
  and `Run.check_hook()` in `auto_loop.py`. The stop takes a section whose heading names
  exactly one open item, and its line gives the real count, e.g. "after 7 parts". After
  the session cap, the next-step line names the stop too. The hook warning covers every
  build that ran, a failed one too. In the loop a build never starts while an item is
  blocked, as `choose_step()` sees to it, so the test checks the blocked case on
  `long_item()` alone.

## Testing

Unit tests, no Claude session:

- `context_line.py`: below the line it prints nothing; at the line, the first message
  once; 25,000 later, the reminder; a second call at the same size prints nothing; a
  helper's call, a session whose first prompt is not the `/goal` line, helper lines,
  `<synthetic>` lines and lines without `usage` give nothing; no log or a broken line
  prints nothing and exits 0; `GOAL_CONTEXT_LINE` sets the line. Timing: 10 calls through
  `py -3`, each under 0.2 s. Measured 2026-10-26 on real logs of this machine, 10 calls
  per case: below the line at most 109 ms; the first message at most 122 ms; past the
  line in a session that is not a `/goal` session, which reads up to the first reply,
  at most 135 ms. The logs: a `/goal` log of 15.8 MB with 198 KB before its first reply,
  and another of 1.4 MB with 233 KB.
- `move_done.py`: a closed item removes its section and leaves every other byte; the last
  section deletes the file; no `HANDOVER.md` works as today; a heading without its
  period still matches; a section with no open item stays and gives a warning.
- `auto_loop.py`: a part that passes the four checks is progress, and the next step is a
  build; each failed check fails the session with its reason; part 5 stops the run
  before the build, with the summary line; a blocked item at part 5 does not stop it;
  the start line names the part; both warnings; `goal_line()` reads the new block.
- Text checks: `grep -c` counts in both skill files, as in earlier epics.

Text checks, run 2026-10-26. In `skills/autonomous-development/SKILL.md`:

1. `grep -c "context_line.py"` prints 1; `grep -c "^  PostToolUse:"` 1; `grep -c "py -3"` 1.
2. `grep -c "the literal line PART DONE"` prints 1; `grep -c "implement the current
   outcome"` 0.
3. `grep -c "One item per session"` prints 1; ``grep -c 'Next: `/clear`, then the `/goal`
   line'`` 1.
4. `grep -c "HANDOVER.md"` prints 3: the start, its section, the close command.
5. `grep -c "Context line:"` prints 1.

In `skills/brainstorming/SKILL.md`: ``grep -c 'one `/goal` session'`` prints 1;
`grep -c "75,000 for the work after the start"` 1; `grep -c "3–4 code files"` 1;
`grep -c "HANDOVER.md"` 1.

`goal_line()` reads the new block from the real file. `git ls-files --eol` shows CRLF
and LF as before.

One live check, headless, in a new git folder in the scratch directory. The toy project
has tests and one item of 5 modules, each written with its test file. Run with
`GOAL_CONTEXT_LINE=35000`: `auto_loop.py 3 --until 5h`. Start it only when the 5-hour
use is under about 80%: the loop stops at 90%. The line only needs room for the
mechanism; the real line stays 100,000 (D125). It passes when all of these hold:

- at least one build ends with `PART DONE`, and the item's tests pass at its commit;
- `HANDOVER.md` then holds the item's section with "Part 1 of this item. Code at commit
  <hash>." and pointers with lines;
- the next build's start line says "It continues the item after part 1.";
- the item closes within the 3 sessions, and `HANDOVER.md` is gone after that commit;
- the summary gives no "the hook did not fire" warning.

Expected cost: about 300,000–350,000 units per run, about 8 points of the 5-hour use, at
most 2 runs; a third session, when the second also passes the line, adds about 130,000.
An estimate from the first run of 2026-10-26: a build starts at about 24,000 tokens after
its reads, each module with its tests adds about 4,500, and 121,576 units moved the
5-hour use by 3 points. A session that reports the plan limit fails the check.

Run 1, 2026-10-26, toy commit 4be4e52, 5-hour use 0% at the start: failed. One build,
session bb43bae7, 2 minutes, 172,111 units, 5-hour use 0% to 4%. It built all 5 modules
with passing tests (51), moved the item to `TODO_DONE.md` by hand and committed nothing;
the loop failed it ("it left uncommitted changes in TODO.md") and warned "the hook did
not fire". The cause, from the session log: its three `Skill` calls for
`autonomous-development` were rejected by the settings (`"decision":"reject"`,
`"source":"config"`), so neither the skill nor its hook loaded. The loop allows only
`Bash,PowerShell,Read`. The toy run of 14:32 (session 3471cd12) shows the same three
rejections. The last headless build before the hook entered the frontmatter, nono-grid
session ad9fc569 at 07:22, loaded the skill with the same options. The run's output is
kept in the toy's `git stash`.

Then step 3: the hook moved from the skill's frontmatter into `~/.claude/settings.json`,
the same command for every tool. The owner allowed the edit of that file.

Run 2, 2026-10-26, toy commit 4be4e52, 5-hour use 6% to 12%, 374,441 units for 3
sessions in 4 minutes. Both builds loaded the skill, with no rejection.

- Session 1 (c6824ecf) built `words`, `freq` and `sentences`, passed the line at 35,949
  after a tool call, got the Context line message (marker file written), and ended with
  `PART DONE`: commits 9228c29 and d52f2df. The 32 tests pass at 9228c29. Held.
- `HANDOVER.md` at d52f2df holds the item's section with "Part 1 of this item. Code at
  commit 9228c29." and three pointers with lines. Held.
- Session 2 (42801c1a) started with "It continues the item after part 1." Held.
- Session 2 built `wrap` and `roman` and closed the item in commit d606d3c (48 tests);
  `HANDOVER.md` is gone after it. Held.
- The summary warned "Session 2 passed the context line, but the hook did not fire."
  Failed. From the session log: its context was 33,171 at its last tool call and 35,239
  only at its final reply, after which no tool call ran. The hook runs only after a tool
  call, so it had no chance to speak; the warning uses the largest context of the session.

The third session was a triage of a toy-only entry. The condition about the warning
failed in both runs, so the check stops here (see `TODO.md`).

## Cost

Estimates, except where it says measured.

- Skill text: about 80 tokens more in `autonomous-development`, which every `/goal`
  session loads; about 90 in `brainstorming`. Each under 0.5% of a median session.
  Measured after the build, 2026-10-26, as bytes / 4: the body of `autonomous-development`
  grew by 819 bytes, about 200 tokens; that of `brainstorming` by 473 bytes, about 120.
  The start's reading rules for `HANDOVER.md` take most of the difference. The hook in
  the frontmatter costs no tokens: the frontmatter does not reach the model.
- The hook: no model tokens below the line; then about 200 tokens once and about 30 per
  reminder. Time: under 0.2 s per tool call; `py` measured 166 ms.
- A split: 30,000–50,000 units for the stop's steps and the handover, plus up to about
  100,000 units for the new session's start.
- Tiny items: each extra session start costs up to about 100,000 units. The owner
  accepted this (D118).
- The live check: about 300,000–350,000 units per run, at most 2 runs (D125).
- The savings: see "Why".

## Risks

1. No clean point comes after the line, as in session 2. The session runs on as today.
   Smaller items (D119) are the fix for this.
2. Brainstorming guesses an item's size wrong. The safety stop catches it only when the
   item's tests pass along the way.
3. The next part builds the rest a little differently. The handover, the item and the
   tests limit this.
4. Claude Code changes the hook input, a skill's hooks or the log format. The hook then
   stays silent, and the loop's warning shows it.
5. By hand there is no warning. A silent hook goes unseen until a session grows again.

## Not in scope

- A session cut by the plan limit still leaves its work uncommitted, and the next run
  refuses to start. Smaller sessions make this rarer. The phase 7 entry in
  `## Discovered` stays.
- Models and effort.
- A line for brainstorming sessions.
- Reading parts of files in sessions that do not continue a handover.
