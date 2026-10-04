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
  [workflow-repo](docs/epics/workflow-repo.md) · done 2026-10-01
- The skill pack leaves the global skill list; brainstorming picks each project's
  skills — [skill-archive](docs/epics/skill-archive.md) · done 2026-10-01
- `/find-skill`, or the agent on its own, finds a library skill and uses it at once —
  [skill-finder](docs/epics/skill-finder.md) · done 2026-10-03
- A closed decision shrinks to one short paragraph in the decision log, cut by a
  script; agents commit their own work, without push —
  [decision-log-cut](docs/epics/decision-log-cut.md) · script and skill texts
  built 2026-10-03; the one-time shrink of the old logs is open

**Done when:** `TODO.md` in every project holds no closed items, and still holds
none after each `/goal` run; every session loads the global rules and both skills
from the workflow repo.
