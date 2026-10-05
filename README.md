# claude-autonomous-workflow

My global Claude Code workflow: the global `CLAUDE.md`, the `autonomous-development`,
`brainstorming` and `find-skill` skills, and this workflow's own plan, TODO list and
design notes.

`~/.claude` points here. `~/.claude/CLAUDE.md` holds one import line, and
`~/.claude/skills/autonomous-development`, `~/.claude/skills/brainstorming` and
`~/.claude/skills/find-skill` are folder links (junctions) to the folders in `skills/`. Edit the files here: every
session uses them at once.

Run `.\link.ps1` after you move or rename this folder, and once on a new PC after
cloning. It needs no admin rights. Until it runs, sessions start without these rules
and skills.

On a new PC, also apply the settings of
[docs/epics/cheaper-sessions.md](docs/epics/cheaper-sessions.md), Part 1.

`/brainstorming triage auto` needs the user variable `OPENROUTER_API_KEY`. Each run
sends the project line, the text of the entries and the proposals to OpenRouter.

Design: [docs/epics/workflow-repo.md](docs/epics/workflow-repo.md).
