# The workflow in its own git repo

Status: confirmed by the owner 2026-10-01; built and rolled out the same day, see
`CHANGELOG.md`. Decisions: [decision-log.md](decision-log.md), D5–D9. Steps:
`TODO_DONE.md`.

## Problem

`~/.claude` is not a git repository. The global `CLAUDE.md` and the two workflow
skills change every few days, and their only history is hand-made:
`CLAUDE_backup.md` (2026-09-04) and `workflow-backups/2026-09-29/`. A bad edit
can't be traced or undone, and no copy exists off this PC.

`~/.claude` itself can't become the repository: it also holds credentials, session
history and Claude Code's own files.

## What changes

- A GitHub repo, `tale-quale/claude-autonomous-workflow` (private at first, public
  since about 2026-12-20, D201), lives at
  `C:\Users\taleq\Develop\Claude-plugins\claude-autonomous-workflow`. It holds the
  only copy of the workflow: the global rules, the two skills, and the workflow's
  own planning files.
- `~/.claude` keeps pointers only: one import line in `CLAUDE.md`, two folder links
  in `skills/`.
- Work on the workflow itself runs from the repo folder, like any other project.
  The owner commits and pushes.
- Every other project is unchanged. Claude Code still reads `~/.claude`, and the
  pointers lead it to the repo's files.

## Layout

```
claude-autonomous-workflow/
├── .gitattributes          * -text
├── .gitignore              __pycache__/
├── README.md
├── CLAUDE.md               the global rules
├── skills/
│   ├── autonomous-development/   SKILL.md, recovery.md, verification.md,
│   │                             move_done.py, test_move_done.py
│   └── brainstorming/            SKILL.md
├── PLAN.md  TODO.md  TODO_DONE.md  CHANGELOG.md
├── docs/epics/             decision-log.md, todo-done-split.md, workflow-repo.md
├── link.ps1
└── test_link.py
```

The layout copies the one in `~/.claude`, so a path inside the workflow names the
same file in both places.

`README.md` says in a few lines what the repo is, that `~/.claude` points here, and
when to run `link.ps1`. It links to this file for the rest.

## Pointers in `~/.claude`

- `~/.claude/CLAUDE.md` holds one line and nothing else:
  `@C:/Users/taleq/Develop/Claude-plugins/claude-autonomous-workflow/CLAUDE.md`,
  with forward slashes, UTF-8 without BOM, LF. Any other text in that file would
  load into every session.
- `~/.claude/skills/autonomous-development` and `~/.claude/skills/brainstorming`
  are junctions (Windows folder links) to the repo's two skill folders.
- `${CLAUDE_SKILL_DIR}` resolves to the junction path, so the `move_done.py` call in
  step 8 of `autonomous-development` keeps working.

Why these pointers, measured on 2026-09-30:

- A junction needs no admin rights. A throwaway session loaded a project skill
  through one; the setup check confirms it for `~/.claude/skills`.
- A file symlink needs Developer Mode or admin rights. Developer Mode is off, and
  it stays off.
- A hard link breaks the first time git rewrites the file (checkout, restore, pull).
- An import by absolute path loads. An import from outside the project needs a
  one-time approval when a project's `CLAUDE.md` makes it; the test confirmed that.
  Claude Code's code appears to exempt imports made by the global `CLAUDE.md`. The
  setup check proves it on the real files.

## `link.ps1`

It remakes the three pointers. Run it after moving or renaming the repo folder, and
once on a new PC after cloning. It is plain `.\link.ps1` in Windows PowerShell 5.1,
with no admin rights: local scripts run under this PC's `RemoteSigned` policy.

1. The repo is `$PSScriptRoot`. The config folder is `$env:CLAUDE_CONFIG_DIR` when
   set, else `~/.claude`. Claude Code uses the same rule, and it lets the tests run
   on a scratch folder.
2. Check everything first, then change. Stop with exit 1 and change nothing when:
   - the repo lacks `CLAUDE.md` or either skill's `SKILL.md`;
   - the config folder's `CLAUDE.md` exists and is not a pointer, that is, a file
     whose only non-blank line is an `@` import;
   - a skill entry in the config folder exists and is a real folder or file, not a
     link.
3. Write the import line when it is missing or names another path. Replace a stale
   skill link with a new junction to the repo's folder.
4. Remove a link only with `[System.IO.Directory]::Delete($path)`. Never use
   `Remove-Item -Recurse` on a link: in PowerShell 5.1 it can delete the files of the
   folder the link points to.
5. Check the result: the import line names the repo's `CLAUDE.md`, both junctions
   point at the repo, and each `SKILL.md` reads through its link.
6. Print one line per pointer, saying created, updated or unchanged, and exit 0. A
   second run changes nothing.

## Git

- The owner already ran `git init` and set `origin` (2026-10-01). The setup points
  the unborn branch at `main`: `git symbolic-ref HEAD refs/heads/main`.
- The repo's local config sets `core.sshCommand` to
  `C:/Windows/System32/OpenSSH/ssh.exe`, as craftland does. That `ssh` uses the
  keys loaded in the Windows ssh-agent. Git's own `ssh` can't reach them, and
  GitHub refuses it (tested 2026-10-01).
- `.gitattributes` is `* -text`. Git on this PC converts line endings
  (`core.autocrlf=true`, system-wide), and the repo's working files are the files
  Claude Code reads. With `-text`, every file keeps its bytes on commit and checkout:
  the skill files stay CRLF, `CLAUDE.md` stays LF.
- `.gitignore` is `__pycache__/`.
- The remote `origin` is `git@github.com:tale-quale/claude-autonomous-workflow.git`,
  over SSH, as craftland. The owner creates the repo on github.com: private and
  empty, with no README, license or `.gitignore`. `gh` is not installed.
- `/goal` makes the three setup commits and the first push. After that, agents never
  commit or push here. The owner does, as in the other projects.

### History

Three commits. Each one's author and committer date is its real moment:

| # | Date | Content | Source |
|---|------|---------|--------|
| 1 | 2026-09-04 15:06:15 -0700 | `CLAUDE.md`, `.gitattributes`, `.gitignore` | `~/.claude/CLAUDE_backup.md` |
| 2 | 2026-09-29 20:35:01 -0700 | `CLAUDE.md` and both skills, before the `TODO_DONE` split | `workflow-backups/2026-09-29/` for `CLAUDE.md` and both `SKILL.md`; `recovery.md` and `verification.md` from `~/.claude`, unchanged since 2026-09-04 |
| 3 | setup time | everything in the layout above | `~/.claude` at the time of the run, and the new files |

Subjects:

1. `The global CLAUDE.md as of 2026-09-04`
2. `The workflow before the TODO_DONE split, 2026-09-29`
3. `Phase 1: the workflow lives in this repo; ~/.claude points here`

## Setup

Done once by `/goal`, started from `~/.claude`.

Before anything changes, check these. If one fails, stop and ask:

- the repo folder holds only the owner's empty git repo: no commits, `origin` set
  to the URL above;
- with `core.sshCommand` set, `git ls-remote origin` succeeds and lists no refs;
- no other session is working in `~/.claude`.

Steps:

1. Copy into the repo, byte for byte: `CLAUDE.md`, both skill folders without
   `__pycache__`, `PLAN.md`, `TODO.md`, `TODO_DONE.md`, `CHANGELOG.md` and
   `docs/epics/`. Write `.gitattributes`, `.gitignore`, `README.md`, `link.ps1` and
   `test_link.py`. From here on, edits to the planning files go to the repo copies;
   the `~/.claude` copies stay frozen until step 7.
2. `python test_link.py` passes.
3. Make commits 1–3 as in History. Every file in commit 3 that came from `~/.claude`
   is byte-identical to its original.
4. Switch: move `~/.claude/CLAUDE.md` and the two skill folders into the session's
   scratch folder, then run `link.ps1`.
5. Setup check, from a new empty folder. Not the repo: its own `CLAUDE.md` would hide
   a failed import.
   - A headless session, `claude -p`, quotes the first sentence under
     `## Language style`: "My English is intermediate (around B1)."
   - The same session says that `autonomous-development` and `brainstorming` are in
     its skill list.
   - `python "C:/Users/taleq/.claude/skills/autonomous-development/move_done.py"
     --dir <repo> --dry-run` runs through the link.

   If any check fails: remove the links as in `link.ps1` step 4, put the originals
   back, stop and report.
6. Push: `git push -u origin main`. Afterwards `git ls-remote origin` shows `main`
   at the local `HEAD`.
7. Clean up `~/.claude`. Delete the moved originals from the scratch folder. Delete
   `PLAN.md`, `TODO.md`, `TODO_DONE.md`, `CHANGELOG.md`, `docs/`, `CLAUDE_backup.md`
   and `workflow-backups/`, after checking each one is byte-identical in the pushed
   history.
8. From here the repo folder is the project root. Write the `CHANGELOG.md` entry and
   the `PLAN.md` status there. Then tick the `## Now` item and run `move_done.py`
   from the repo root. These last changes stay uncommitted, for the owner.

## Testing

`test_link.py` sits beside `link.ps1`. It uses standard-library `unittest`. Each case
copies a minimal repo (`link.ps1`, a `CLAUDE.md`, both `SKILL.md`) to a scratch
folder and runs `powershell -NoProfile -ExecutionPolicy Bypass -File link.ps1` with
`CLAUDE_CONFIG_DIR` set to another scratch folder. It never touches the real
`~/.claude`.

1. An empty config folder gets the import line and both junctions, and each
   `SKILL.md` reads through its link.
2. A second run prints `unchanged` three times and changes nothing.
3. A moved repo: after the run from a copy under a new name, all three pointers name
   the new folder, and every file in the old folder is still there.
4. Broken links, after the old folder is deleted as in a rename, get replaced.
5. A config `CLAUDE.md` holding real rules text: exit 1, and nothing changes, not
   even the skill links.
6. A real skill folder in the config folder: exit 1, and nothing changes.

## Ruled out

- A mirror repo fed by a sync script: two copies, and a history only as complete as
  the syncs (D5).
- A Claude Code plugin: skill names get a prefix, and a plugin has no place for
  `CLAUDE.md` (D5).
- Making `~/.claude` itself the repository: it holds credentials and session history.
- A file symlink for `CLAUDE.md`, which needs Developer Mode or admin rights, and a
  hard link, which git breaks (D6).
- A public repo (D7). No longer true: D201 made the repo public.
- Any change to the rule text, MeshBowl or craftland.

## Risks

- **The repo folder moves or gets renamed.** Every session loses the rules and the
  two skills until `link.ps1` runs, and Claude Code may not warn. The README says so.
- **A branch switch or an uncommitted edit in the repo is live at once** in every
  project.
- **`~/.claude/CLAUDE.md` is only a pointer.** `/memory` opens that file; the rules
  themselves are edited in the repo.
- **Workflow sessions may load the rules twice**: once through the global import,
  once as the repo's own `CLAUDE.md`, unless Claude Code skips a file it has already
  read. That costs about 1,400 tokens, in those sessions only.
- **Cloud sessions** still don't load `~/.claude`, as before (D2).
