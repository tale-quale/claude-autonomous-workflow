# claude-autonomous-workflow

My global Claude Code workflow: the global `CLAUDE.md`, the `autonomous-development`,
`brainstorming`, `find-skill` and `genre-research` skills, and this workflow's own
plan, TODO list and design notes.

`~/.claude` points here. `~/.claude/CLAUDE.md` holds one import line, and
`~/.claude/skills/autonomous-development`, `~/.claude/skills/brainstorming`,
`~/.claude/skills/find-skill` and `~/.claude/skills/genre-research` are folder links
(junctions) to the folders in `skills/`. Edit the files here: every session uses them
at once.

Run `.\link.ps1` after you move or rename this folder, and once on a new PC after
cloning. It needs no admin rights. Until it runs, sessions start without these rules
and skills.

On a new PC, also apply the settings of
[docs/epics/cheaper-sessions.md](docs/epics/cheaper-sessions.md), Part 1.

`/brainstorming triage auto` needs the user variable `OPENROUTER_API_KEY`. Each run
sends the project line, the text of the entries and the proposals to OpenRouter.

`/genre-research <store links>` needs that variable too. Each run sends the public
store reviews of about 20 apps to OpenRouter, for about $0.40 (measured). Design:
[docs/epics/genre-research.md](docs/epics/genre-research.md).

Design: [docs/epics/workflow-repo.md](docs/epics/workflow-repo.md).

A build by hand starts with the `/goal` line of `skills/autonomous-development/SKILL.md`,
"Goal condition". A pasted `/goal` line sets no goal, so type `/goal` as a command.

## The auto loop

A script runs the loop without me: a build, a triage or a design, each in a new
headless session. Start it in a terminal, in the root of a project:

```
python "$HOME\.claude\skills\brainstorming\auto_loop.py" [sessions] [--pass LINE] [--review LINE]
```

- `sessions` is the most sessions one run may start. Without a number it is 4.
- A run ends at that limit, at a failed session, at files that a session left
  uncommitted, at no progress, at a build that waits for a decision, after the design
  of a phase, or when only drafts are left.
- What waits for me stands at the end of the report, under `waits for you:`.
- The summary of a run follows, under `what the run did:`. The run saves all it
  printed to `~/.claude/auto-loop-reports/<project folder>-<date>-<time>.txt`, and its
  last line names that file.
- It needs `OPENROUTER_API_KEY`, like the auto triage.

Design: [docs/epics/auto-loop.md](docs/epics/auto-loop.md).
