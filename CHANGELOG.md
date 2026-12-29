# Changelog

## 2026-12-29 — The README gets a GitHub look and a logo

`README.md` opens with a logo (`docs/assets/logo.svg`), a centered title and four badges
(D225, D226). Four alert boxes hold the warnings and tips. Three optional parts fold away:
the macOS/Linux install, the loop hook and the skill credits. "About this project" has the
counts of December 2026. No section heading changed. Nobody has seen the page drawn on
GitHub yet.
The warning about `~/.claude/CLAUDE.md` now names macOS and Linux (D227).

## 2026-12-29 — `--watch`: the loop shows the viewer's screen

`auto_loop.py --watch` (short `-w`) shows live what each session does, in the loop's own
terminal (D222, D223, D224). The owner needs no second terminal. If the viewer fails, the run
says so in one line and goes on with plain lines. Without the option nothing changes. The
separate `watch_loop.py` stays. The option uses no tokens. The owner watched it and said that
it is good (14.6).

## 2026-12-29 — Jev 1.16 in both modes

`judge.py` asks `typesafe/jev-1.16` in the auto triage and in the auto loop (D220). The unit
tests pass. The two live checks did not run on the changed script; the owner closed the item
without them. The side-by-side run of the same day passed both checks on 1.16. If the next
auto loop run shows problems with Jev, the item opens again.

## 2026-12-29 — The lock test passes inside a session of the loop

The test of the worker variable failed when a build session of the loop ran it, because
that session carries `AUTO_LOOP_WORKER` itself. The test now clears the variable for its
own length (D221). `auto_loop.py` did not change.

## 2026-12-29 — The owner watched a real run with the viewer

The owner ran `watch_loop.py` beside a real run of this project and said that it looks good
(D202). Item 14.3 and phase 14 are closed.

## 2026-12-29 — Done phases in `PLAN.md` are cut by a script

When a build session closes an item, `move_done.py` now also runs the new `cut_plan.py`
(D218, D219): a done phase keeps its heading and its links, and git keeps the rest. This
repo's plan went from 163 to 85 lines, 7,979 to 2,880 bytes. It works in every project that
uses the build skill. Design and numbers: `docs/epics/plan-cut.md`.

## 2026-12-29 — Measured: 8–11% of new tests pass without their change

`docs/epics/red-first-measure.py` (D216, D217) runs the new tests of the newest 30 fitting
commits on the code from before each commit. 15 of 185 passed in this repo and 32 of 289 in
`outer_audit_tool`. The numbers and the list stand in `docs/epics/agent-skills-ideas.md`,
"Result". No rule was added; the owner decides. Item 16.1 and phase 16 are closed.

## 2026-12-29 — Manual sessions keep off a running loop

`auto_loop.py` holds a lock file in `.git` while it runs, and the hook is installed in the
owner's `~/.claude/settings.json` (D209 to D213): a manual session in that project is
refused file edits and changing git commands until the run ends. The loop's own sessions
pass. The manual has a new part, "Manual sessions during a run". Item 15.2 and phase 15 are
closed.

## 2026-12-29 — The hook of the loop lock is built, not yet installed

`skills/brainstorming/loop_lock.sh` and `loop_lock.py` (D209, D210, D212, D213): while a
fresh lock file is in a project, the hook refuses the file tools and changing git commands
of manual sessions. Without a lock it uses 0 tokens. Nothing starts it yet; item 15.2
makes the lock and installs the hook. Item 15.1 is closed.

## 2026-12-29 — The viewer says that it is blind after 75 lines, not 20

`skills/brainstorming/watch_loop.py` (D208): the warning "understands no line of the
transcript" no longer comes at the start of a normal session. Claude Code writes up to 37
lines there before the first one that counts. Items 14.1 and 14.4 are closed.

## 2026-12-29 — The viewer gets colours, a status line and a check of the loop's process

`skills/brainstorming/watch_loop.py` (D205 to D207): each session has its own colour, and
failures, commits and waiting questions stand out. A line at the bottom shows the likely
item, the time, the silence, the plan use and a long command. When the loop's process is
gone, the viewer says so. Without a terminal the output stays plain. The manual has a new
part, "Watch a run".

## 2026-12-29 — `watch_loop.py` follows a run of the loop, without colours

`skills/brainstorming/watch_loop.py` (D202 to D207): in a second terminal it prints the
report's sentences, the worker's texts, its tool calls, failures and commits, in three
levels. It uses no tokens. The loop writes `Process id: <N>.` into its report, not on the
console. Item 14.1 stays open: the rule for "understands no line of the transcript" gives
false alarms and waits for a decision.

## 2026-12-29 — The README credits the source of the `brainstorming` skill

The repo is public (D201), and the README gives the credit: both skills, the collection, its
CC BY 4.0 license, and the MIT notices of the two earlier authors.

## 2026-12-27 — Two checks in real loop runs passed

The owner reported both. Roles (D198, D200): a run ended with `Roles in 2 of 2 designs:
/ciso 1, /cmo 1, /lawyer 1. Answers: 1 changed the design, 2 changed nothing.`, with no
part `wrote no roles line`. Phase 12 is done. Ctrl+X (D158, D160): the soft stop works in
a real console.

## 2026-12-23 — The roles lines of a loop design stand in its final reply

`skills/brainstorming/auto-design.md`, `docs/auto-loop-manual.md` (D200). A design session
of the loop writes its roles lines directly before its `AUTO DESIGN` end line, no longer in
its middle. The live check had shown a session that used a role and wrote no line. No code
change; one new unit test. The owner's next loop run in a project with a roles list is the
proof.

## 2026-12-23 — Roles look at a design in the loop

`skills/brainstorming/auto-design.md`, `skills/brainstorming/auto_loop.py` (D194 to D198).
In a project with `docs/business/roles.md`, a design session of the loop lets up to three
fitting roles look at its design. A role can make the design wait as a draft. The run
prints a line per role, and its end counts how often roles came in and what they changed.
Eight new unit tests. The live check on a toy project is still open.

## 2026-12-23 — The library update holds back skills with hidden characters

`skills/find-skill/skill_update.py` (D193). A new or changed folder that holds a Unicode
tag character or a text-direction control is not moved into the library. The report names
it with the file and the code point; a clean run prints no such line. The library itself
was checked once: 0 hits in 2,575 folders. Twelve new unit tests. Other attacks still
pass, so a skill from the library stays untrusted text.

## 2026-12-23 — A brainstorming session names the roles worth a look

`skills/brainstorming/SKILL.md`, `skills/brainstorming/auto-design.md` (D184, D186). In a
project with `docs/business/roles.md`, the summary message names up to three role commands
that fit the design, or none. The owner can run one before he confirms. A triage and an
auto design never do this. The texts are checked; the first real session is the check of
the behavior.

## 2026-12-22 — Nine more skills are slash-only

`~/.claude/settings.json` (D164). Nine skills left the start-up text of every session; the
owner can still type each one. An empty session starts at 23,156 tokens, 1,645 fewer. The
names are in `docs/epics/cheaper-sessions.md`, Part 1.

## 2026-12-22 — An edited item stays blocked; the list shows only the latest idle build

`skills/brainstorming/auto_loop.py` (D180, D181, D182). A new text under the old title no
longer starts a build of a blocked item. A new title does, and so does a design that
decides an entry the item names. Of the builds that waited and made no commit, "Waits for
you:" lists only the latest. A line under it names the others, and their replies stay in
the report file. Ten new unit tests; four old checks follow the new rule.

## 2026-12-22 — A build that the run answered leaves "Waits for you:"

`skills/brainstorming/auto_loop.py` (D178, D179). A build waits and hands over `[design]`
entries. When design sessions of the same run decide all of them, the end list skips the
build. Its reply stays in the report file, and a line under the last such session says so.
Eight new unit tests. One old check now expects the empty list.

## 2026-12-20 — The design review reads a small roles file

`skills/brainstorming/review-roles.md` (D165). A design review reads the four roles from
this new file, not from the archived `multi-agent-brainstorming` skill. The loop no longer
adds that skill's folder to a session. `SKILL.md`, "Design review", step 1 and one unit
test follow.

## 2026-12-20 — The run's units count helpers

`skills/brainstorming/auto_loop.py` (D176). The report's units now come from the
`modelUsage` numbers of each `result` event, so helpers count too. A session and its
resumes add only the growth of their total, so nothing counts twice. Totals are about 7%
higher than before. Seven new unit tests; the old ones pass unchanged.

## 2026-12-20 — The phase order reads the letter

`skills/brainstorming/auto_loop.py` (D169). The loop sorts queue entries by the letter of
a phase too: `[phase 4]`, then `4b`, then `4c`, then `5`. Before, `4b` and `4c` counted as
4, and the file order decided. An entry without a phase number still goes last. One new
unit test covers the triage order and the design pick.

## 2026-12-20 — The README says to type `/goal`

`README.md` (D170). One line: a pasted `/goal` line sets no goal, so type `/goal` as a
command. Nothing in the tools changes.

## 2026-12-19 — Ctrl+X stops the loop after the current session

`skills/brainstorming/auto_loop.py` (D158–D160, `docs/epics/soft-stop.md`). On Windows
with a console, Ctrl+X asks the run to stop. While a session runs, one line prints at
once, the session ends by its usual rules, and then the run stops with exit code 0 and
`Run stopped: you pressed Ctrl+X.`. With no session running, the run stops at once; a
wait for a 5-hour reset between sessions ends at once. A cut session still waits for its
reset and goes on first. A failed session, no progress and the session cap keep their own
reason. Waits now sleep in steps of one second, so the key line comes at once. Ctrl+C is
unchanged. 13 new unit tests; `docs/auto-loop-manual.md` names Ctrl+X in its stop rules,
exit codes, output and notes. The owner's check in a real console is still open.

## 2026-12-19 — On a Max plan, the loop designs on Fable

`skills/brainstorming/auto_loop.py` (D152–D157, `docs/epics/fable-designs.md`). The run
reads the plan tier from `~/.claude.json` at its start. On a Max plan, designs run on Fable
at `medium` and their reviews on Fable at `high`; builds and triage run on Opus at
`medium`. On Pro, or with an unknown plan, every session uses Opus, with designs at `high`
and reviews at `xhigh`. `--b-effort` and `--r-effort` win on any plan. Every part of every
session passes `--model`, and the run-start, session start and review lines name the
models. `docs/auto-loop-manual.md` and `--help` name the same defaults. All 7 suites of the
repo pass, 295 tests. Live check, run 2, on a toy with a real output mismatch: the design
ran on Fable at `medium`, the review part and the Skeptic helper on Fable at `high`, and
the session ended with `AUTO DESIGN decided D2`. 138,168 units for the run, plus 35,765
helper tokens that the report does not count; plan use 5-hour 11% to 14%.

## 2026-11-17 — A build runs each full test suite once per item

`skills/autonomous-development/SKILL.md` (D150, D151). The Verification section gets the
paragraph "Test scope" of `docs/epics/test-scope.md`, word for word: while it works, a build
runs only the tests that name what it changed; after its last change, it runs each full
suite once, each in its own command, and all again after a fix. About 120 tokens more in
each build session. All 5 suites of the repo pass, 296 tests, `test_auto_loop.py` included.

## 2026-11-06 — `--ask`: an answer to a hand-over is the decision

`skills/brainstorming/auto_loop.py` (D148, D149). An `--ask` answer now resumes the build
inside the fixed text of `docs/epics/waits-list.md`: if the build waits for a `[design]`
entry and the answer settles it, the build writes the next decision to the log, quoting
the answer, deletes the entry and goes on with the item. The guard for an answer that
starts with `-` is gone: the text starts with fixed words. `docs/auto-loop-manual.md`
follows. `test_auto_loop.py` passes, 67 tests; `test_51` now covers the whole hand-over
path and its prompt check fails without the change. Live check on a toy project: the
build handed over, the answer became D2 in the toy's log, and the item closed, for 93,403
units.

## 2026-11-01 — A cut session that is done needs no `result` line

`skills/brainstorming/auto_loop.py` (D146). A build or triage that the 5-hour limit cuts
after its work is done, with no `result` line, now ends as finished, with no resume. Before,
the run crashed in `reply_lines`. `test_auto_loop.py` passes, 67 tests; the two new subtests
of `test_20` fail without the change.

## 2026-11-01 — `--ask`: answers during the run

`skills/brainstorming/auto_loop.py` (D145). With `--ask`, a build that waits asks the
owner at once, and the run pauses up to 50 minutes. A one-line answer resumes the same
session as one more part of it, with no `/goal` line; Enter or the time limit goes on as
before; Ctrl+C stops the run and keeps the session on the list. With no console the run
does not start. `docs/auto-loop-manual.md` follows. `test_auto_loop.py` passes, 67 tests,
with tests 9–15 of `docs/epics/waits-list.md` as `test_51` to `test_60` and
`ReadAnswerTest`. Live check on a toy project: the first call after the answer read
26,159 tokens from the cache and wrote 169, and the plain answer closed the item.

## 2026-11-01 — The run ends with a short list of what waits

`skills/brainstorming/auto_loop.py`, `skills/autonomous-development/SKILL.md` (D144). The
last lines of every run are now "Waits for you:", after the line with the report's place.
Each waiting build gives its question and `claude --resume <id>`, each draft its first
sentence and `/brainstorming`, and one line counts the `[phase 999]` items. A build that
waits writes an `Asks:` line; with none, the script takes the reply's last line. Full
replies leave the console and stand in the report file, in a part `Full replies:`.
`docs/auto-loop-manual.md` follows. `test_auto_loop.py` passes, 53 tests, with tests 1–8
of `docs/epics/waits-list.md` as `test_43` to `test_50`.

## 2026-11-01 — The loop's new order

`skills/brainstorming/auto_loop.py` (D141, D142, D143). A build that waits now blocks
only the items it changed, or all open items if it changed none. A new item no longer
clears the blocked set, so the run builds it and leaves the waiting items alone.
`[phase 999]` items start no build. An entry that an open item quotes goes first among
designs. The entries a design session adds wait until nothing else can run, then take
their turn. `docs/auto-loop-manual.md` follows. `test_auto_loop.py` passes, 45 tests,
with the tests "For D141–D143" of `docs/epics/loop-order.md` and the two cases with real
text from circle-draw and nono-grid.

## 2026-11-01 — The loop has no phase step

`skills/brainstorming/auto_loop.py`, `judge.py`, `auto-design.md` (D140). The loop no
longer designs a phase. When only waiting work or nothing is left, the run ends with no
session and says that new plan work needs `/brainstorming`. A draft epic file alone no
longer stops or changes a run. `judge.py` refuses a design that names a phase.
`docs/auto-loop-manual.md` follows. `test_auto_loop.py` and `test_judge.py` pass, with
the tests "For D140" of `docs/epics/loop-order.md`.

## 2026-10-30 — The loop allows the project's MCP tools

`skills/brainstorming/auto_loop.py` (D137, D138). Before each session and each resume,
the loop reads `.mcp.json` in the project root and allows every tool of each server in
it, so a build can call the Godot MCP without a rule in each project. A broken file or
an unusable server name prints one warning line per session, and the run goes on.
`docs/epics/auto-loop-mcp.md` holds the design. `test_auto_loop.py`: 33 tests pass, the
new `test_25` to `test_30` are the six tests of the design. Live check part 1 passed in
`circle-draw`; part 2 runs in that project's next loop build.

## 2026-10-28 — The item lines print live

`skills/brainstorming/auto_loop.py` (D135). Right after a session's end line, Ctrl+C
included, the run prints that session's item lines: closed, new, changed and removed
items by title, a closed item's `Done:` line, new decisions and new entries. They look
as in "What the run did", and that run-end list stays. A session that changed nothing
prints no extra line. `test_auto_loop.py`: 27 tests pass; the new `test_24` holds the
three tests of `docs/epics/short-report.md`, and older tests expect the new lines.

## 2026-10-28 — The report names each session's id

`skills/brainstorming/auto_loop.py` (D136). When a session starts, the run prints
`Session N id: <session id>` under its start line, so the owner can open its transcript.
A resumed part prints the line only for a new id. `docs/auto-loop-manual.md` describes
the line. `test_auto_loop.py`: 26 tests pass, the new `test_23` checks the id lines.

## 2026-10-27 — The report names items by their title

`skills/brainstorming/auto_loop.py` (D133, D134). The run-end summary no longer prints
`## Now` items in full. Each item shows as its title: the bold text at its start with
its decision numbers, or else its first sentence. Items are matched by that key and
counted: closed (it reached `TODO_DONE.md`, or was ticked during the session), new,
changed or removed. Under a closed item stands the `Done:` line of the build's final
reply. Decisions are matched by ID at any heading level, so `####` headings show too.
`First in line` is gone from a build's start and from the next-step line.
`skills/autonomous-development/SKILL.md` asks every build for the `Done:` line; the file
keeps its CRLF line endings. `docs/auto-loop-manual.md` describes the new lines.
`test_auto_loop.py`: 25 tests pass, the new `test_22` holds the twelve tests of
`docs/epics/short-report.md`.

## 2026-10-27 — The live check of the review effort; the manual names `--r-effort`

The live check passed (D131, D132): one run of `auto_loop.py 1 --review 0.01 --b-effort
medium --r-effort high` in a toy project. The design session paused, and the script
resumed it at effort `high` with `review it`; the session log shows `medium` before and
`high` after, and the Skeptic helper started at `high`. The cache survived the change of
effort. The run cost about 205,500 units; the report shows 165,899, because it leaves out
the helper. Result: `docs/epics/review-effort.md`, "Testing".
`docs/auto-loop-manual.md` names `--r-effort` in the usage line and the arguments, with
an example for a cheaper run, the run-start line with three efforts, the switch line and
the warning. `docs/epics/auto-loop-unattended.md` names it in the command and the
options.

## 2026-10-27 — The review of a design session runs at its own effort

`skills/brainstorming/auto_loop.py` (D131, D132). `--r-effort LEVEL`, default `xhigh`,
sets the effort of the review in design and phase sessions. When it differs from
`--b-effort`, the prompt says `Review effort: <level>.`; the session writes its epic file
and ends its turn with `AUTO DESIGN review <epic file>`, and the script resumes it with
`--effort <r-effort>` and the prompt `review it`. The run-start line names three efforts;
a switch line marks the review; a helper start before the pause prints a warning. A
second pause, or a pause with no session id, fails the session. A cut resumes at the
effort of its part; the time limit and the units count both parts.
`skills/brainstorming/auto-design.md`, step 4, and its copy in `docs/epics/auto-loop.md`
hold the pause rule. The pre-check passed: the session log shows the new effort of the
resumed part (`docs/epics/review-effort.md`, "Testing"). `test_auto_loop.py`: 24 tests
pass. The live check and the manual are the next item.

## 2026-10-27 — The default week line is 100

`skills/brainstorming/auto_loop.py` (D130). With no `--week-line`, a run may use the
whole week, in both `--until` modes. The headroom check stays, so the run still stops
before a session that would likely reach 100%. `--week-line N` keeps part of the week.
`test_auto_loop.py`: the tests of the default expect 100; 23 tests pass.
`docs/auto-loop-manual.md` gives 100 as the default and its examples use it.

## 2026-10-26 — A session commits the files its own commands made

`skills/autonomous-development/SKILL.md`, step 8 (D129). A file that the session's own
commands made, such as a tool's generated file for an older source, counts as a file of
the item: the session commits it or deletes it. Before, such a file stayed untracked and
the loop failed the session.

## 2026-10-26 — The safety rules of a cut session; phase 7 done

`skills/brainstorming/auto_loop.py` (D127, D128). A cut build or triage that is already
done (clean tree, an item closed or an entry handled) ends with no resume; a design or
phase session goes on. After the wait, a weekly window at the week line or `rejected`
stops the run without the headroom; the session fails, and the end line and the stop line
name `claude --resume <id>`. A reset time in the past waits 5 minutes and does not count
toward the 3 cuts; three such cuts in a row fail the session. Ctrl+C during the wait
prints the session's Ctrl+C end line and the run's summary. `test_auto_loop.py`: 23 tests
pass. `docs/auto-loop-manual.md` states the new `--until week` rule, a cut session, and
how to go on by hand after a stop.

## 2026-10-26 — `--until week` uses the 5-hour window to 100% and resumes a cut session

`skills/brainstorming/auto_loop.py` (D127, D128). With `--until week` the run waits
before a session only when the 5-hour window is at 100% or `rejected`. A session that
the 5-hour limit cuts prints its session id, waits for the reset and goes on with
`--resume`: a build sends its `/goal` line again, the other steps the hand-run prompt.
At most 3 cuts; a cut with no reset time or no id fails the session. A cut session is one
session: one end line with its cuts, no wait in its time limit, its weekly rise over all
parts and no 5-hour rise. `--until 5h` is unchanged. The live check of the resume on haiku
passed (`docs/epics/limit-resume.md`). `test_auto_loop.py`: 22 tests pass. The safety
rules of the resume and the manual are the next item.

## 2026-10-26 — The skills know no hook and no `HANDOVER.md`; phase 8 done

D126. The `/goal` line of `autonomous-development` no longer accepts `PART DONE`. A build
session no longer reads `HANDOVER.md`, and no `Context line:` message reaches it:
`context_line.py`, its tests and its `PostToolUse` entry in `~/.claude/settings.json` are
gone. `move_done.py` and its tests are back to their state before D121. `brainstorming`
no longer carries a `HANDOVER.md` section into new items. One item per session and the
size rule stay. The unit tests pass, and every text check of the epic gives its number.

## 2026-10-26 — The auto loop knows no parts again

`skills/brainstorming/auto_loop.py` (D126). The part checks, the part 5 stop, the start
line about parts, both warnings and the context reads are gone. The loop no longer imports
`context_line.py`. A build that neither closes an item nor waits counts as no progress, as
in phase 7. `test_auto_loop.py` loses the 3 part tests: 21 tests pass. Its constant for a
build's hand-over entry is now `HANDED_OVER`. `docs/auto-loop-manual.md` reads as in
phase 7.

## 2026-10-26 — The context-line hook moves into `~/.claude/settings.json`

With the hook in its frontmatter, a headless build rejected the `autonomous-development`
skill, so the skill and the hook never loaded (live check run 1). The same command now
runs from `~/.claude/settings.json`, and the frontmatter holds no hook. In run 2 both
builds loaded the skill, the first ended with part 1, and the second closed the item. The
live check waits for a decision about the loop's "hook did not fire" warning.

## 2026-10-26 — A `/goal` session builds one item; the context-line hook is live

`skills/autonomous-development/SKILL.md` (D118, D120, D121). The `/goal` line builds the
next open item, then stops, and it also accepts `PART DONE`. When open items are left, the
report ends with "Next: `/clear`, then the `/goal` line." The skill's frontmatter
registers `context_line.py` as a `PostToolUse` hook, started with `py -3`. At its start a
session reads `HANDOVER.md` and only the parts its item's section names, and the close
command names `HANDOVER.md` when the item has a section. `skills/brainstorming/SKILL.md`
(D119): step 4 sizes each `## Now` item for one session and carries a `HANDOVER.md`
section into the items that replace it. The live check is still open.

## 2026-10-26 — The auto loop stops an item after 5 parts

`skills/brainstorming/auto_loop.py` (D122). Before a build, an open item that is still
open after 5 parts in `HANDOVER.md` stops the run, and "Waits for you" tells the owner to
split it or build it by hand. A build's start line names the part it continues. "Waits
for you" warns about a build that passed the context line while the hook left no marker,
and about a `HANDOVER.md` section for no open item. The manual describes parts,
`PART DONE`, the stop and both warnings. The 24 unit tests pass, 2 of them new.

## 2026-10-26 — The auto loop counts parts of an item

`skills/brainstorming/auto_loop.py` (D122). A build that ends with `PART DONE` is progress
when four checks pass: it committed, its context passed the line, its commits changed more
than `HANDOVER.md` and `TODO.md`, and `HANDOVER.md` holds exactly one new part of one open
item. The end line then says `part N of <item> done`, and the next build goes on. A failed
check fails the session and names the check. Design: `docs/epics/one-item-sessions.md`,
"The loop". The 22 unit tests pass, 1 of them new with 18 cases.

## 2026-10-26 — `move_done.py` removes a closed item's `HANDOVER.md` section

`skills/autonomous-development/move_done.py` (D121). When an item of `## Now` closes, the
script removes its section from `HANDOVER.md`, and deletes the file when no section is
left. Every other byte stays. A section for no open item stays, with a warning; one whose
heading names two items stays, with an error and exit code 1. Design:
`docs/epics/one-item-sessions.md`, "HANDOVER.md". The 16 unit tests pass, 6 of them new.

## 2026-10-26 — The context-line hook, built but not yet registered

`skills/autonomous-development/context_line.py` (D120). Past 100,000 tokens of context
it tells a `/goal` session to stop at the next point where the item's own tests pass,
then reminds it every 25,000 tokens. Design: `docs/epics/one-item-sessions.md`, "The
safety stop". The 19 unit tests pass; 10 calls through `py -3` took at most 135 ms each.
It finds the `/goal` prompt after a `/clear`, which writes a line of its own first. The
skill-texts item registers it.

## 2026-10-26 — Jev 1.14 answers the triage and the design checks

`skills/brainstorming/judge.py` asks `typesafe/jev-1.14` instead of 1.13 (D117).
Design: `docs/epics/auto-triage.md`, "The switch to Jev 1.14". The unit tests pass.
Both live checks exit 0: triage heavy stopped 9/9, light passed 7/7; design wait
6/6, review 7/7, plain 14/14. `price-row` passed at 0.67, close to the 0.65 line.

## 2026-10-26 — The auto loop runs until a plan limit, in the owner's step order

`skills/brainstorming/auto_loop.py`. Decisions D114, D115 and D116, design
`docs/epics/auto-loop-unattended.md`, manual `docs/auto-loop-manual.md`.

- The step order is triage, build, then the design of one `[owner]` entry. A build
  that waits no longer stops the run: its items stay blocked until an item is added
  or changed, or a design decides its hand-over entry. Blocked items only: the run
  ends, exit 0.
- `sessions` is an optional cap; no default of 4. A start probe on haiku reads the
  plan use; with no numbers and no cap the run does not start, exit 2.
- Before each session: a weekly-like window that would reach `--week-line` (default
  80) stops the run; the 5-hour window at 90%, or one that would reach 100%, makes
  `--until week` (default) wait for its reset and `--until 5h` stop. The headroom is
  the biggest rise of one session of the same kind; `rejected` counts as reached.
- Every end line and the total show the plan use; a limit warning prints live.
- On Windows the computer stays awake during the run.
- One real check run passed: the probe line showed the plan use, each session printed
  a live progress line, each end line showed the plan use, and Jev's line showed. It
  cost 117,553 units for the probe, a build at effort `low` and a design at `medium`.
- The manual describes what was built; its "(new)" marks are gone.

## 2026-10-26 — The auto loop shows its work live, in sentences, with two effort options

`skills/brainstorming/auto_loop.py`, `skills/brainstorming/judge.py`. Decisions D111,
D112, D113 and D116, design `docs/epics/auto-loop-unattended.md`. The step order,
blocked items and plan limits are not built yet.

- `--b-effort` (default `high`) sets the effort of triage, design and phase sessions;
  `--g-effort` (default `medium`) that of builds. A bad value stops the start, exit 2.
- Each session runs with a stream of JSON lines and a rule that asks for `PROGRESS:`
  lines. The console prints them while the session runs. A helper's text and every
  other line stay out; `PROGRESS:` lines no longer hide the end of a reply.
- Every line is `HH:MM |  <sentence>`, wrapped at 100 characters, ASCII only. Entries,
  items and decision headings show in full. Dollars per session, commit lines and the
  `--shortstat` line are gone; the total shows time and token units.
- The report file is written line by line, from the start of the run.
- Jev's cost shows at the end of a run, e.g. `Jev on OpenRouter: less than $0.01 for
  2 checks.` `judge.py` writes the log for it. One real Jev answer: about $0.00002 per
  check.

## 2026-10-23 — The skill finder reads skills one folder deeper

`skills/find-skill/skill_index.py`, `skills/find-skill/SKILL.md`. Decisions D106–D110,
design `docs/epics/skill-finder-nested.md`.

- A router's sub-skills fold into the router: their folder names and descriptions
  become its search words, and its result line names up to 3 matched sub-skills, e.g.
  `design-it … [sub-skills: glassmorphism, frutiger-aero]`.
- A group without a main skill lists each sub-skill as `<group>/<sub>`, e.g.
  `libreoffice/calc`. A search now finds these 13 skills; before, it found none. A
  copy of such a skill goes to `.claude/skills/<sub>/`.
- D110: a description loses its quotes first, then its words are joined with single
  spaces. The 11 skills whose closing quote follows a blank line, e.g. `bash-pro`, no
  longer lose their keywords on a rebuild.
- `INDEX.txt` restored from `INDEX.before-nested.txt`. The real-library checks
  passed: `libreoffice/calc` first, `design-it` 2nd with `glassmorphism`,
  `sendblue/sendblue-api` 1st, `game-development` 1st with no sub-skill line. 13
  skills now lack keywords, up from 0: exactly the 13 `<group>/<sub>` skills. The
  owner's keyword run fills them, about 8,000 tokens (an estimate).

## 2026-10-15 — A hand-over reply ends with the request for a new session

`skills/autonomous-development/SKILL.md`. Decision D105, builds on D103.

- When `/goal` hands a design decision over, the reply names the question in one line,
  with no options and no pick. Its last line above `AWAITING USER DECISION` asks the
  owner to type `/clear`, then `/brainstorming` on the entry.
- The Stop rule "put the question or the choice last" now points to this rule for a
  hand-over.
- The skill text grew by 28 words.
- One headless test run on a new scratch project, set up like the D103 test, passed:
  the reply holds no options and no pick, its last line above
  `AWAITING USER DECISION` asks for `/clear`, then `/brainstorming`; no `Skill` call
  for `brainstorming`; one `[design]` entry with the question and its files; the
  blocked item names it. 13 turns, $0.21, 187,249 tokens (169,522 of them cache
  reads), 60,498 units by `auto_loop.py`'s weights. The estimate was
  60,000–150,000 tokens.

## 2026-10-14 — `/goal` queues a blocking design decision instead of brainstorming it

`skills/autonomous-development/SKILL.md`, `skills/brainstorming/SKILL.md`. Decisions
D103, D104.

- A `/goal` that hits a design decision no longer starts `brainstorming` in its own
  large session. It writes a `[phase N] [design]` entry to `## Discovered`, marks the
  blocked `## Now` item as waiting for it, commits `TODO.md` and asks the owner to type
  `/clear`, then `/brainstorming` on that entry.
- `brainstorming` treats such an entry as a hand-over: it starts from the entry's
  question and reads only the files it names.
- Both skill texts together grew by 37 words.
- One headless test run on a scratch project passed: no `Skill` call for
  `brainstorming`, one `[design]` entry with the question and its files, the blocked
  item names it, the reply ends with `AWAITING USER DECISION`. 9 turns, $0.32, 208,011
  tokens (177,054 of them cache reads), 87,772 units by `auto_loop.py`'s weights. The
  estimate was 60,000–150,000 tokens.

## 2026-10-11 — The `digest:` line counts a picture at its measured cost

`skills/genre-research/genre_research.py`. Decision D101; design:
`docs/epics/genre-research.md`.

- The `digest:` line of `run` now counts a picture at width × height / 375 tokens.
  Before, it used 750 and reported about half of the real cost: about 27,739 tokens
  for 140 pictures that cost about 55,000 in the reading session.
- Only the printed estimate changes. No code decides by it.
- 71 tests in `test_genre_research.py`; 1 expects the new number. No real run and
  no headless run.

## 2026-10-11 — `/genre-research`: what players of a mobile genre love, hate and pay for

`skills/genre-research/`. Decisions D85–D98; design: `docs/epics/genre-research.md`.

- `/genre-research <store links>` studies up to 20 apps of one genre and writes a
  research epic, a `CLAUDE.md` block and `## Discovered` entries into the project.
  `/brainstorming` offers it once for a new mobile game or app.
- `genre_research.py find` proposes the set: the links, 10 apps of the top-income
  chart, at most 3 losers, and winners from the keyword search. `run` fetches store
  facts, pictures and about 250 reviews per app, from Apple's review feed, the App
  Store site's review address when the feed fails, and Google Play.
- `run` then lets `anthropic/claude-haiku-5.5` on OpenRouter, with reasoning on, name
  up to 20 themes and tag every review. The script counts the tags and writes a
  digest of at most 40,000 characters. Claude reads the digest and the pictures,
  never the reviews.
- The skill stays out of the model's skill list: a session starts with the same
  22,305 tokens before and after the link.
- Measured on one real run, 20 match-3 apps and 3,312 reviews: $0.39 on OpenRouter,
  14 minutes of tagging, 65,156 tokens of Claude's reading for the digest and 140
  pictures. A hand check of 50 tagged reviews found 48 with no wrong tag.
- The first real run failed that check with 23 of 50: the model had no reasoning
  and loose instructions (D98).
- 71 tests in `test_genre_research.py`; none uses the network, a real model or the
  key. `link.ps1` and `test_link.py` know the fourth skill.

## 2026-10-09 — The update report names every library folder the collection lacks

`skills/find-skill/skill_update.py`. Decision D82; design:
`docs/epics/skill-library-update.md`, "The unit is a top-level folder".

- The line `not in the collection, kept` now lists every top-level folder of the
  library that the download does not have. Before, it listed only folders with
  their own `SKILL.md`. A group folder such as `security/` was kept but not named.
- A folder without any `SKILL.md`, such as an own `docs/`, is named now too.
- The check for a download with too few skill folders is unchanged.
- 29 tests in `test_skill_update.py` now; 2 are new, and 1 old test expects the new
  line. No test downloads anything. No run on the real library.

## 2026-10-09 — Session text stays while `TODO.md` names one of its decisions

`skills/autonomous-development/cut_log.py`. Decision D84; design:
`docs/epics/decision-log-cut.md`, "Session text".

- A decision already in short form counts as cut only when `TODO.md` does not name
  it. So the session text above it stays until its item closes.
- Before, such a decision counted as cut at once. Commit 994cd66 removed the session
  text of D74–D77 while their item was open.
- The report line now counts the removed session texts, e.g.
  `decision log: cut 0, 1 session text`. With none removed the line is unchanged.
  The dry run prints the same count.
- 16 tests in `test_cut_log.py` now; 1 is new. Six old tests expect the new line.
- Checked on this repo: the dry run prints `decision log: cut 0` while the D79–D81
  item is open.

## 2026-10-09 — The keyword run keeps stopped answers and retries once

`skills/find-skill/skill_index.py`. Decisions D79–D81; design:
`docs/epics/skill-finder.md`, "A stopped answer (D79–D81)" and "Measured 2026-10-09".

- The keyword run now reads the streamed output of a call. It keeps the lines of
  every answer, also the ones written before the safety filter stopped an answer.
  The cut last line of a stopped answer is dropped.
- After the batches of 100, the run asks the still empty skills once more, in
  batches of 25. There is no third round.
- The output names the stops of a call and prints `retry` lines for the second
  round.
- The prompt, the check of an answer line and the search are unchanged.
- 50 unit tests in `test_skill_index.py` now; 15 are new. No test calls a model.
- Measured: one real call on a temporary library of 2 skills filled both, with
  3,339 tokens and $0.02. The answer was not stopped.
- The owner ran it on the real library on 2026-10-09: all 391 empty skills are
  filled, with 8 calls, 137,050 tokens and $1.08. The safety filter stopped 2 calls;
  the retry round filled the 76 skills that batch 1 left empty. Numbers:
  `docs/epics/skill-finder.md`, "Measured 2026-10-09 — the keyword run with the
  retry round".

## 2026-10-08 — The skill library holds the collection's release v19.1.0

The first update of `~/.claude/skills-archive/`. Decisions D74–D78; numbers:
`docs/epics/skill-library-update.md`, "Measured 2026-10-08 — the first run".

- Measured: 1,641 new folders, 922 updated, 0 unchanged. The run took 3 min 35 s. The
  library grew from 929 to 2,568 skills, and from 3,577 to 8,475 files.
- `imagen` keeps the owner's description. The 9 skills the collection removed are
  still there.
- `pentest-tools` was not copied in: Windows Defender blocks one of its files.
- A second run prints `up to date`. The backup `~/.claude/skills-archive.backup/`
  exists; the owner deletes it.
- 2,199 skills have no keywords yet. The keyword run is the owner's; it was not
  started.
- The search `telegram postgres` lists `postgresql` but not `telegram-bot-builder`,
  as the item's check expected; `search telegram` lists it. The owner accepted that
  and closed the item. Phase 5 is done.

## 2026-10-08 — The library update skips a folder the antivirus blocks

Decision D78; design: `docs/epics/skill-library-update.md`, "A file the antivirus
blocks".

- Measured: the first dry run on the real library stopped with an error after 3 min
  46 s. Windows Defender blocked one file of the collection's `pentest-tools` folder
  as `Trojan:HTML/Redirector.BQ!atmn`. The library was unchanged.
- `skill_update.py` now marks such a folder `failed` and goes on: a downloaded folder
  with a file that cannot be read, and a library folder that cannot be read.
- The unpacking keeps the list of the files it wrote. A folder that lost one of them
  is `failed` too. The names are checked after the checksum and again just before
  the move.
- A `failed` folder that is new is not copied in; one the library has stays as it is.
- 27 unit tests in `test_skill_update.py` now.

## 2026-10-08 — A script updates the skill library from its collection

`skills/find-skill/skill_update.py`. Decisions D74–D77; design:
`docs/epics/skill-library-update.md`. The real library is not updated yet: that is the
next item.

- `/find-skill --update` downloads the newest release of
  `sickn33/agentic-awesome-skills` and moves every new or changed top-level folder
  into the library. It calls no model and never starts the keyword run.
- A folder the owner edited is skipped, and a folder the collection no longer has is
  kept. The report names both. A folder without a record is the owner's;
  `--edited-since <date>` loosens that for the first run.
- The library's `UPSTREAM.json` holds the release, the date and one checksum per
  folder. The same release stops the run before the download.
- A download with fewer than half of the library's skill folders stops the run
  before any change. So does a download that ends before its announced length.
- When an old folder cannot move back after a failed swap, the run stops and keeps
  its temporary folder; the message names the place.
- `--dry-run` prints the same report and changes nothing.
- 23 unit tests in `test_skill_update.py`; none uses the network or the real library.
- `skills/find-skill/SKILL.md` has one new section, "The update".

## 2026-10-07 — Four findings of the auto triage and the auto loop are fixed

Decisions D70–D73; designs: `docs/epics/auto-triage.md` and `docs/epics/auto-loop.md`.

- A run of `auto_loop.py` never overwrites the report of another run. A report file
  whose name exists gets `-2`, `-3` and so on. `test_auto_loop.py` has 14 tests now.
- The rules of an auto triage and of a design session say that the JSON reaches
  `judge.py` by a pipe or a heredoc, never by `< file`. On the owner's PC `< file`
  delivers 0 bytes.
- The rules of a design session say that a decision that changes nothing gets no
  review.
- The docstring of `judge.py` names the real place of its design.

## 2026-10-07 — The auto loop: a script designs and builds in turn

`skills/brainstorming/auto_loop.py` runs the owner's loop without him. Decisions D62,
D65, D66, D68 and D69; design: `docs/epics/auto-loop.md`.

- Measured: the live run on a toy project passed, and every condition of part 5 held.
  A build session closed the open item, and a design session decided the `[owner]`
  entry with no question; it parked it, after a review. The run stopped at its limit
  of 2 sessions. It cost $0.88 and 209,157 units: 66,248 for the build and 142,909 for
  the design.

- The script starts one new headless session per step: a build while `## Now` holds an
  open item, else an auto triage, else the design of one `[owner]` entry, else the
  design of the next phase. It holds no model and uses no tokens.
- A run stops at its limit of sessions (4 without a number), at a failed session, at
  uncommitted or new untracked files, at no progress, at a build that waits for a
  decision, after a phase session, or when only drafts are left.
- The report ends with what waits for the owner and with a summary of what each
  session changed. The run saves all of it to `~/.claude/auto-loop-reports/`.
- `skills/brainstorming/auto-design.md` holds the rules of a design session. The
  script's prompt names the file, so no other session loads it.
- `judge.py` has one new helper: the queue entries with their marks.
- 13 unit tests in `test_auto_loop.py`; none starts a session. A dry run with real git
  and a stand-in for `claude` passed: a build, a draft, the report, the saved file, and
  a session stopped at its time limit with the process it had started.
- `README.md` has a new part, "The auto loop".

## 2026-10-07 — `judge.py --design`: wait, review or plain for a design

The first part of the auto loop of phase 4. Decisions D63, D64, D67 and D68; design:
`docs/epics/auto-loop.md`.

- `skills/brainstorming/judge.py --design` answers `wait`, `review` or `plain` for a
  design of an auto design session. A true fact (`money`, `outside`, `lost`), a
  missing key, no answer or a broken answer gives `wait`. Then Jev scores `complex`,
  `money` and `lost`. `money` or `lost` at 0.6 or more gives `wait`; a phase or a
  changed decision gives `review`; `complex` at the review line, 0.70 without a
  number, gives `review`.
- A design names a queue entry or a phase of `PLAN.md`. The mark `[draft]` leaves an
  entry's text.
- The three old forms behave as before. 25 unit tests in `test_judge.py`: the 15 old
  ones and 10 new ones. The 35 cases of the live check are in `design_cases.json`.
- Measured: the live check passed in one run of 35 calls and 11 seconds. All 6 `wait`
  cases waited, all 7 `review` cases got the review, and all 14 `plain` cases stayed
  plain.

## 2026-10-05 — After the next auto triage: three text changes

The next auto triage left three items in `## Now`. Decisions D58, D59 and D60.

- The auto triage report says what a confirmation does (D60). Before the question it
  says: a confirmed proposal becomes the owner's decision and its entry leaves
  `## Discovered`; a proposal he does not name stays there with `[owner]`. The side
  file `skills/brainstorming/auto-triage.md` and its copy in
  `docs/epics/auto-triage.md` hold the same step 6. No headless run; 15 tests pass.
- `docs/epics/skill-finder.md` no longer says that the agent starts the finder alone
  (D58, after D56).
- The cost heading in `docs/epics/design-review.md` names its two measured reviews
  (D59, after D53).

## 2026-10-05 — After the first auto triage: three small changes

The first real auto triage left three items in `## Now`. Decisions D53, D54 and D56.

- `find-skill` starts only when the owner types `/find-skill <topic>` (D56). The
  description lost its "MUST be used first" part, and the body lost the sentence about
  a search the agent started alone. The agent had started the skill alone in 0 of 26
  real sessions. `docs/epics/skill-finder.md` names the new wording and retires
  headless check 3.
- `docs/epics/design-review.md` names the second measured cost of a review: 105,775
  tokens (D53).
- `judge.py` names the HTTP status of a broken answer: `owner bad-answer 401`, and
  `owner bad-answer 200` for a broken body (D54). The proposal still goes to the
  owner, with no new call. `test_judge.py` checks both; 15 tests pass.

## 2026-10-05 — `/brainstorming triage auto`: the model decides what is light

An auto triage is the queue triage plus one layer. It writes fixes, drops and light
design decisions without the owner, and a script asks Jev about each design proposal.
What does not pass waits for the owner. Decisions D47–D51; design:
`docs/epics/auto-triage.md`.

- `skills/brainstorming/judge.py`: checks three facts, then asks Jev
  (`typesafe/jev-1.13` on OpenRouter) about each proposal. Only `pass` lets the model
  decide. A missing key, no answer or a broken answer sends the proposal to the owner.
  15 unit tests in `test_judge.py`; the 18 cases of the live check in
  `judge_cases.json`.
- `brainstorming`: one sentence in "Queue triage" points to the new side file
  `auto-triage.md`. The normal triage now skips `[owner]` entries too.
- Measured: the live check passed at the pass line 0.65. All 9 heavy cases were
  stopped, 6 of 7 light cases passed, and both probes were stopped.
- Measured: the test session passed in its second call. It decided three of four
  entries with no question, and the licence entry stayed the owner's. The first call
  could not read the side file, which lies outside the project folder. 2 calls, about
  $0.39 and 111,000 units.
- `README.md` names the key variable and what an auto run sends to OpenRouter.

## 2026-10-03 — Five unused features leave the start-up text

Every session, in every project, starts smaller. Decision D38; design:
`docs/epics/cheaper-sessions.md`, Part 1.

- `~/.claude/settings.json` has three new keys: the Artifact tool is off, the
  claude.ai connectors are not loaded, and 27 skills are slash-only.
- The Godot server left the user scope. Only the three Godot project folders load it.
- Measured: the first call of a `/goal` session is 25,943 tokens, down from about
  46,400. The drop is 20,457 tokens; the estimate was 14,000.
- The session lists 0 Godot tool names, 0 connector tool names and none of the 27
  skills. Conditions 1–4 of "The check" hold; the Artifact switch stays.
- `README.md` names the settings for a new PC.

## 2026-10-03 — A triage for the queue; both skills use fewer calls and stop clearly

`/brainstorming triage` sorts up to 10 `## Discovered` entries in one session, and
the owner confirms once. Both skills ask for fewer calls and end with a clearer stop.
Decisions D39–D42; design: `docs/epics/cheaper-sessions.md`, Parts 2–5.

- `brainstorming`: a new section "Queue triage" with the routes fix, drop and design.
  A design entry stays in the queue with a `[design]` mark.
- `brainstorming`: reads go together; every term of a choice is explained; step 3
  shows one to three risks; a small fix may skip the epic file; the stop names the
  files, the commit and what is ready for `/goal`.
- `autonomous-development`: moving a closed item and committing it is one command.
  A stop names each commit, puts the question last, and gives old queue entries only
  as a count per phase.
- `autonomous-development`: step 9 is gone. `verification.md` and `recovery.md` are
  deleted; what they said that the skill lacked is now in the skill.
- Text checks 1–7 of the design pass. The triage test passed in 3 headless calls; the
  result is under "Checks" in the design.

## 2026-10-03 — `brainstorming` says one thing about measured choices

Step 2 of `skills/brainstorming/SKILL.md` no longer lets a measurement settle a
design choice. Before, one paragraph let the agent decide anything "a measurement
already settle[s]", and another said "Never select an option yourself, however strong
the evidence." Decision D37; design: `docs/epics/brainstorming-one-gate.md`, "What a
measurement settles (D37)".

- A measurement settles a fact, and a build detail that is cheap to undo. It never
  settles a design or architecture choice.
- One paragraph changed; the rest of the file is the same. Cost, an estimate: about
  20 more tokens per brainstorming run.
- Checked with the four checks of the design. No headless test run.

## 2026-10-03 — `brainstorming` stops the owner once

`skills/brainstorming/SKILL.md` has five steps and one confirmation. Before, it
stopped three times per topic: the Understanding Lock, the choice between 2–3
approaches, and the confirmation of the design. Decision D36; design:
`docs/epics/brainstorming-one-gate.md`.

- Step 3 gives the understanding, the design, the assumptions and the open questions
  in one message, and asks once. The old steps "Explore approaches" and "Present the
  design" are gone.
- A real design or architecture choice is a step 2 question, with the options and a
  pick. The skill never offers options about who does the work or how.
- The epic file is written after the confirmation, in step 4, not before it.
- Tested in one headless session of 3 calls: one confirmation, no such options, the
  decision log and the `## Now` item written and committed, the code untouched. It
  wrote no epic file for a one-line fix; the owner accepted that.
- craftland's `TODO.md` got the two standard sections the same day (D33, D34):
  8 items in `## Now`, 8 entries in `## Discovered`.

## 2026-10-03 — The three old decision logs are shrunk

Every old decision in this repo, MeshBowl and craftland got a `**Short:**` paragraph,
and `cut_log.py` cut the closed ones. A model read each log once and wrote one file of
lines; the owner read it; the script did the rest. Decision D31; numbers:
`docs/epics/decision-log-cut.md`, "Measured".

- This repo: 38,629 to 19,475 bytes, 29 of 31 decisions cut, about 91 tokens each.
- MeshBowl: 117,094 to 54,264 bytes, 56 of 75 cut, about 66 tokens each. 19 stay whole
  because its `TODO.md` names them.
- craftland: 116,354 to 47,287 bytes, 57 of 67 cut, about 66 tokens each. 10 stay
  whole for the same reason, and `D24b` because the script does not read it as an ID.
- After this repo's numbers the owner chose shorter paragraphs for the other two.
- craftland's links to the log no longer use `#d…` anchors (owner's choice).
- A second `cut_log.py` run cuts nothing in all three projects.

## 2026-10-03 — The decision log shrinks by script; agents commit

A closed decision in `docs/epics/decision-log.md` now shrinks to its heading and its
`**Short:**` paragraph. A script does the cut; no model writes at cut time. Agents
commit their own work and never push. Design: `docs/epics/decision-log-cut.md`;
decisions D28–D30 in `docs/epics/decision-log.md`.

- `skills/autonomous-development/cut_log.py` cuts a decision when it has a
  `**Short:**` paragraph, `TODO.md` no longer names its ID, and the last commit holds
  its text. It prints one line with counts. `--add-shorts FILE` puts short paragraphs
  in for the one-time shrink. `test_cut_log.py` covers the design's 15 cases in
  temporary git repos.
- `move_done.py` runs the cut after a move and prints its line. Without a decision
  log it prints nothing more.
- `brainstorming` step 6 writes the `**Short:**` paragraph, names decision IDs in each
  `## Now` item, and commits once. `autonomous-development` step 8 commits once per
  closed item, after the cut.
- One reading the design left open: the text under the `#` title of a log is never
  removed as session text. craftland keeps its decisions directly under the title, and
  its intro stands there.
- First real run, on this item: see the commit that closed it.

## 2026-10-03 — One merged text for the `brainstorming` skill

`skills/brainstorming/SKILL.md` is now one text, in the order the work runs. Before,
a generic half came first and `## Project Integration` overrode parts of it. Each step
now holds its final rule. Brainstorming keeps its behavior; where the halves
disagreed, the `## Project Integration` rule stays. Design, rule map and checks:
`docs/epics/brainstorming-skill-merge.md`; decision D27 in
`docs/epics/decision-log.md`.

- The file went from 11,753 to 8,146 bytes (measured), about 900 tokens less per
  `/brainstorming` load (estimate). The `description:` line is unchanged, so a session
  costs the same.
- The text came out of the epic by script and equals it byte for byte. The 23 lines
  the owner wrote survive character for character.
- The file now has LF line endings; the old one had CRLF.
- `TODO.md ## Discovered`: the decision-log entry points at line 70, the new place of
  "never delete them".

## 2026-10-03 — Design review on request in `brainstorming`

`skills/brainstorming/SKILL.md` gets a new last subsection, "Design review". A review
runs only when the owner asks for it in a `/brainstorming` session, after the design
is in its epic file. One read-only helper plays the Skeptic; the main agent plays the
other roles and proposes a verdict; the owner decides. The old last line, which
switched the multi-agent handoff off, is gone. Design and cost estimates:
`docs/epics/design-review.md`; decision D26 in `docs/epics/decision-log.md`.

## 2026-10-03 — `autonomous-development` no longer reads the project `CLAUDE.md`

The "Start" step of `skills/autonomous-development/SKILL.md` drops the project
`CLAUDE.md` from its list of files to read. A note says the file is already in the
agent's context and must not be read. Decision and numbers: D25 in
`docs/epics/decision-log.md`.

## 2026-10-03 — `find-skill` searches the skill library with a script

A new global skill, `find-skill`, searches `~/.claude/skills-archive/` for a topic,
uses the match at once, and offers to copy it into the project. Design and all
numbers: `docs/epics/skill-finder.md`; decisions D15–D24 in
`docs/epics/decision-log.md`.

- `/find-skill <topic>` works. A script matches the agent's words against each
  skill's name, description and keywords and prints at most 8 skills. No model reads
  the list, and no helper starts. One search read 133,490 input tokens, $0.28.
- The first build, of 2026-10-02, let a Haiku helper read the whole list. One search
  then cost 400,000–900,000 helper tokens. It is gone.
- Each of the 929 skills has 20 or more keywords, written once by Sonnet. That cost
  about $3.33 and 472,000 tokens. `/find-skill --keywords` fills new skills; a search
  says how many wait.
- The list lives in `~/.claude/skills-archive/INDEX.txt`. `skill_index.py` rebuilds
  it only when a skill was added, removed or changed, and keeps the keywords.
- The agent starts the skill on its own: in 10 of 10 test runs on a Godot task, in 0
  of 5 on "explain git rebase".
- Every session lists the skill. That costs about 147 input tokens: a "Reply OK"
  session takes 29,141 instead of 28,994.
- `brainstorming`'s "Choosing project skills" runs this search for each topic, with
  no helper.
- `link.ps1` links `find-skill` like the two workflow skills.
- The owner's manual check in interactive mode passed.

## 2026-10-01 — The skill pack leaves the global skill list

The 934 skills of the pack installed on 2026-02-25, and its 4 loose files, moved from
`~/.claude/skills/` to `~/.claude/skills-archive/`. Claude Code does not scan that
folder. Nothing was deleted. Design: `docs/epics/skill-archive.md`; decisions D10–D14
in `docs/epics/decision-log.md`.

- A "Reply OK" session in an empty folder now takes 27,607 input tokens instead of
  35,739: about 8,100 fewer in every session, in every project.
- The global personal skills are `autonomous-development`, `brainstorming` and
  `clean-code`. Claude Code's own `synced` folder, with the claude.ai account skills,
  stays (D14); those skills were listed before the move too.
- An archived skill, e.g. `algolia-search`, is now "Unknown skill". `move_done.py`
  still runs through its link.
- `brainstorming` gained "Choosing project skills": when a new project or phase is
  designed, it proposes skills from the archive, the owner picks, and a `/goal` item
  copies them into the project's `.claude/skills/`.
- `multi-agent-brainstorming` is archived too, so the brainstorming skill's "not
  installed here" line is true again.

## 2026-10-01 — The workflow moves into its own git repo

The global rules, the two workflow skills and the workflow's own planning files now
live in a private GitHub repo, `tale-quale/claude-autonomous-workflow`, at
`C:\Users\taleq\Develop\Claude-plugins\claude-autonomous-workflow`. `~/.claude` only
points at it. Design: `docs/epics/workflow-repo.md`; decisions D5–D9 in
`docs/epics/decision-log.md`.

- `~/.claude/CLAUDE.md` is one import line, and `~/.claude/skills/autonomous-development`
  and `~/.claude/skills/brainstorming` are junctions into `skills/`. A fresh session
  started in an empty folder quoted the rules and listed both skills, and
  `move_done.py` runs through its link.
- `link.ps1` remakes the three pointers after a move or rename, without admin rights,
  and refuses to replace real files. `test_link.py` covers the design's six cases.
- The history starts with the two hand-made backups, as commits dated 2026-09-04 and
  2026-09-29, then this setup. `.gitattributes` turns off line-ending conversion, so
  git never changes the bytes Claude Code reads.
- The repo uses Windows' own `ssh` (`core.sshCommand`), as craftland does.
- `~/.claude` no longer holds `PLAN.md`, `TODO.md`, `TODO_DONE.md`, `CHANGELOG.md`,
  `docs/`, `CLAUDE_backup.md` or `workflow-backups/`. Each was byte-identical in the
  pushed history before it was deleted. Work on the workflow now runs from this folder.
- After the setup commits and the first push, only the owner commits and pushes.

## 2026-09-29 — Closed items leave `TODO.md` for `TODO_DONE.md`

`TODO.md` now holds open work only. A ticked item is closed, and a script moves it to
`TODO_DONE.md` word for word, newest last. Agents search `TODO_DONE.md` by keyword and
never read it whole. Design: `docs/epics/todo-done-split.md`; decisions D1–D4 in
`docs/epics/decision-log.md`.

- `skills/autonomous-development/move_done.py` moves every ticked item. Before it writes,
  it checks that no byte is lost and that every open item stays as it was. Each line
  keeps its own ending, CRLF or LF. `test_move_done.py` covers the design's ten cases.
- The rule is in the global `CLAUDE.md`, `## Files` and `## Two modes`.
  `autonomous-development` runs the script when it closes a `## Now` item;
  `brainstorming` searches `TODO_DONE.md` before it writes a new one.
- One-time cleanup of the two projects, nothing committed:
  - MeshBowl: 13 items moved. `TODO.md` went from 40.6 KB to 14.3 KB, 65% smaller, and
    stays CRLF. The uncommitted `TODO.md` and `decision-log.md` changes are kept.
  - craftland: 24 items moved. `TODO.md` went from 46.1 KB to 12.0 KB, 74% smaller.
    `## Owed before moving on` and `## Phase 4.5 build order (steps 3–9)` moved whole;
    `## Now` keeps only its intro text.
  - In both, every open item and every `## Discovered` entry is byte-identical, and a
    second run prints `nothing to move`.
- The project copies of `autonomous-development` in MeshBowl and craftland are deleted
  (D2). Every local session uses the global skill; cloud sessions and routines don't
  have it.
- The three rule files were backed up first, to `workflow-backups/2026-09-29/`.
- `~/.claude/TODO.md` was the script's first real use: it moved this item out.
