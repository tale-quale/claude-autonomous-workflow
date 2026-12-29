# Plan

The global workflow: `CLAUDE.md` and the `brainstorming` and
`autonomous-development` skills. Two alternating modes — `/brainstorming`
decides, `/goal` executes — at the lowest token cost that keeps them reliable.

Decisions and their reasons live in `docs/epics/decision-log.md`. This file is the roadmap only.

---

## Phase 1 — Lean workflow files · done 2026-10-07

Agents read only what the current step needs.

- Closed items leave `TODO.md` for `TODO_DONE.md`, moved by a script; MeshBowl and
  craftland cleaned up once — [todo-done-split](docs/epics/todo-done-split.md) · done 2026-09-29
- The workflow lives in its own git repo (public since 2026-12, D201), and `~/.claude` points at it —
  [workflow-repo](docs/epics/workflow-repo.md) · done 2026-10-01
- The skill pack leaves the global skill list; brainstorming picks each project's
  skills — [skill-archive](docs/epics/skill-archive.md) · done 2026-10-01
- `/find-skill` finds a library skill and uses it at once; the agent's own start
  goes (D56) —
  [skill-finder](docs/epics/skill-finder.md) · done 2026-10-03
- A closed decision shrinks to one short paragraph in the decision log, cut by a
  script; agents commit their own work, without push —
  [decision-log-cut](docs/epics/decision-log-cut.md) · done 2026-10-03

## Phase 2 — Cheaper sessions · done 2026-10-03

Every call sends the whole context again, so the start-up text, the calls and the
sessions get smaller.

- Five unused features leave the start-up text of every session —
  [cheaper-sessions](docs/epics/cheaper-sessions.md), Part 1 · done 2026-10-03
- A triage sorts small queue entries in one session; both skills use fewer calls and
  stop with a clear question — [cheaper-sessions](docs/epics/cheaper-sessions.md),
  Parts 2–5 · done 2026-10-03

## Phase 3 — Fewer stops for the owner · done 2026-10-05

The model decides what is small and easy to undo; the owner decides the rest.

- `/brainstorming triage auto` writes fixes, drops and light design decisions without
  the owner; a script asks Jev about each design proposal, and what does not pass
  waits for him — [auto-triage](docs/epics/auto-triage.md) · done 2026-10-05

## Phase 4 — The loop runs without the owner · done 2026-10-07

A script designs and builds in turn. The owner is asked only for what git cannot undo,
and he reads a new phase before it is built.

- `auto_loop.py` runs build, triage, design and phase sessions in turn, each new and
  headless; a design that spends money, reaches outside the project or loses data
  waits as a draft, and Jev picks the designs that get the Skeptic review —
  [auto-loop](docs/epics/auto-loop.md) · done 2026-10-07

## Phase 5 — A current skill library · done 2026-10-08

The library follows its source collection, and the owner's own changes survive.

- `/find-skill --update` downloads the collection's newest release into the library
  and keeps every folder the owner edited or the collection removed —
  [skill-library-update](docs/epics/skill-library-update.md) · done 2026-10-08

## Phase 6 — Genre research for mobile projects · done 2026-10-11

A mobile game or app starts from what players of its genre love, hate and pay for.

- `/genre-research <store links>` studies about 20 apps of one genre in both stores;
  a script and a low-cost model read the reviews, and Claude reads only counts, quotes
  and small pictures — [genre-research](docs/epics/genre-research.md) · done 2026-10-11

## Phase 7 — The loop runs until a plan limit · done 2026-10-26

A run goes on without the owner until a limit of his plan, and he can read what it did.

- `auto_loop.py` gets effort options, live progress in plain sentences, the owner's
  step order, blocked builds and plan-limit stops —
  [auto-loop-unattended](docs/epics/auto-loop-unattended.md),
  manual: [auto-loop-manual](docs/auto-loop-manual.md) · done 2026-10-26
- `--until week` uses the 5-hour window to 100%; a session the limit cuts goes on after
  the reset (D127) — [limit-resume](docs/epics/limit-resume.md) · done 2026-10-26
- A run ends with a short list of what waits for the owner, and `--ask` takes his answer
  during the run — [waits-list](docs/epics/waits-list.md) · done 2026-11-01

## Phase 8 — Smaller build sessions · done 2026-10-26

A build session does one item and stays small, so the plan limit rarely cuts it.

- One item per `/goal` session and items sized for one session; the safety stop and
  `HANDOVER.md` are removed (D126) — [one-item-sessions](docs/epics/one-item-sessions.md) ·
  done 2026-10-26

## Phase 9 — The loop keeps to the owner's plan · done 2026-11-01

The loop builds what the owner planned and handles what it finds. Only he shapes a phase.

- The phase session leaves the loop; a waiting build blocks only what it could not do,
  stuck work goes first among designs, and a design's finding goes to the end of the run
  — [loop-order](docs/epics/loop-order.md) · done 2026-11-01

## Phase 10 — Fable designs on a Max plan · done 2026-12-19

On a Max plan the loop designs with the strongest model. On Pro it stays as it was.

- Every loop session names its model; on Max, designs and their reviews run on Fable,
  and triage runs at `medium` on every plan — [fable-designs](docs/epics/fable-designs.md) ·
  done 2026-12-19

## Phase 11 — Checked facts, less waste · done 2026-12-22

The loop spends its tokens by what the plan limit really counts.

- A live check measures what the plan limit counts, and the loop's cache follows it; nine
  new skills leave the start-up text; the design review reads a small roles file —
  [workflow-audit](docs/epics/workflow-audit.md) · done 2026-12-22

## Phase 12 — Roles look at a new design · done 2026-12-27

Before a design is written down, the owner hears which role skills are worth a look. In
the loop, the fitting roles look at the design themselves.

- The summary message of a brainstorming session with the owner names up to three role
  commands from the project's roles list, or none —
  [role-proposal](docs/epics/role-proposal.md) · done 2026-12-23
- A design session of the loop lets the roles that fit its design look at it, as their
  files say; a role can make the design wait, and the run shows a line per role and a
  count — [roles-in-loop](docs/epics/roles-in-loop.md) · done 2026-12-27

**Done when:** the text checks of both epics pass, and a real loop run counts a role
line — [roles-line-place](docs/epics/roles-line-place.md), "Proof".

## Phase 14 — The owner watches a run without tokens

A second terminal shows live what the running session does. No model reads the run.

- `watch_loop.py` follows the loop's report and the worker's transcript, and prints
  report sentences, the worker's text, tool calls, failures, commits and a status
  line, in three levels with colours — [loop-viewer](docs/epics/loop-viewer.md)

**Done when:** both test files pass, and the owner watched one real run with it —
[loop-viewer](docs/epics/loop-viewer.md), "Proof".

## Phase 15 — Manual sessions keep off a running loop · done 2026-12-29

While the loop runs in a project, no manual session changes that project.

- `auto_loop.py` touches a lock file every 10 seconds; a hook refuses the file tools
  and changing git commands of manual sessions, at 0 tokens without a loop —
  [loop-lock](docs/epics/loop-lock.md)

**Done when:** both test files pass, and the two real runs of the proof hold —
[loop-lock](docs/epics/loop-lock.md), "Proof".

## Phase 16 — Do new tests guard their change? · done 2026-12-29

A script measures it on past builds. The owner decides on a red-first rule after it.

- The new tests of past commits run on the code from before each commit; the count of
  tests that pass anyway is the result —
  [agent-skills-ideas](docs/epics/agent-skills-ideas.md), Part 3

**Done when:** the numbers stand in the epic.
