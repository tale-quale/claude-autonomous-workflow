# Plan

The global workflow: `CLAUDE.md` and the `brainstorming` and
`autonomous-development` skills. Two alternating modes — `/brainstorming`
decides, `/goal` executes — at the lowest token cost that keeps them reliable.

Decisions and their reasons live in `docs/epics/decision-log.md`. This file is the roadmap only.

---

## Phase 1 — Lean workflow files · in progress

Agents read only what the current step needs.

- Closed items leave `TODO.md` for `TODO_DONE.md`, moved by a script; MeshBowl and
  craftland cleaned up once — [todo-done-split](docs/epics/todo-done-split.md) · done 2026-09-29
- The workflow lives in its own private git repo, and `~/.claude` points at it —
  [workflow-repo](docs/epics/workflow-repo.md)

**Done when:** `TODO.md` in every project holds no closed items, and still holds
none after each `/goal` run; every session loads the global rules and both skills
from the workflow repo.
