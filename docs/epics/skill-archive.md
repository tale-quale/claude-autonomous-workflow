# Archived skills, chosen per project

Status: confirmed by the owner 2026-10-01. Decisions:
[decision-log.md](decision-log.md), D10–D13. Steps: `TODO.md ## Now`.

## Problem

`~/.claude/skills/` holds 935 skill folders, all from one skill pack installed on
2026-02-25, plus the two workflow skills. Claude Code lists every personal skill's
name in every session, in every project: about 30 KB, ~7,500 tokens, before any work
starts. The list is so long that only ~20 entries get a description.

The transcripts on this PC go back about 30 days, across 16 project folders. In that
time only `autonomous-development`, `brainstorming` and `clean-code` ran. No project
has its own `.claude/skills/`, and no project `CLAUDE.md` names a skill.

## What changes

- Three skills stay global: `autonomous-development`, `brainstorming` (both
  junctions into this repo) and `clean-code`.
- Everything else in `~/.claude/skills/` moves to `~/.claude/skills-archive/`. Claude
  Code does not scan that folder. Nothing is deleted. To make a skill global again,
  move its folder back.
- A project gets the skills it needs as copies in its own `.claude/skills/`. The
  initial brainstorming of a project or a phase picks them (below).
- MeshBowl, craftland and the other projects get no skills now. A `/brainstorming`
  run there can pick some at any time.

## The archive

- Path: `~/.claude/skills-archive/`, one folder per skill, as in the pack.
- The pack's loose files move too: `README.md`, `workflow- bundlesREADME.md`,
  `workflow_bundles_readme.md`, `.gitignore`.
- It is not in this repo. It is 60 MB of third-party files. Since 2026-10-08 an
  update refreshes it: [skill-library-update.md](skill-library-update.md) (D74).
- `multi-agent-brainstorming` moves too. After the move, the brainstorming skill's
  last line ("not installed here") is true again.

## Choosing skills for a project

A new subsection in `skills/brainstorming/SKILL.md`, inside `## Project Integration`,
right after `### Implementation handoff — replaces the section above`. Text:

```markdown
### Choosing project skills

Run this when the session opens a new project or a new phase, after its core design is written to `docs/epics/`. Skip it for a single `## Discovered` entry, and when I decline.

1. The skill library is `~/.claude/skills-archive/`, one folder per skill. Claude Code does not list it. Never read it whole: search the `description:` lines of its `SKILL.md` files by keywords from the design — language, engine, framework, domain, kind of testing.
2. Leave out skills the project's `.claude/skills/` already has.
3. Propose a short list, about eight at most. Give each one a plain-language reason tied to the design. Each chosen skill adds a line to every session of the project. I choose; never pick for me.
4. Persist my choice:
   - the project's `docs/epics/decision-log.md` — the chosen skills and why, and the ones offered but not chosen;
   - a `TODO.md ## Now` item for `/goal`: copy each chosen folder whole from `~/.claude/skills-archive/<name>/` to the project's `.claude/skills/<name>/`. Done when a new session in the project lists them;
   - the project's `CLAUDE.md` — a line only for a skill whose trigger its own description does not state, e.g. "Run `godot-gdscript-patterns` before reviewing any `.gd` file." No line for a skill whose description already says when to use it.
```

Why the `CLAUDE.md` line is only for special triggers: a copied skill is already in
every session's list with its description, and the agent picks skills by description.
A line that repeats it costs tokens in every session and can drift from the skill.

## Testing

Checks run from a new empty scratch folder, so no project `CLAUDE.md` or skill hides a
failure. Use `claude -p` with `MSYS_NO_PATHCONV=1` in Git Bash.

1. **Before the move:** `claude -p "Reply OK" --output-format json`. Note the input
   tokens (input + cache creation + cache read).
2. **After the move:** the same call. The total drops by several thousand tokens.
3. A session says its skill list holds `autonomous-development`, `brainstorming` and
   `clean-code`, and not `algolia-search` or `multi-agent-brainstorming`.
4. The Skill tool with `algolia-search` returns "Unknown skill".
5. `move_done.py --dir <repo> --dry-run` still runs through its link.
6. Counts: `~/.claude/skills/` holds exactly 3 entries, not counting `synced`;
   `~/.claude/skills-archive/` holds 934 folders and the 4 loose files. `synced` is
   Claude Code's own folder for the owner's claude.ai account skills; it stays (D14).

If check 3 or 5 fails, move everything back and stop.

## Ruled out

- **Deleting the pack.** The owner wants every skill easy to get back.
- **A hook that catches a typed `/name`.** More parts to maintain, and it never helps
  when the agent itself needs a skill (D11).
- **Linking project skills to the archive.** A copy goes into the project's git and
  reaches cloud sessions; git on Windows handles links badly (D13).

## Facts measured 2026-10-01

Headless sessions, Claude Code 2.1.286. Interactive mode was not tested.

- A typed `/name` for a missing skill is not blocked. The agent gets the text.
- A skill folder added during a session is not found: "Unknown skill". This held even
  when `.claude/skills/` existed at session start.
- A new session in the same folder finds and runs that skill.
- An agent can always read a `SKILL.md` file and follow it.

## Risks

- **A skill is needed and nobody picked it.** The agent doesn't know the archive
  exists unless brainstorming runs the step. The finder covers this:
  [skill-finder.md](skill-finder.md) (D15–D17).
- **A Claude Code update changes which folders it scans.** Check 3 shows it.
- **The brainstorming skill grows** by about 1.3 KB. The `## Discovered` entry on its
  size covers that.
