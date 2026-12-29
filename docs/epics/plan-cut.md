# A done phase in `PLAN.md` shrinks to its heading and its links

Status: decided by the model, 2026-12-29.

Phase 1. Finding of 2026-12-29: `PLAN.md` has 163 lines. The global `CLAUDE.md` says
under 150.

## The problem

- Every build session reads `PLAN.md` whole. Today that is 7,979 bytes, about 2,000
  tokens (an estimate: 4 bytes per token).
- Each new phase adds about 10 lines. 14 of the 15 phases are done.
- D199 (2026-12-23) removed the "Done when" paragraph of done phases, by hand. Six days
  later the file is over the limit again. Phases 12, 15 and 16 are done and still have
  the paragraph: nobody applies the rule. Applied now, it gives 155 lines. That is still
  too many.

So the rule of D199 is too weak, and a rule that a model applies by hand is not applied.

## The design

### The rule (D218)

A phase whose heading says `· done` keeps two things:

1. its heading, with the date;
2. its links, as a list with one link per line.

Its goal sentence, its outcome text and its "Done when" paragraph leave. An open phase
stays whole. The text above the first phase stays whole.

Before:

```
## Phase 7 — The loop runs until a plan limit · done 2026-10-26

A run goes on without the owner until a limit of his plan, and he can read what it did.

- `auto_loop.py` gets effort options, live progress in plain sentences, the owner's
  step order, blocked builds and plan-limit stops —
  [auto-loop-unattended](docs/epics/auto-loop-unattended.md),
  manual: [auto-loop-manual](docs/auto-loop-manual.md) · done 2026-10-26
- … two more outcomes, 4 lines
```

After:

```
## Phase 7 — The loop runs until a plan limit · done 2026-10-26

- [auto-loop-unattended](docs/epics/auto-loop-unattended.md)
- [auto-loop-manual](docs/auto-loop-manual.md)
- [limit-resume](docs/epics/limit-resume.md)
- [waits-list](docs/epics/waits-list.md)
```

Where the removed content lives: the heading names the phase, each epic holds its
design, `CHANGELOG.md` holds what was built, and git history holds the old text.

Expected size: about 85 lines and about 1,000 tokens (estimates; the build writes the
real numbers under "Result"). This repo has 23 links in 14 done phases. A done phase
then costs about 5 lines, so the file reaches 150 lines after about 13 more phases.
Then the owner needs a new rule; the script says so in one line.

### The script (D219)

A new file `skills/autonomous-development/cut_plan.py`, built like `cut_log.py`.
`move_done.py` calls it at the place where it calls `cut_log.cut`. So the cut runs when
a build session closes an item. It costs no model tokens.

`cut(root, dry_run=False) -> (code, line)`:

- No `PLAN.md` in the project: code 0, no line.
- A phase is a `## ` heading and the lines up to the next `## ` heading or the file's
  end. It is done when its heading ends with `· done` or with `· done <date>`, the
  date as `2026-12-29`. A heading such as "… · done and open items" is not done.
- The links of a phase: every `[text](target)` in its body, in order. A target that
  comes twice counts once; its first text wins.
- The new body: a blank line, one line `- [text](target)` per link, a blank line. The
  last phase of the file gets no blank line at its end.
- A done phase with no link stays as it is.
- A done phase whose body already has the new form stays as it is. A second run changes
  nothing.
- Guard: a phase is cut only when the committed `PLAN.md` (`git show HEAD:PLAN.md`)
  holds every line of its body. So git can always give the removed text back. No git
  repo, or no committed `PLAN.md`: nothing is cut. The compare leaves out the line
  endings and the spaces at a line's end: with `core.autocrlf` git gives LF for a file
  that has CRLF on disk.
- The file keeps its line endings. The write goes through a temporary file, as in
  `cut_log.py`.
- The line it prints, in ASCII only: `PLAN.md: cut 3 done phases, 163 to 85 lines`.
  With nothing to cut: no line. When the file still has 150 lines or more, it adds
  `PLAN.md has 152 lines; the rule says under 150`.
- `--dry-run` of `move_done.py` cuts nothing, as it does for the decision log.

The build skill, `skills/autonomous-development/SKILL.md`, step 8. One sentence changes:

- Old: "The script moves the item and cuts closed decisions in the decision log; never
  do either by hand."
- New: "The script moves the item, cuts closed decisions in the decision log and cuts
  done phases in `PLAN.md`; never do any of these by hand."

This adds about 8 tokens to the skill text.

### What it does not do

- It does not cut an open phase, and it does not judge whether a phase is done. The
  heading says so.
- It does not move text to another file.
- It does not change the limit of 150 lines.

## Edge cases

- A phase that this session marked done is cut one item later. The session changes
  lines of the body when it marks the phase, e.g. `· done <date>` on an outcome line.
  The guard does not find those lines in git yet. The next closed item cuts the phase.
  The last phase of a finished project is never cut; that costs about 5 lines once.
- The owner edited a done phase and did not commit. The guard leaves that phase alone.
- Other projects use the same global script. Their `PLAN.md` is cut too, at their next
  closed item, and only in phases whose heading says `· done`. Counted 2026-12-29 in
  the 13 other plans under `Develop/`: `pdf2excel` has 1 done phase with links, of the
  same shape as here; the `-local-64k` copy of this repo has 11; `MeshBowl` has 5 done
  phases with no link, which stay as they are; 10 plans have no done heading.
- All text under a done heading, up to the next `## ` heading, is the body of that
  phase. Notes with no heading of their own after the last phase leave with it. A
  `## ` line inside a code block counts as a heading. No plan has either today.
- Only links of the form `[text](target)` are kept. A file name in backticks or a
  reference-style link leaves with the text. The script does not check that a target
  exists.
- A project that wants to keep the text of a done phase has no switch for it. The
  text belongs in the phase's epic or in `CHANGELOG.md`.
- An outcome line inside an open phase says `· done 2026-…`. It is not a heading, so
  nothing happens.

## Testing

`skills/autonomous-development/test_cut_plan.py`, with temporary git repos as in
`test_cut_log.py`:

1. A done phase with text and links becomes heading and link list; an open phase next
   to it is byte-equal.
2. A target twice gives one link, with its first text.
3. A done phase with no link is unchanged.
4. A second run changes no byte.
5. An uncommitted line in a done phase: that phase is unchanged, other phases are cut.
6. No git repo: nothing is cut. No `PLAN.md`: code 0.
7. CRLF line endings stay CRLF. A file with CRLF on disk and LF in git is cut.
8. The line for 150 lines or more appears, and only then.
9. `move_done.py` calls the cut after a move, and not with `--dry-run`.
10. A heading with `· done` in its middle is not cut. A done phase at the file's end is
    cut, and the file ends with one line end.

Proof on this repo: the build session closes its own item, so the script cuts this
repo's `PLAN.md`. Then `PLAN.md` has under 150 lines, every phase heading is still
there, and phase 14 is unchanged. The build writes the lines and bytes, before and
after, under "Result" in this file.

## Result

Built 2026-12-29. The script cut this repo's `PLAN.md` when the item of this epic was closed.

| | Lines | Bytes | Tokens (4 bytes each, an estimate) |
|---|---|---|---|
| Before | 163 | 7,979 | about 2,000 |
| After | 85 | 2,880 | about 700 |

14 done phases were cut. All 15 phase headings and the text above them are unchanged,
phase 14 is byte-equal, and a second run changed no byte. The warning for 150 lines or
more also comes when nothing is left to cut, because then only a new rule helps.

## Assumptions

- The goal sentence of a done phase is not needed in the plan. The heading says enough.
- The owner's other projects write a done phase the same way, `## … · done <date>`.
- A link list is enough for a session that needs the history of a phase; it then opens
  the one epic.
- 4 bytes per token is close enough for the size estimates.

## Risks

- A done phase holds a fact that stands nowhere else. Checked against this file: every
  outcome line of phases 1–12, 15 and 16 names an epic that holds the same text in
  full. Git history keeps the rest.
- The cut runs in other projects with no owner's look at it. The guard keeps the text
  in git: `git log -p -- PLAN.md` shows it. Put back into a done phase, it is cut again
  at the next closed item; the rule is meant, it is not a fault to revert.
- The owner reads the plan too. A done phase now shows slugs, not sentences. For the
  sentences he opens `CHANGELOG.md` or the epic.

## Not picked

- A limit higher than 150 lines: every build session reads the file whole.
- A file of its own for done phases: one more file to keep, and D199 rejected it.
- A rule that the model shortens done phases by hand: D199 was such a rule, and three
  phases missed it in six days.
- Keeping the goal sentence: the file would have about 125 lines and pass 150 again
  after a few phases.
- All links of a phase on one wrapped line: about 5 lines fewer in the whole file, but
  the script needs wrap rules, and the review found the example against its own rule.

## The review

One Skeptic helper, effort high, 2026-12-29. Verdict of the Arbiter: REVISE, applied.

| # | Objection | Outcome |
|---|---|---|
| 1 | A link does not prove that the content lives elsewhere; other projects were not checked | Accepted in part: the other plans are counted now ("Edge cases"). One foreign phase is cut, and it has the same shape. The text stays in git |
| 2 | `git revert` also reverts the build, and restored text is cut again | Accepted: the false sentence about revert is gone; "no switch" is a written limit |
| 3 | With `core.autocrlf` the guard never passes; `→` may fail on a Windows console | Accepted: the compare leaves out line endings, test 7 covers it, the line is ASCII. This repo has `autocrlf` true, and `TODO.md` is CRLF |
| 4 | Notes after the last phase and `## ` in a code block | Rejected as a change, written as a limit: no plan has either, and the guard keeps the text in git |
| 5 | `· done` as a substring; an open outcome under a done heading | First half accepted: the heading must end with it. Second half rejected: the heading is the status |
| 6 | The guard looks at the whole file, and it blocks a phase marked done in this session | First half rejected: the guard has to prove that git holds the line, no more. Second half accepted as written behaviour: the cut comes one item later |
| 7 | The example breaks the wrap rule | Accepted: one link per line, no wrap rule |
| 8 | Labels, other link forms and dead links | Rejected as a change, written as a limit |
| 9 | The saving is not measured; the warning will come back | First half accepted: the build writes the real numbers. Second half rejected: the warning then is the wanted signal |
| 10 | A model's decision reaches every project at once | Rejected: the count shows two other plans with a change, both of the same shape, and every cut is in git |

Constraint Guardian: 0 model tokens per run, about 8 tokens more skill text, about
1,000 tokens less at each build start. No objection. User Advocate: the owner loses
the plain sentences of done phases in the plan; written under "Risks".
