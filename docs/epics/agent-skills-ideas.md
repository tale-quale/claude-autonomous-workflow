# What the workflow takes from `addyosmani/agent-skills`

Status: decided by the owner, 2026-12-29. Reviewed the same day: REVISE (D217).
Decisions: D214 to D217.

The owner asked for a comparison of this workflow with
https://github.com/addyosmani/agent-skills (MIT, read at commit `702dac3`, 2026-12-22),
and for the best ideas to take.

## Part 1: the comparison

**What was read.** 17 process skills whole, with their code examples cut by a script;
the 10 commands; three of the five reviewer agents; the hook guides; the guides for
skill structure, agents and orchestration; the test guide in part. The 9 web skills
(accessibility, API design, browser testing, CI, deprecation, frontend, observability,
performance, security) were read as names, descriptions and headings only.

**Nothing needs copying.** The library `~/.claude/skills-archive/` already holds 25 of
the 26 skills under the same names. Only `accessibility-engineering` is missing.
`/find-skill` reaches them.

**How the two work.**

- Their repo: 26 skills along one path: define, plan, build, verify, review, ship. A
  person starts each step with a command. The rules are prose; every skill ends with a
  table of excuses and answers, a list of warning signs and a checklist. Five reviewer
  agents give a second look at built code; `/ship` starts three of them at once.
- This workflow: two modes, files as the one truth, scripts for mechanical work, and a
  loop that runs alone. Token cost is measured.
- Shared already: one question at a time, listed assumptions, an explicit confirm,
  small items with acceptance criteria, findings noted and not fixed, a stop for what
  git cannot undo, no helper that starts helpers.
- Cost, estimated from file sizes at 4 bytes per token: one feature on their full path
  loads about 29,000 tokens of instructions (8 skills, 116,637 bytes). The two skills
  here are about 5,000 tokens (20,260 bytes).
- The one gap: their path looks at built code a second time. This workflow reviews
  designs, never code. A build's only proof is tests that the same agent wrote.

**Not taken, with the reason (D214).**

| Idea of the repo | Why not |
|---|---|
| The session-start text `using-agent-skills` | About 2,700 tokens in every session. Their own hook file says not to use it on Claude Code |
| Tables of excuses, warning signs and checklists in the two skills | About 600 tokens per skill in every session (estimate), no measured gain |
| `SPEC.md`, `tasks/plan.md`, `tasks/todo.md` | The same job as the epics, `PLAN.md` and `## Now` |
| A code review by new helpers after each build (`/review`, `/ship`) | A helper loads 15,000 to 30,000 tokens before it reads anything; `/ship` starts three. The owner can run Claude Code's own `/code-review` by hand |
| The Skeptic on another model than the designer | It would reopen D152 to D156, and a fair test needs many costly runs. Not asked for |
| Each item names its files, and a script counts them | It belongs to the parked long-builds entry of phase 8, not to this session |

## Part 2: the guard for weaker tests is not built (D215)

**The idea**, from their skill `constraint-driven-development`: an agent with a failing
test can delete the test, mark it skipped or remove a check. A script reads a build's
diff and names such moves. The build skill forbids them in words only.

**The design that was reviewed.** A script `build_guard.py` counts, per test file,
removed and added test functions, check lines and skip marks. The loop runs it after
each build, says a `Warning:` sentence for a file with fewer checks, and writes a
`## Discovered` entry that the triage judges.

**Measured, 2026-12-29**, on the git history of the owner's 11 local projects with
tests. 646 commits touch test files.

| Rule | Commits flagged | Of them with fewer checks | With new skip marks only |
|---|---|---|---|
| Sum over the whole commit | 47 | 16 | 31 |
| Per test file | 61 | 31 | 30 |

The 31 commits with fewer checks were listed with the names of their removed tests.
About 27 are planned: the removed tests match the commit's title, for example "Remove
one-color generation (D25)". About 4 are unclear from the names; one of them is most
likely a move to another file. None shows a test that was removed to hide a failure.
The diffs themselves were not read.

**So:** no proven case in 646 commits. A warning would be planned about 27 times in 31,
and the owner could only ignore it or pay a session to judge it.

**The way back.** When a real case of a weakened test is seen, this part is the start
of a new design. The count can be repeated in a minute with `git log -p` and a short
script over the test files.

## Part 3: the red-first measurement (D216)

**The question.** When a build adds tests, do they depend on the build's code? A new
test that also passes on the code from before the build proves nothing about the
change. The repo's skill `test-driven-development` answers with a rule: a new test must
fail once before the code makes it pass. That rule would be text in every build
session. So the size of the problem is measured first, by a script, with no model.

**The script**: `docs/epics/red-first-measure.py`, committed beside this file, so the
numbers can be made again. It has no test file of its own.

**The projects**: this repo, and `outer_audit_tool`
(`C:/Users/taleq/Develop/Cybersecurity/outer_audit_tool`). Each is only read.

**The commits.** Per project, the newest 30 commits of the current branch, merges left
out, that add at least one new test function and change at least one `.py` file that is
no test file. A test file is a `.py` file named `test_*.py` or inside a folder `tests`.

**A new test function** is a function or method whose name starts with `test`, found
with Python's `ast`, that the test file has at the commit and does not have at the
commit's parent. In a file that is new in the commit, every test function is new. A new
function whose body is the same (`ast.dump`) as the body of a test function that left
any test file in the same commit is a renamed test: it is not run, and it is counted as
"renamed".

**Per commit:**

1. Unpack `git archive <commit>~1` into a new temp folder.
2. Put the commit's test files on top, each from `git show <commit>:<path>`.
3. Prove that the code under test loads from the temp folder: with the run's
   interpreter and folder, import one project module and compare its `__file__` with
   the temp folder. For this repo the module is the first changed non-test `.py` file
   of the commit, imported from its own folder. For `outer_audit_tool` it is `checkup`.
   When this fails for a commit, the commit is counted as "not measured". When it fails
   for the first 3 commits of a project, the project is not measured, and the result
   says so.
4. Run only the new test functions, in the temp folder, at most 120 seconds for the
   commit. This repo: `python -m unittest -v <module>.<Class>.<test> …` from the test
   file's folder. `outer_audit_tool`: its own `.venv/Scripts/python.exe -m pytest -q -rA
   --tb=no -p no:cacheprovider <test ids>` from the temp folder's root. No option turns
   the live tests on.
5. Give each new test function one result: **passed**, **failed** (an assertion),
   **error** (another exception, or the time limit), **did not load** (the test file
   could not be imported or collected), or **skipped**.
6. Delete the temp folder.

**The result** goes into "Result" below: per project the count of commits measured and
not measured, of new test functions, of renamed ones, and of each of the five results;
then the list of the tests that passed on the old code, each as `<commit> <subject> —
<test id>`, at most 40 lines per project and the count of the rest.

**How to read it.** This is the model's reading, not a decision.

- A low count of "passed" says that new tests already depend on their change. Then the
  rule is not needed. This answer is clear.
- A high count is a hint only. A test that passes on old code is sometimes wanted, for
  example a test that pins behaviour before a change. The list shows which they are.
- "Did not load" and "error" look red and prove little: a test that imports a module
  born in the same commit cannot load on the old code. They are counted apart.
- Accepted limits: Python projects only, no Godot project; old tests run with today's
  interpreter and today's installed packages; a commit that holds only tests is left
  out; a changed test with an old name is not seen.

**After the numbers** the owner decides in a `/brainstorming` session whether the build
skill gets a red-first rule. The measurement adds no rule.

### Result

Not measured yet. Item 16.1 fills this part.

## The review, 2026-12-29 (D217)

The reviewed draft held Part 2 as a design to build, with the triage entry, and Part 3.

| # | Objection of the Skeptic | Outcome |
|---|---|---|
| 1 | Triage has little to judge with; a wrong "fix" makes a build restore tests of a removed feature; a "design" route costs a full design session that the estimate left out | Accepted |
| 2 | The guard rests on zero proven cases of harm | Accepted. The list of the 31 commits confirmed it. The reason why Part 2 is not built |
| 3 | The judged session writes the commit title that goes into `TODO.md`; a title with `[draft]` would hide the entry | Accepted |
| 4 | Open details: where a pattern matches in a line, renames, the phase of the entry, a failed commit | Accepted |
| 5 | Cheap tricks pass, such as a commented-out test; "flagged none" then reads as proof | Accepted |
| 6 | A project whose tests fit no name rule is never checked, and no sentence says so | Accepted |
| 7 | Weak tests left uncommitted escape the check | Rejected: the loop fails a session that leaves uncommitted changes |
| 8 | The loop's own commit of `TODO.md` is a new failure point | Accepted. Today the loop writes only its report |
| 9 | The red-first sample is biased: a renamed test counts as new, a test that cannot load looks red, no Godot project, no threshold | Accepted in part: renamed tests are left out; the other limits are written down in Part 3 |
| 10 | The measurement script is thrown away, and "120 seconds" is unclear | Accepted: the script is committed, and the limit is per commit |
| – | The manual text of the guard may cost tokens in sessions | Rejected: no skill or rule file names the manual |

Constraint Guardian: four build sessions and a triage cost with no upper limit, for no
measured gain. User Advocate: a warning that is planned 27 times in 31 teaches the owner
to ignore it, and a skip note gives him nothing to act on.

The helper used about 28,000 tokens.
