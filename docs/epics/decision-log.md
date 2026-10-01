# Decision log — workflow

Decisions about the global workflow: `~/.claude/CLAUDE.md` and the
`brainstorming` and `autonomous-development` skills. Designs live in the other
files of this folder. Superseded decisions are marked, never deleted.

## 2026-09-29 — Split closed items out of `TODO.md`

Design: [todo-done-split.md](todo-done-split.md).

### Understanding summary (confirmed by the owner)

- `TODO.md` keeps only open work: `## Now` and `## Discovered`.
- `TODO_DONE.md` keeps closed items, word for word, in the same format.
- Why: closed items are 65–74% of `TODO.md`, and agents read it in most
  sessions. The split saves about 6,500–8,500 tokens per full read today and
  stops the file from growing back.
- Users: agents running `/goal` and `/brainstorming`, and the owner.
- Agents search `TODO_DONE.md` by keyword and never read it whole. Its job is to
  keep new work consistent with past work.
- The code, `docs/epics/` and the decision log stay the truth.
- Out of scope: `CHANGELOG.md`, the decision log and `PLAN.md` stay as they are.
  Other improvements are separate topics.

### Assumptions (confirmed; 7 corrected by the owner)

1. An item moves only when it is fully closed: its checks pass and nothing is
   still owed. An item that waits for the owner's review or commit stays in
   `TODO.md`, unticked.
2. `/goal` moves the item in the same run that closes it. This counts as
   recording status, which `/goal` may do, and it stops status text inside the
   item from going stale.
3. Items go to the end of `TODO_DONE.md`, newest last. Items are not rewritten.
4. `/brainstorming` searches `TODO_DONE.md` before it writes a new `## Now` item.
   `/goal` searches it only when it needs to know how past work was done.
5. Both projects get a one-time cleanup. All 13 ticked MeshBowl items and all 24
   ticked craftland items are closed (their work is committed), so all of them
   move. Open items stay where they are. A section left empty is removed.
6. The rule is written once, in the Files section of the global `CLAUDE.md`.
   Each skill gets one short line that points to it.
7. *Corrected by the owner:* every project uses the global
   `autonomous-development`. Local copies in projects are deleted, not updated
   (D2).
8. `~/.claude` gets its own `PLAN.md`, `TODO.md` and `docs/epics/`, so `/goal`
   can run from there. `~/.claude` is not in git, so `/goal` backs up each file
   before it edits it. *Superseded 2026-10-01 by D5 and D8: these files move into
   the workflow repo, and its git history replaces the backups.*
9. Success: after the cleanup, `TODO.md` in each project holds no closed items
   and is 65–74% smaller; no moved item is lost or changed; after every later
   `/goal` run, `TODO.md` still holds no closed items.

### D1 — `TODO_DONE.md` is an archive that agents may search

- **Decided (owner):** closed items move to `TODO_DONE.md`. Agents search it by
  keyword and read only the matching item — never whole, never at session start.
- **Alternatives:** an archive only the owner reads; no archive at all (delete
  closed items, rely on `CHANGELOG.md` and git history).
- **Why:** the owner wants past specs at hand for project consistency. A closed
  item holds details found nowhere else in the project folder: exact steps, "do
  not touch" limits, acceptance checks. Git keeps them too, but searching git
  history is slow and awkward. Limit: the archive is history, not truth.

### D2 — Projects use the global `autonomous-development`; local copies go

- **Decided (owner):** delete `.claude/skills/autonomous-development/` in
  MeshBowl and craftland, the only two projects that have one. No project keeps
  a copy.
- **Alternatives:** update the copies to match the global skill; leave them.
- **Why:** one skill for every project. On this computer a personal skill
  already wins over a project skill of the same name, so the copies never run
  locally; they only go stale and mislead. Both copies are tracked in git, so
  the deletion can be undone.
- **Consequence:** cloud sessions and routines don't load `~/.claude/skills/`,
  so they will not have this skill.

### D3 — A script moves closed items

- **Decided (owner):** `move_done.py` in the global skill folder moves every
  ticked item from `TODO.md` to `TODO_DONE.md`, and checks that nothing is lost
  before it writes.
- **Alternatives:** the agent moves items by hand (Edit, then types the text
  again); the agent moves line ranges with shell commands.
- **Why:** a script run costs about 50 output tokens. A hand move retypes the
  item twice, about 700–1,000 output tokens for an average item. At Claude's
  usual prices output costs about five times input, so two hand moves cost
  about what the split saves on one full `TODO.md` read. Shell line ranges are
  cheap but nothing checks them.

### D4 — No hook guards `TODO_DONE.md`; the rule alone holds

- **Decided (owner, with the design):** no hook blocks a full read of
  `TODO_DONE.md`. The `CLAUDE.md` rule and the file's own header are the only
  guard.
- **Alternatives:** a `PreToolUse` hook that refuses a `Read` of
  `TODO_DONE.md` without a line range, and a `cat` of the whole file.
- **Why:** agents already follow the same rule for the decision log — 80–116 KB,
  yet an average read of it costs a few hundred tokens. A hook is one more
  script and one more settings entry to maintain. Revisit if a full read of
  `TODO_DONE.md` shows up in a transcript.

The owner confirmed the whole design on 2026-09-29, including the D2
consequence for cloud sessions.

## 2026-10-01 — The workflow moves into its own git repo

Design: [workflow-repo.md](workflow-repo.md). Started from the `## Discovered`
entry "`~/.claude` is not a git repository".

### Understanding summary (confirmed by the owner)

- A private GitHub repo, `tale-quale/claude-autonomous-workflow`, at
  `C:\Users\taleq\Develop\Claude-plugins\claude-autonomous-workflow`, holds the
  global rules, the two workflow skills and the workflow's own planning files.
- Why: every change to the workflow gets a history and a remote copy. Until now
  `~/.claude` had only hand-made backups.
- The repo holds the only copy. `~/.claude` points at it with one import line and
  two folder links; `link.ps1` remakes them after a move or on a new PC.
- Users: the owner, and agents running `/brainstorming` and `/goal`. Work on the
  workflow itself runs from the repo folder.
- Limits: no admin rights, Developer Mode stays off, `gh` is not installed.
- Out of scope: a plugin, a public release, the other skills, `settings.json`,
  credentials and session history, MeshBowl and craftland.

### Assumptions (confirmed)

1. This run covers the `## Discovered` entry "`~/.claude` is not a git
   repository", deleted at the end.
2. Into the repo move `CLAUDE.md`, both skill folders with the move script and its
   tests, `PLAN.md`, `TODO.md`, `TODO_DONE.md`, `CHANGELOG.md` and `docs/epics/`.
   The repo keeps the folder layout of `~/.claude`.
3. History: three commits on their real dates — the 2026-09-04 backup, the
   2026-09-29 backups, the setup day. Then both backups leave `~/.claude`.
4. Git keeps every byte: no line-ending conversion.
5. Git ignores `__pycache__`.
6. A fresh session started from another folder must quote the rules and list both
   skills. Otherwise the setup puts the original files back and stops.
7. `/goal` makes the setup commits and the first push; after that only the owner
   commits and pushes.
8. The owner creates the empty private GitHub repo first; `/goal` pushes over SSH.
9. The 2026-09-29 rule "back up `~/.claude` files before editing" is superseded.
10. `PLAN.md` gets one line, in Phase 1.

### D5 — The repo holds the only copy of the workflow

- **Decided (owner):** the workflow lives and is edited in the repo. `~/.claude`
  only points at it.
- **Alternatives:** a mirror repo fed by a sync script after each change; an
  installable Claude Code plugin.
- **Why:** one copy can't drift, and git sees every edit at once, whoever makes
  it. A mirror's history is only as complete as its syncs, and the next sync
  overwrites an edit made in the repo. A plugin prefixes the skill names and has no
  place for `CLAUDE.md`.
- **Consequence:** the repo folder stays where it is, or `link.ps1` runs after a
  move. A branch switch or an uncommitted edit in the repo is live in every
  project at once.

### D6 — An import line for `CLAUDE.md`, junctions for the skills, `link.ps1`

- **Decided (owner, with the design):** `~/.claude/CLAUDE.md` is one `@` import of
  the repo's `CLAUDE.md`, and the two skill folders are junctions. `link.ps1`
  remakes all three without admin rights and refuses to replace real files.
- **Alternatives:** a file symlink for `CLAUDE.md`; a hard link; a script that
  copies the files into `~/.claude`.
- **Why:** measured 2026-09-30. Developer Mode is off and there are no admin
  rights, so a file symlink can't be made. Junctions need neither, and a test
  session loaded a skill through one. A hard link breaks when git rewrites the
  file. A copy script brings back the second copy that D5 rules out. Imports by
  absolute path load, and Claude Code's code appears to exempt the global file's
  imports from the external-import approval; the setup check proves it.

### D7 — The GitHub repo is private

- **Decided (owner).**
- **Alternatives:** a public repo.
- **Why:** no license or credit work for the `brainstorming` skill, which started
  as a community skill. The commit email and the personal notes in `CLAUDE.md`
  stay private.

### D8 — The backups become the first commits

- **Decided (owner, confirmed assumption):** commit 1 is `CLAUDE_backup.md`
  (2026-09-04), commit 2 the `workflow-backups/2026-09-29/` state, commit 3 the
  setup day, each on its real date. Then the backups leave `~/.claude`.
- **Alternatives:** start the history on the setup day and keep the backups as
  files.
- **Why:** the repo starts with the history that exists, and git replaces the
  backup folders.

### D9 — `/goal` makes the setup commits; afterwards only the owner commits

- **Decided (owner, confirmed assumption).**
- **Alternatives:** agents commit their own changes; the owner makes the setup
  commits too.
- **Why:** building the history is part of the setup. After it, the repo follows
  the rule of the other projects: the owner reviews, commits and pushes.

The owner confirmed the whole design on 2026-10-01.
