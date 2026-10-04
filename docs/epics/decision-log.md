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

**Short:** Closed items move to `TODO_DONE.md`; agents search it by keyword and read only the matching item, never whole. It is history, not truth. Rejected: an archive only the owner reads (agents lose past specs); no archive, only `CHANGELOG.md` and git history (slow to search).

- **Decided (owner):** closed items move to `TODO_DONE.md`. Agents search it by
  keyword and read only the matching item — never whole, never at session start.
- **Alternatives:** an archive only the owner reads; no archive at all (delete
  closed items, rely on `CHANGELOG.md` and git history).
- **Why:** the owner wants past specs at hand for project consistency. A closed
  item holds details found nowhere else in the project folder: exact steps, "do
  not touch" limits, acceptance checks. Git keeps them too, but searching git
  history is slow and awkward. Limit: the archive is history, not truth.

### D2 — Projects use the global `autonomous-development`; local copies go

**Short:** Every project uses the global `autonomous-development`; the project copies in MeshBowl and craftland are deleted. Cloud sessions and routines do not have the skill. Rejected: update the copies (they never run locally and go stale); leave them (they mislead).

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

**Short:** `move_done.py` moves every ticked item from `TODO.md` to `TODO_DONE.md` and checks that nothing is lost before it writes. Rejected: the agent moves items by hand (700–1,000 output tokens per item); shell line ranges (nothing checks them).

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

**Short:** No hook blocks a full read of `TODO_DONE.md`; the `CLAUDE.md` rule and the file's header are the only guard. Revisit if a full read shows up in a transcript. Rejected: a `PreToolUse` hook that refuses a whole read (one more script and settings entry to maintain).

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

**Short:** The workflow lives and is edited only in the repo; `~/.claude` points at it. A branch switch or an uncommitted edit is live in every project at once. Rejected: a mirror repo fed by a sync script (copies drift, a sync overwrites repo edits); a Claude Code plugin (prefixes skill names, no place for `CLAUDE.md`).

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

**Short:** `~/.claude/CLAUDE.md` is one `@` import of the repo's file; the skill folders are junctions; `link.ps1` remakes them without admin rights. Rejected: a file symlink (needs Developer Mode or admin); a hard link (breaks when git rewrites the file); a copy script (a second copy, against D5).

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

**Short:** The GitHub repo is private. Rejected: a public repo (license and credit work for the community `brainstorming` skill; the commit email and personal notes would be public).

- **Decided (owner).**
- **Alternatives:** a public repo.
- **Why:** no license or credit work for the `brainstorming` skill, which started
  as a community skill. The commit email and the personal notes in `CLAUDE.md`
  stay private.

### D8 — The backups become the first commits

**Short:** The old backups became the first commits, each on its real date; then the backups left `~/.claude`. Rejected: start the history on the setup day and keep the backups as files (git replaces backup folders).

- **Decided (owner, confirmed assumption):** commit 1 is `CLAUDE_backup.md`
  (2026-09-04), commit 2 the `workflow-backups/2026-09-29/` state, commit 3 the
  setup day, each on its real date. Then the backups leave `~/.claude`.
- **Alternatives:** start the history on the setup day and keep the backups as
  files.
- **Why:** the repo starts with the history that exists, and git replaces the
  backup folders.

### D9 — `/goal` makes the setup commits; afterwards only the owner commits

**Short:** `/goal` made the setup commits; afterwards only the owner committed.
Rejected: agents commit their own changes; the owner makes the setup commits too.
Superseded by D30: the owner no longer wants to commit by hand.

## 2026-10-01 — Archive the skill pack; projects choose their skills

Design: [skill-archive.md](skill-archive.md). Started from the `## Discovered`
entry "`~/.claude/skills/` holds 932 skills".

### Understanding summary (confirmed by the owner)

- Make the skill list in each session much smaller.
- Why: the list costs about 7,500 tokens in every session, in every project, and
  in the last ~30 days only 3 of ~937 skills ran.
- Users: the owner, and agents in every project on this PC.
- Limit: every skill stays easy to get back.
- Out of scope: the content of the two workflow skills, plugins, `settings.json`.

### Assumptions (confirmed)

1. `autonomous-development`, `brainstorming` and `clean-code` stay global.
2. `multi-agent-brainstorming` moves to the archive. Its own `## Discovered` entry
   decides its future.
3. Nothing is deleted. The other skills move to a folder Claude Code does not scan.
4. The pack's loose files move with the skills.
5. The archive is not tracked in this repo.
6. Success: a new session lists 3 personal skills instead of ~937, and both workflow
   skills still load through their links.
7. Existing projects get no skills now.

### D10 — The skill pack moves to `~/.claude/skills-archive/`

**Short:** The skill pack moved to `~/.claude/skills-archive/`, which Claude Code does not scan. Rejected: delete the pack (skills must stay easy to get back); keep it in the list (about 7,500 tokens per session, almost none of it runs).

- **Decided (owner).**
- **Alternatives:** delete the pack; keep it and accept the cost.
- **Why:** almost none of it runs, and the list costs ~7,500 tokens per session.
  Moving keeps every skill one folder move away.

### D11 — The initial brainstorming picks a project's skills; an on-demand finder later

**Short:** A step in `brainstorming` proposes library skills after the core design of a new project or phase; the owner picks. Rejected: only a global finder skill (the owner does not know the skills, so the choice belongs with the design; the finder came later, D15); a hook that pastes a typed `/name` skill in (one more script, no help when the agent needs a skill).

- **Decided (owner):** a new step in `brainstorming` runs after the core design of a
  new project or phase. It proposes skills from the archive; the owner picks. An
  on-demand finder skill is wanted later and waits in `## Discovered`.
- **Alternatives:** a small global finder skill now, which reads an archived skill
  mid-session and offers to copy it; a hook that catches a typed `/name` and pastes
  the skill text in.
- **Why:** the owner does not know the skills well, so the choice belongs where the
  design is made. Measured 2026-10-01 in headless sessions: a skill added during a
  session is not found until the next one, but an agent can read any `SKILL.md`.
  The hook adds a script and a settings entry, and never helps when the agent itself
  needs a skill.

### D12 — The project's `CLAUDE.md` gets a line only for a special trigger

**Short:** Brainstorming adds a line to the project's `CLAUDE.md` only for a skill whose trigger its own description does not state. Rejected: a line for every chosen skill (repeats the skill list in every session and can drift); no line ever (a special trigger is a project rule).

- **Decided (owner):** brainstorming adds a line to the project's `CLAUDE.md` only
  for a skill whose trigger its own description does not state. The choice and its
  reasons go to the project's decision log.
- **Alternatives:** a line for every chosen skill; no line ever.
- **Why:** a copied skill is in every session's list with its description, and the
  agent picks skills by description. A repeat costs tokens in every session and can
  drift. A special trigger ("before reviewing any `.gd` file") is a project rule, so
  later phases still benefit.

### D13 — A project gets a copy of a skill, not a link

**Short:** A project gets a copy of a library skill, not a link. Rejected: a junction to the library folder (not in the project's git, does not reach cloud sessions, git on Windows handles links badly).

- **Decided (owner, confirmed assumption).**
- **Alternatives:** a junction to the archive folder.
- **Why:** a copy goes into the project's git and reaches cloud sessions. Git on
  Windows handles links badly.

The owner confirmed the whole design on 2026-10-01.

### D14 — `~/.claude/skills/synced` stays; check 6 does not count it

**Short:** `~/.claude/skills/synced` stays; it holds the 9 skills of the owner's claude.ai account, and the size check does not count it. Rejected: move it to the library too (Claude Code owns the folder and would create it again).

- **Decided (owner), 2026-10-01**, during the `/goal` run.
- **Facts:** 20 s after the archive move, Claude Code created
  `~/.claude/skills/synced`. It holds the 9 skills of the owner's claude.ai account
  (`anthropic-skills:docs`, `docx`, `pdf` and others), about 1,500 tokens of list
  per session. Sessions before the move listed the same skills, so the baseline
  already held them.
- **Alternatives:** move `synced` to the archive too.
- **Why:** Claude Code owns the folder and would likely create it again. Moving it
  saves nothing against the baseline. Turning account skills off is a claude.ai
  setting, outside this design.

## 2026-10-02 — A finder for library skills

Design: [skill-finder.md](skill-finder.md). Started from the `## Discovered` entry
"The owner wants an on-demand way to use an archived skill" (the "later" part of
D11).

### Understanding summary (confirmed by the owner)

- A new global skill, `find-skill`, searches `~/.claude/skills-archive/` and uses a
  matching skill at once.
- Why: a project may need a skill its brainstorming never picked, and the agent does
  not know the library exists.
- Who starts it: the owner with `/find-skill <topic>`, and the agent alone when a task
  needs know-how no listed skill covers.
- After a match it follows the skill now and offers once to copy it into the project.
- Limits: one more line in every session's skill list; the library is never read
  whole in the main session.
- Out of scope: hooks, copying without asking, other changes to how brainstorming
  picks skills.

### Assumptions (confirmed)

1. Name `find-skill`, in this repo at `skills/find-skill/`, linked by `link.ps1` (D6).
2. At most 3 matches per topic, each with a short reason; skills already listed are
   left out; "none" when nothing fits.
3. When the agent starts it alone, it names the skill in one line and goes on.
4. The copy follows the mode: a direct copy after a yes in a normal session; a
   `## Now` item in `/brainstorming`; a `## Discovered` fact in `/goal`.
5. A copy is recorded in the project's decision log. Nothing is committed.
6. A missing library is reported in one line; the work goes on.
7. The skill text stays under about 1.5 KB.
8. D11 stays; this design carries out its "later" part. `skill-archive.md` drops the
   finder from "Ruled out", and its first risk points here.
9. Headless checks as before, plus one manual check by the owner in interactive mode.
10. The folder keeps its name `skills-archive`; the docs call it the skill library.
    The owner adds to and changes it over time.

### D15 — A global `find-skill` skill, started by the owner or the agent

**Short:** A global `find-skill` skill, started by the owner (`/find-skill <topic>`) or by the agent alone; it uses the skill now and offers once to copy it into the project. Rejected: only the owner or only the agent starts it; never copy; always copy without asking; a rule in the global `CLAUDE.md` instead of a skill (about 300 tokens in every session, no command).

- **Decided (owner):** both the owner (`/find-skill <topic>`) and the agent can start
  it. It uses the skill now, then offers once to copy it into the project.
- **Alternatives:** only the owner starts it; only the agent does. Use it now and
  never copy; always copy without asking. A rule in the global `CLAUDE.md` instead of
  a skill.
- **Why:** the agent starting it alone covers the risk "a skill is needed and nobody
  picked it". The offer keeps the owner's choice over what each project lists. A
  `CLAUDE.md` rule loads in full in every session (~300 tokens against a ~80-token
  list line) and gives no command.

### D16 — A model matches skills: Haiku for `find-skill`, Sonnet for brainstorming

**Short:** A helper model read all library descriptions and picked: Haiku for `find-skill`, Sonnet for brainstorming. Rejected then: a keyword grep; a ranking script; one model everywhere. Superseded by D19: one search cost 400,000–900,000 tokens.

**Superseded by D19 on 2026-10-03:** one search cost 400,000–900,000 tokens.

- **Decided (owner):** a subagent reads all library descriptions and picks. Haiku
  for `find-skill`; Sonnet for the "Choosing project skills" step, which now splits
  the design into topics and searches them in one call. A keyword grep stays only as
  the fallback.
- **Alternatives:** a keyword grep; a ranking script; one model everywhere.
- **Why:** the owner prefers the model's judgement to a fixed script; a model also
  finds matches that share no word. Measured 2026-10-01 on one sample task: Haiku
  5 picks, 4 good, 16 s, ~$0.13; Sonnet 12 picks, all fitting, 5 s, ~$0.36. The
  finder runs often mid-work, so it gets the cheap model; brainstorming picks once
  for every later session of a project, so it gets the better one.

### D17 — A list file, refreshed by a fingerprint on every search

**Short:** `skill_index.py` keeps `INDEX.txt` in the library and rebuilds it only when a fingerprint of every skill's folder name, `SKILL.md` size and change time differs. Rejected: a background watcher; a rebuild by hand; a newest-change-date check (misses a folder copied in with old dates); a hash of all file contents (reads every file on every search).

- **Decided (owner):** `skill_index.py` keeps `~/.claude/skills-archive/INDEX.txt`.
  Each search runs it; it rebuilds only when a hash of every skill's folder name,
  `SKILL.md` size and change time differs from the one stored.
- **Alternatives:** a background watcher; a rebuild by hand; a "newest change date"
  check; a hash of all file contents.
- **Why:** the owner changes the library over time. The check takes ~14 ms for 929
  skills, a rebuild ~1 s. Nothing runs in the background or must be remembered. A
  newest-date check misses a folder copied in with its old dates; a content hash
  reads every file on every search and catches nothing more.

The owner confirmed the whole design on 2026-10-02.

### D18 — `find-skill`'s description starts with "MUST be used first"

**Short:** The `find-skill` description starts with "MUST be used first" (v3), so the agent starts the skill alone. Rejected: the first wording (started in 0 of 10 runs); v2 "Use BEFORE you write, review or debug code" (2 of 5 on a bot task); a trigger line in the global `CLAUDE.md` (ruled out by D15).

- **Decided (owner, 2026-10-03):** the frontmatter description in
  `skill-finder.md` is replaced by the "MUST be used first…" wording (v3). It
  supersedes only the description wording of that design; D15–D17 stand.
- **Alternatives:** keep the first wording; v2, "Use BEFORE you write, review or debug
  code…"; a trigger line in the global `CLAUDE.md` (ruled out by D15).
- **Why:** measured 2026-10-03: the agent started the skill alone on a Godot task in
  0 of 10 runs with the first wording, 10 of 10 with v2 and v3. On a Telegram bot task
  v2 got 2 of 5, v3 5 of 5. Neither started it on "explain git rebase" (0 of 5).
  Missing a needed skill is the risk this skill exists to remove. Cost: more
  searches on small coding tasks, about 50 s and $0.35 each, and ~12 tokens per
  session.

## 2026-10-03 — The `find-skill` search by keywords

**Understanding summary**

- `INDEX.txt` holds, per skill, its name, its description and 20 or more generated
  keywords. Only the script reads it; no model does.
- The agent understands the task and calls the script with keywords. The script
  prints the best matches: name and description.
- For a description longer than normal the script prints only the name.
- The agent picks from that result and reads the chosen skill, as before.
- It exists because the first build spent 400,000–900,000 tokens per search.
- Non-goal: a model that judges the whole library on each search.

**Assumptions, confirmed by the owner**

- No helper for the search; the main agent calls the script. (D22 added a Sonnet
  helper; D23 withdrew it.)
- "Longer than normal" is over 300 characters (104 of 929 skills).
- At most 8 results per search; a match in the name counts most.
- Sonnet writes the keywords, about 100 skills per call.
- A rebuild keeps the keywords of unchanged skills.
- Missing keywords are filled only on `/find-skill --keywords`.
- Brainstorming's "Choosing project skills" uses the same script, with no helper.
- The D18 wording returns once the new search is built and its cost measured.

### D19 — A script matches skills by keywords; no model reads the list

**Short:** `skill_index.py search <word>...` matches the agent's words against each skill's name, description and keywords and prints at most 8 skills; the main agent calls it, also from brainstorming. Rejected: a helper that reads the whole list (407,000–897,000 tokens per search); a shorter list with cut descriptions; keeping the first build.

- **Decided (owner):** `skill_index.py search <word>...` matches the agent's words
  against each skill's name, description and generated keywords, and prints at most 8
  skills. A description over 300 characters is left out; only the name is printed.
  The main agent calls it, also from brainstorming. Supersedes D16.
- **Alternatives:** keep the helper and let it read all parts of the list in one
  step; a shorter list with cut descriptions; keep the first build as it is.
- **Why:** measured 2026-10-03: one search read 407,000–897,000 helper tokens,
  because the 77,000-token list is read in 5 parts and re-sent on every step. The
  test runs alone reached the account's session limit. A script search costs a few
  hundred tokens.

### D20 — A model writes 20 or more synonym keywords per skill, once

**Short:** Each `INDEX.txt` line holds 20 or more generated synonym keywords; Sonnet writes them in batches, once, and only on `/find-skill --keywords`. Rejected: keywords taken by script from the name and description (repeat what is matched anyway); filling missing keywords during a search (a normal search must spend no model tokens); Haiku.

- **Decided (owner):** each line of `INDEX.txt` is
  `skill name: description (generated keywords)`. The keywords are synonyms and
  related terms, at least 20, not words the description already has. Sonnet writes
  them in batches; the script keeps them across rebuilds. Missing ones are filled
  only when `/find-skill --keywords` is run.
- **Alternatives:** the script takes keywords from the name and description; both
  together; filling missing keywords during a search; Haiku.
- **Why:** words from the description would repeat what the script matches anyway.
  The agent may name a need with other words than the skill does, so broad synonyms
  matter most. The file is no longer read by a model, so its size costs nothing. A
  normal search must never spend model tokens on its own.

### D21 — The auto-start wording is paused until the search is cheap

**Short:** The auto-start wording of D18 was paused until the search was cheap. Rejected: keep D18 live while the cost is fixed (a search on every coding task at 400,000–900,000 tokens); keep everything as is.

- **Decided (owner, 2026-10-03):** the live description is the first wording again,
  which did not start the skill alone in 10 runs. The D18 wording goes live after
  the new search passes its cost check.
- **Alternatives:** keep D18 live while the cost is fixed; keep everything as is.
- **Why:** D18 starts a search on every coding task in every project, and each
  search cost 400,000–900,000 tokens.

The owner confirmed this design on 2026-10-03.

### D22 — A Sonnet helper picks from the script's results

**Short:** A Sonnet helper picked from the script's result lines, at most 3 skills per topic. Rejected then: the helper also runs the script. Superseded by D23: the helper adds tokens and saves none.

**Superseded by D23 on 2026-10-03:** the helper adds tokens and saves none.

- **Decided (owner, 2026-10-03):** the main agent runs the searches, then gives the
  result lines of all topics to one Sonnet subagent, which returns at most 3 skills
  per topic. The helper uses no tools and never sees the list.
- **Alternatives:** the main agent picks itself (the D19 design as first written);
  the helper also runs the script.
- **Why:** the owner wants a model to judge which of the 8 matches suits the need
  best. With the lines in its prompt, the helper needs one step, so it cannot
  repeat the cost of the first build.

### D23 — No helper: the main agent picks from the script's results

**Short:** No helper: the main agent picks from the script's result lines, also in brainstorming. The project `.claude/CLAUDE.md` tells the agent to refuse a design that raises token use and to explain why. Rejected: a Sonnet helper for the pick (15,000–30,000 tokens of start-up text; the lines are already in the main agent's context).

- **Decided (owner, 2026-10-03):** the main agent chooses from the script's result
  lines itself, also in brainstorming. Supersedes D22. The project's own
  `.claude/CLAUDE.md` now tells the agent to refuse a skill design that raises token
  use, and always to explain why.
- **Alternatives:** the Sonnet helper of D22.
- **Why:** the owner's goal is the lowest token use. The result lines are already in
  the main agent's context, about 500–1,000 tokens. A helper adds its own start-up
  text, an estimated 15,000–30,000 tokens, plus the prompt the main agent must write
  for it. A helper only pays off when it keeps a large text out of the main session,
  and the script already does that.

### D24 — The keyword check uses a one-topic query; the search stays as it is

**Short:** The real-library keyword check uses a one-topic query, `search messaging chatbot commands`; the ranking and the limit of 8 results stay. Rejected: a ranking where a name match no longer beats a keyword match; more than 8 results (more tokens on every search).

- **Decided (owner, 2026-10-03):** the real-library check
  `search chatbot messenger database` is replaced by a one-topic query. The ranking
  and the limit of 8 results stay. The agent measured the queries and took
  `search messaging chatbot commands`: `telegram-bot-builder` is at place 7 with
  keywords, and has no match without them.
- **Alternatives:** change the ranking, so a name match no longer beats a keyword
  match; print more than 8 results.
- **Why:** the old query named two topics, a bot and a database, and the skill tells
  the agent to search one topic at a time. With it the skill was at place 70 of 77.
  More results cost tokens on every search and would not reach place 70. Numbers:
  `skill-finder.md`, "Measured 2026-10-03 — the keywords".

## 2026-10-03 — `autonomous-development` stops reading the project `CLAUDE.md`

**Understanding summary**

- One line changes: the "Start" step of `skills/autonomous-development/SKILL.md`.
- Agents stop reading the project `CLAUDE.md`, which Claude Code already loads at
  session start, after `/clear` and after a context summary.
- It is for every project that runs `/goal`.
- The "Decisions" section still names the project `CLAUDE.md` as a source of rules;
  that line asks for no read and stays.
- Non-goal: how agents read `PLAN.md`, `TODO.md` or the epics.
- Non-goal: the "(global `CLAUDE.md`, …)" pointers in the skill. They ask for no read.

**Assumptions, confirmed by the owner**

- A `CLAUDE.md` in a subfolder loads by itself when the agent works there.
- The fix gets this entry and a `## Now` item; no `PLAN.md` line, no epic file.
- The check is a text check on the skill file; no headless test runs.

### D25 — The "Start" step drops the project `CLAUDE.md` and says it is already loaded

**Short:** The "Start" step of `autonomous-development` no longer lists the project `CLAUDE.md`, and a note says it is already in context and must not be read. Rejected: drop the file with no note (agents read it from habit); remove the "(global `CLAUDE.md`, Files)" pointer (it asks for no read).

- **Decided (owner, 2026-10-03):** the "Start" line no longer lists the project
  `CLAUDE.md` among the files to read. A short note follows the list: the project
  `CLAUDE.md` is already in the agent's context and must not be read.
- **Alternatives:** only drop the file from the list, with no note; remove the
  "(global `CLAUDE.md`, Files)" pointer from the same line (the owner's question).
- **Why:** the note costs about 15 tokens per skill load (estimate) and also stops
  reads from habit. The pointer is not the cause: it names where a rule lives and
  asks for no read. Transcripts showed 22 reads in MeshBowl and 28 in craftland;
  MeshBowl's file is 763 bytes, about 200 tokens per read (estimate). The transcripts
  still on disk on 2026-10-03 show 4 tool calls on craftland's project `CLAUDE.md`
  and none on the global one.

## 2026-10-03 — A design review runs only when the owner asks

**Understanding summary**

- The last line of `skills/brainstorming/SKILL.md` goes. A short subsection replaces it.
- A design review runs only when the owner asks inside a brainstorming session, e.g.
  "review it".
- One real, read-only helper plays the Skeptic and reads only the epic file. The main
  agent plays the other roles.
- The owner gets the objections and a verdict, and decides what to accept.
- It is for the owner, in every project that runs `/brainstorming`.
- Non-goal: the agent starting a review alone; a review command outside brainstorming.

**Assumptions, confirmed by the owner**

- `multi-agent-brainstorming` stays in the archive and is not edited. The new rules
  live in `brainstorming` only.
- The review result goes to the decision log with the design.
- The `## Discovered` entry about the size of `brainstorming/SKILL.md` and its
  overrides stays open. The generic line 228 stays for that entry.
- No `PLAN.md` line: a small fix.

### D26 — One Skeptic helper, on the owner's request only

**Short:** A design review runs only on the owner's request: one read-only helper plays the Skeptic, the main agent plays the other roles. Rejected: the agent starts reviews alone (token cost in every session); all roles in the main agent (no real second opinion); four real helpers (60,000–120,000 tokens per review).

- **Decided (owner, 2026-10-03):** a review starts only on the owner's request. One
  read-only helper plays the Skeptic; the main agent plays the Constraint Guardian,
  the User Advocate and the Arbiter. Design: [design-review.md](design-review.md).
- **Alternatives:** the owner's first wish — the skill in the global skill folder and
  the "not installed" line deleted, so the agent starts reviews alone (the agent
  refused it for token cost); all roles in the main agent, no helper; four real
  helpers.
- **Why:** the owner wants a real second opinion. A helper has no memory of the
  discussion, so it does not share the designer's blind spots; the Skeptic is the role
  where that helps most. Cost per review, estimated: 15,000–30,000 tokens with one
  helper, 5,000–10,000 with none, 60,000–120,000 with four. The skill list line would
  cost about 90 tokens in every session with no recorded run of the skill (D10).

---

## 2026-10-03 — One merged text for the brainstorming skill

From the `## Discovered` entry about the size of `skills/brainstorming/SKILL.md` and
its overrides.

**Understanding summary (confirmed by the owner)**

- `skills/brainstorming/SKILL.md` is rewritten as one text. No part overrides another.
- The reasons: fewer tokens per `/brainstorming`, and no conflicting rules for the
  agent to resolve.
- It is for the owner and for any agent that runs `/brainstorming` in any project.
- Brainstorming must behave as before. Only wording and structure change.
- Where the two halves disagree, the `## Project Integration` rule stays.
- Non-goals: `CLAUDE.md`, `autonomous-development`, `find-skill`, any new rule.

**Assumptions, confirmed by the owner**

- Generic rules with no override stay as rules.
- Decoration goes: emoji, "Purpose", "When to Use", "Key Principles".
- Text that repeats the global `CLAUDE.md` shrinks to a pointer.
- The `description:` line stays word for word; `risk:` and `source:` go.
- No hard size target.
- The result is checked with a rule checklist and scripts, not with test runs.
- The old file stays in git history only.
- No `PLAN.md` line: a small fix.

### D27 — The skill becomes one text in the order the work runs

**Short:** `skills/brainstorming/SKILL.md` is one text in the order the work runs; each step holds its final rule. Rejected: the same with two parts in their own files, read on demand (an agent can skip the read where it matters); keep the two halves and cut only the overridden text (the split stays).

- **Decided (owner, 2026-10-03):** the community half is the owner's text now and may
  be rewritten. Approach A: one file, each step holds its final rule. Design:
  [brainstorming-skill-merge.md](brainstorming-skill-merge.md).
- **Alternatives:** B — like A, with "Choosing project skills" and "Design review" in
  their own files, read on demand; C — keep the two halves and cut only the
  overridden text and the decoration.
- **Why:** measured sizes: the file 11,753 bytes, the new text 8,146, about 900 tokens
  less per load (estimate from bytes). B saves about 550 tokens more in a normal
  session, but adds a read that an agent can skip in the sessions where it matters. C
  saves about 650 tokens and keeps the split.
- **Review (owner's request, 2026-10-03):** one Skeptic helper, 30,961 tokens
  (measured). Verdict: REVISE, then accepted by the owner. Objections:
  1. Step 5 writes the epic before confirmation, step 6 after it — **accepted**; step
     6 now says the epic exists since step 5.
  2. The checks cannot detect a lost rule — **accepted**; check 6 compares the owner's
     own lines with the old file by script. The generic half is still checked by eye.
  3. Check 3 bans "above", which the text uses — **accepted**; the check drops it.
  4. "Success criteria" is in the rule map but not in the text — **accepted**; step 3
     names it.
  5. No wait after the approaches unless a choice is measured — **accepted**; step 4
     says "Then wait for my choice".
  6. "Choosing project skills" and the `AWAITING USER DECISION` sentence sit after
     "Stop" — **accepted**; the sentence moved to the top of the process, step 7 names
     the skill choice.
  7. Step 2 lets the agent decide what a measurement settles, step 4 forbids selecting
     a measured option — **rejected** for this change: the old file holds the same two
     sentences, and a fix would change a rule. Recorded in `TODO.md ## Discovered`.
  8. The `AWAITING USER DECISION` rule is only a pointer to the global `CLAUDE.md` —
     **rejected**: the old file is a pointer too, and every session loads that file.

---

## 2026-10-03 — The decision log shrinks; agents commit

Epic: [decision-log-cut.md](decision-log-cut.md)

From the `## Discovered` entry about the decision log that only grows.

**Understanding summary (confirmed by the owner)**

- The decision log stops growing without limit. Each decision shrinks to one short
  paragraph when its work is closed.
- The paragraph holds the decision and the rejected options by name, so agents still
  see what was refused.
- Brainstorming writes the full entry and the short form. A script cuts later; no
  model writes at cut time.
- The full text stays in git history. It is for the owner, not for agents.
- Agents commit by themselves: brainstorming once at its end, `/goal` once per closed
  item after the cut. No push.
- Success: the MeshBowl log drops from about 29,000 tokens to 4,000–5,000 and stays
  near that size.
- Non-goals: push, a separate archive file, a change to how epics are written, a
  change to `TODO_DONE.md`.

**Assumptions, confirmed by the owner**

- The cut also removes the understanding summary and the assumptions of a session.
  The dated heading and the `Epic:` line stay.
- A superseded decision keeps its short form with a "Superseded by" note. This
  replaces "never delete them" as the only rule.
- Each `## Now` item names its decision IDs. A decision is closed when `TODO.md` no
  longer names it. A decision with no item shrinks at the next run after its commit.
- The script skips any text that is not in the last commit.
- The agent commits only files it changed and writes the message from memory.
- No git repo: no commit, no cut.
- It applies to all projects, because the skills are global.
- No new rule about reading the log.
- `PLAN.md` gets one line: the change touches both skills and every project.

### D28 — A closed decision shrinks to its heading and one `**Short:**` paragraph

**Short:** A closed decision keeps its heading and one paragraph: the decision and
the rejected options by name; the full text lives in git history, for the owner.
Rejected: the log as a search-only archive (agents lose the rejected options);
deleting old decisions whole (an agent proposes a rejected option again); moving the
rejected options into the epics (every cut must edit an epic); an archive file (git
already holds the text).

### D29 — A script cuts when `TODO.md` no longer names the decision

**Short:** Brainstorming writes the full decision plus its `**Short:**` paragraph;
`cut_log.py`, called by `move_done.py`, cuts a decision when `TODO.md` no longer
names its ID and git holds its text. Rejected: only the short form from the start
(the reasoning never reaches git); a cut on the owner's command (the log grows until
he remembers); a model that writes the short form at cut time (it must read the log).

### D30 — Agents commit their own work; nobody pushes

**Short:** Brainstorming commits once at its end; `/goal` commits once per closed
item, after the cut; the commit names its files; never push; never `git diff` for
the message. Rejected: only the owner commits (D9; he no longer wants to); commit
and push (hard to undo); a commit hook (fires on every stop, no message with
meaning); two commits around the cut (the brainstorming commit already holds the
full text).

### D31 — The old logs shrink once, through a file of short lines the owner reads

**Short:** Per project a model reads the log once and writes all short lines into
one file; the owner reads it; the script puts the lines in and cuts. This repo
first, with a measurement, then MeshBowl and craftland. Rejected: the model edits
the log decision by decision (74 edits send the session 74 times); no owner check
(150+ short forms nobody read).

- **Decided (owner, 2026-10-03).**
- **Why:** cost, estimated: about 29,000 tokens read and 4,000 written for each of
  MeshBowl and craftland, 8,000 and 1,500 here. The "60 tokens per decision" behind
  the gain is a guess; this repo's result is measured before the other two run.

**Review (owner's request, 2026-10-03):** one Skeptic helper, 33,489 tokens
(measured). Verdict: REVISE, then accepted by the owner. Objections:

1. An ID range in `TODO.md` protects only its ends; a reworded item loses its IDs —
   **accepted** for ranges: the script reads a range as all its numbers. The rest is
   a recorded risk.
2. CRLF against LF makes every block "not committed"; `&&` fails in PowerShell 5.1 —
   **accepted**; the script compares without line endings, `move_done.py` calls the
   cut, the commit command uses `;`.
3. A plain commit takes the owner's staged files; the agent forgets files; the
   script's files are left out — **accepted**; the commit names its files, always
   with `TODO.md`, `TODO_DONE.md` and the log, and `git status --short` runs after it.
4. A heading with a hyphen is deleted as session text; the top of a file is deleted —
   **accepted**; any heading that starts with an ID is a decision, and text above the
   first heading stays.
5. Session text has no git check — **accepted**. Assumptions disappear — **rejected**:
   the owner confirmed it; a lasting limit belongs in the epic.
6. The one-time shrink is not reviewed; the lines file can break — **accepted**; the
   owner reads the file in each project, and the script refuses a broken file and
   lists decisions without a line.
7. Failures are silent — **accepted**; the script prints counts by reason, and the
   skill says what to do on an error.
8. The short form can get old; an item can reopen — **rejected**: `/goal` never
   changes a decision, and brainstorming writes a new paragraph when one changes.
9. A "Superseded by" note after a blank line would be cut — **accepted**; the script
   keeps such a line.
10. No rule about reading the log — **rejected**: the owner confirmed none is needed.
    The 60 tokens are a guess — **accepted**; a measurement step was added. The
    commits save no tokens — true; the owner wants them for comfort.
