# Plan

The global workflow: `CLAUDE.md` and the `brainstorming` and
`autonomous-development` skills. Two alternating modes — `/brainstorming`
decides, `/goal` executes — at the lowest token cost that keeps them reliable.

Decisions and their reasons live in `docs/epics/decision-log.md`. This file is the roadmap only.

---

## Phase 1 — Lean workflow files · done 2026-10-07

- [todo-done-split](docs/epics/todo-done-split.md)
- [workflow-repo](docs/epics/workflow-repo.md)
- [skill-archive](docs/epics/skill-archive.md)
- [skill-finder](docs/epics/skill-finder.md)
- [decision-log-cut](docs/epics/decision-log-cut.md)

## Phase 2 — Cheaper sessions · done 2026-10-03

- [cheaper-sessions](docs/epics/cheaper-sessions.md)

## Phase 3 — Fewer stops for the owner · done 2026-10-05

- [auto-triage](docs/epics/auto-triage.md)

## Phase 4 — The loop runs without the owner · done 2026-10-07

- [auto-loop](docs/epics/auto-loop.md)

## Phase 5 — A current skill library · done 2026-10-08

- [skill-library-update](docs/epics/skill-library-update.md)

## Phase 6 — Genre research for mobile projects · done 2026-10-11

- [genre-research](docs/epics/genre-research.md)

## Phase 7 — The loop runs until a plan limit · done 2026-10-26

- [auto-loop-unattended](docs/epics/auto-loop-unattended.md)
- [auto-loop-manual](docs/auto-loop-manual.md)
- [limit-resume](docs/epics/limit-resume.md)
- [waits-list](docs/epics/waits-list.md)

## Phase 8 — Smaller build sessions · done 2026-10-26

- [one-item-sessions](docs/epics/one-item-sessions.md)

## Phase 9 — The loop keeps to the owner's plan · done 2026-11-01

- [loop-order](docs/epics/loop-order.md)

## Phase 10 — Fable designs on a Max plan · done 2026-12-19

- [fable-designs](docs/epics/fable-designs.md)

## Phase 11 — Checked facts, less waste · done 2026-12-22

- [workflow-audit](docs/epics/workflow-audit.md)

## Phase 12 — Roles look at a new design · done 2026-12-27

- [role-proposal](docs/epics/role-proposal.md)
- [roles-in-loop](docs/epics/roles-in-loop.md)
- [roles-line-place](docs/epics/roles-line-place.md)

## Phase 14 — The owner watches a run without tokens

A second terminal shows live what the running session does. No model reads the run.

- `watch_loop.py` follows the loop's report and the worker's transcript, and prints
  report sentences, the worker's text, tool calls, failures, commits and a status
  line, in three levels with colours — [loop-viewer](docs/epics/loop-viewer.md)

**Done when:** both test files pass, and the owner watched one real run with it —
[loop-viewer](docs/epics/loop-viewer.md), "Proof".

## Phase 15 — Manual sessions keep off a running loop · done 2026-12-29

- [loop-lock](docs/epics/loop-lock.md)

## Phase 16 — Do new tests guard their change? · done 2026-12-29

- [agent-skills-ideas](docs/epics/agent-skills-ideas.md)
