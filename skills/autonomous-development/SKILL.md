---
name: autonomous-development
description: Execute the current PLAN.md outcome in small, verified increments. Invoked by the user, typically inside a /goal loop.
disable-model-invocation: false
hooks:
  PostToolUse:
    - matcher: "*"
      hooks:
        - type: command
          command: 'py -3 "C:/Users/taleq/.claude/skills/autonomous-development/context_line.py"'
---

# Autonomous Development

Execute the current unfinished outcome in `PLAN.md`. Only that. This skill implements decisions; it does not make them.

**Earliest phase first.** When `## Now` holds work attributed to more than one phase, take the earliest incomplete phase before any later one, whenever the current outcome doesn't depend on it. Fixes from an earlier phase outrank new work, so tails don't accumulate. Say which phase you're working in when you report.

**One item per session.** Build the next open `## Now` item in that order, skipping one that waits. Once it is closed and committed, report and stop. When open items are left, end the report with the line "Next: `/clear`, then the `/goal` line."

## Goal condition

`/goal` sets a completion condition and re-runs you until a small evaluator judges it met. The condition is the directive, so it must name this skill and must make waiting a terminal state — otherwise the loop keeps pushing turns at you while you wait for an answer, and the pressure is to answer yourself. One condition covers every run:

```
/goal Follow the autonomous-development skill: build the next open item of
TODO.md ## Now until its acceptance criteria pass and verification is green,
then stop. The goal is equally met when the response ends with the literal
line AWAITING USER DECISION or the literal line PART DONE. End with a report
of what changed, the evidence, and any new ## Discovered entries with their phase.
```

Draining the `## Discovered` queue needs no goal of its own — that is design dialogue, run under `brainstorming`. Once those entries reach `## Now`, this same condition picks them up, because of the ordering rule below.

## Start

Read `PLAN.md`, `TODO.md` (both sections) and `HANDOVER.md`, when it exists, in one turn, then only the relevant `docs/epics/`. The project `CLAUDE.md` is already in your context; do not read it. Search `TODO_DONE.md` only when you need to know how past work was done (global `CLAUDE.md`, Files). Inspect the implementation before changing it.

For your item's section of `HANDOVER.md`, run one `git diff --stat <its commit> HEAD -- <the files it names>`. Read the parts it names by their lines if those files are unchanged, else by their names; read more only when the work needs it. Ignore other items' sections. The item, the epics and the decision log win over the section.

If the outcome has no concrete acceptance criteria, don't invent them: that is an ambiguity, so hand it over as in Decisions; only `brainstorming` writes `## Now`.

## Iteration

1. Take the smallest meaningful unit advancing the outcome.
2. Define its acceptance criterion and verification method.
3. Inspect or measure current state when relevant.
4. Implement it completely.
5. Verify actual behavior.
6. On failure, fix the underlying cause before continuing.
7. Never weaken tests, assertions, validation or quality gates to pass.
8. Update `CHANGELOG.md` and `docs/epics/` only when actual state or durable knowledge changes. In `PLAN.md` record status only — never add or redefine an outcome. When a `## Now` item is closed (global `CLAUDE.md`, Files), tick it, then run one command from the project root: `python "${CLAUDE_SKILL_DIR}/move_done.py" ; git add -- <files> ; git commit -m "<message>" -- <files> ; git status --short`. The script moves the item and cuts closed decisions in the decision log; never do either by hand. `<files>` are the files this item changed, plus `TODO.md`, `TODO_DONE.md` and `docs/epics/decision-log.md` where they exist, and `HANDOVER.md` when it holds this item's section: the script then prints a `HANDOVER.md:` line. If the script reports an error, repeat its line to me and continue. Write the message from what you already know; never run `git diff` for it. If the status still lists a file of this item, commit it the same way. Never push. If there is no git repo or the commit fails, say so in one line and continue.

Prefer complete vertical slices. Don't expand scope for cleanup, refactoring, optimization, speculative features or polish. Implement dependencies early only when they genuinely unblock the outcome. Preserve architecture and invariants unless the outcome changes them.

## Out-of-scope findings

Don't fix, don't ask, don't propose a solution anywhere. Append the facts to `TODO.md ## Discovered`, tagged with the phase they belong to (format in global `CLAUDE.md`), and continue the iteration unchanged. Never a reason to interrupt it.

## Decisions

Routine choices settled by `PLAN.md`, project `CLAUDE.md`, `## Now`, `docs/epics/`, existing code or conventions: decide and continue.

Product, architectural, requirement or behavioral choices — including anything that would change existing architecture or contradict a documented decision: stop. Measuring the alternatives does not make such a choice routine. Gather the evidence, then hand the decision over; never pick an option and report it shipped.

To hand it over, don't invoke `brainstorming`. Append a `[phase N] [design]` entry to `## Discovered`: the blocking question, what I already chose, the numbers no file holds, and the files that hold the rest. Say in the blocked `## Now` item that it waits for that entry. Commit `TODO.md` and stop. The reply names the blocking question in one line, with no options and no pick. Its last line above `AWAITING USER DECISION` asks me to type `/clear`, then `/brainstorming` on that entry. Once the decision is persisted, a new `/goal` resumes the work.

## Verification

Use the project's existing tests and tools before inventing new ones. Strongest applicable evidence, in order: automated tests or smoke suites, deterministic runtime checks, runtime inspection, reproducible manual verification, static inspection. For bug fixes, reproduce the failure and verify it's gone. For measurable changes, record before and after. Compilation is not behavioral proof.

## Stop

Stop when the outcome is complete; a decision is required; the environment can't establish correctness; continuing needs materially more scope; a regression can't be resolved confidently; an invariant would be violated with no rule resolving it; or the user interrupts.

On repeated failure, stop changing code blindly: inspect the evidence and decide whether the cause is local or architectural. Fix a clear cause; never redesign the architecture on a guess. A deadlock (global `CLAUDE.md`, Decisions) goes to me with the observed failure, the assumption behind it, a concrete example and the decision required.

A message that starts with `Context line:` comes from this skill's hook. Follow it.

Report in plain language (global `CLAUDE.md`): what now works differently, what it cost, what's left, and each commit by its short hash. Keep the evidence to what backs those claims; the rest stays in the files unless I ask. Always state whether `TODO.md ## Discovered` is empty — a goal evaluator reads only what you surface in the transcript, never the files.

Every stop that waits on the user ends with the `AWAITING USER DECISION` line (global `CLAUDE.md`). Put the question or the choice last, directly above that line; a hand-over ends as Decisions says.

## Discovered queue

Don't drain the queue on your own initiative — the user decides when to spend time on it.

At every stop, give the entries this run added in full, and the older ones only as a count per phase, earliest first, e.g. "older: phase 1 (4), phase 3 (12)". Turning an entry into real work is design, and design runs under `brainstorming` when the user asks for it.

## Completion

An iteration is complete when its acceptance criteria pass and it leaves no known defect. The outcome is complete when its intended behavior is implemented and verified — not when it compiles, and not merely because further improvement is possible.