# Decision log — workflow

Decisions about the global workflow: `~/.claude/CLAUDE.md` and the
`brainstorming` and `autonomous-development` skills. Designs live in the other
files of this folder. Superseded decisions are marked, never deleted.

## 2026-09-29 — Split closed items out of `TODO.md`

### D1 — `TODO_DONE.md` is an archive that agents may search

**Short:** Closed items move to `TODO_DONE.md`; agents search it by keyword and read only the matching item, never whole. It is history, not truth. Rejected: an archive only the owner reads (agents lose past specs); no archive, only `CHANGELOG.md` and git history (slow to search).

### D2 — Projects use the global `autonomous-development`; local copies go

**Short:** Every project uses the global `autonomous-development`; the project copies in MeshBowl and craftland are deleted. Cloud sessions and routines do not have the skill. Rejected: update the copies (they never run locally and go stale); leave them (they mislead).

### D3 — A script moves closed items

**Short:** `move_done.py` moves every ticked item from `TODO.md` to `TODO_DONE.md` and checks that nothing is lost before it writes. Rejected: the agent moves items by hand (700–1,000 output tokens per item); shell line ranges (nothing checks them).

### D4 — No hook guards `TODO_DONE.md`; the rule alone holds

**Short:** No hook blocks a full read of `TODO_DONE.md`; the `CLAUDE.md` rule and the file's header are the only guard. Revisit if a full read shows up in a transcript. Rejected: a `PreToolUse` hook that refuses a whole read (one more script and settings entry to maintain).

## 2026-10-01 — The workflow moves into its own git repo

### D5 — The repo holds the only copy of the workflow

**Short:** The workflow lives and is edited only in the repo; `~/.claude` points at it. A branch switch or an uncommitted edit is live in every project at once. Rejected: a mirror repo fed by a sync script (copies drift, a sync overwrites repo edits); a Claude Code plugin (prefixes skill names, no place for `CLAUDE.md`).

### D6 — An import line for `CLAUDE.md`, junctions for the skills, `link.ps1`

**Short:** `~/.claude/CLAUDE.md` is one `@` import of the repo's file; the skill folders are junctions; `link.ps1` remakes them without admin rights. Rejected: a file symlink (needs Developer Mode or admin); a hard link (breaks when git rewrites the file); a copy script (a second copy, against D5).

### D7 — The GitHub repo is private

**Short:** The GitHub repo is private. Rejected: a public repo (license and credit work for the community `brainstorming` skill; the commit email and personal notes would be public).

### D8 — The backups become the first commits

**Short:** The old backups became the first commits, each on its real date; then the backups left `~/.claude`. Rejected: start the history on the setup day and keep the backups as files (git replaces backup folders).

### D9 — `/goal` makes the setup commits; afterwards only the owner commits

**Short:** `/goal` made the setup commits; afterwards only the owner committed.
Rejected: agents commit their own changes; the owner makes the setup commits too.
Superseded by D30: the owner no longer wants to commit by hand.

## 2026-10-01 — Archive the skill pack; projects choose their skills

### D10 — The skill pack moves to `~/.claude/skills-archive/`

**Short:** The skill pack moved to `~/.claude/skills-archive/`, which Claude Code does not scan. Rejected: delete the pack (skills must stay easy to get back); keep it in the list (about 7,500 tokens per session, almost none of it runs).

### D11 — The initial brainstorming picks a project's skills; an on-demand finder later

**Short:** A step in `brainstorming` proposes library skills after the core design of a new project or phase; the owner picks. Rejected: only a global finder skill (the owner does not know the skills, so the choice belongs with the design; the finder came later, D15); a hook that pastes a typed `/name` skill in (one more script, no help when the agent needs a skill).

### D12 — The project's `CLAUDE.md` gets a line only for a special trigger

**Short:** Brainstorming adds a line to the project's `CLAUDE.md` only for a skill whose trigger its own description does not state. Rejected: a line for every chosen skill (repeats the skill list in every session and can drift); no line ever (a special trigger is a project rule).

### D13 — A project gets a copy of a skill, not a link

**Short:** A project gets a copy of a library skill, not a link. Rejected: a junction to the library folder (not in the project's git, does not reach cloud sessions, git on Windows handles links badly).

### D14 — `~/.claude/skills/synced` stays; check 6 does not count it

**Short:** `~/.claude/skills/synced` stays; it holds the 9 skills of the owner's claude.ai account, and the size check does not count it. Rejected: move it to the library too (Claude Code owns the folder and would create it again).

## 2026-10-02 — A finder for library skills

### D15 — A global `find-skill` skill, started by the owner or the agent

**Short:** A global `find-skill` skill, started by the owner (`/find-skill <topic>`) or by the agent alone; it uses the skill now and offers once to copy it into the project. Rejected: only the owner or only the agent starts it; never copy; always copy without asking; a rule in the global `CLAUDE.md` instead of a skill (about 300 tokens in every session, no command).

### D16 — A model matches skills: Haiku for `find-skill`, Sonnet for brainstorming

**Short:** A helper model read all library descriptions and picked: Haiku for `find-skill`, Sonnet for brainstorming. Rejected then: a keyword grep; a ranking script; one model everywhere. Superseded by D19: one search cost 400,000–900,000 tokens.

### D17 — A list file, refreshed by a fingerprint on every search

**Short:** `skill_index.py` keeps `INDEX.txt` in the library and rebuilds it only when a fingerprint of every skill's folder name, `SKILL.md` size and change time differs. Rejected: a background watcher; a rebuild by hand; a newest-change-date check (misses a folder copied in with old dates); a hash of all file contents (reads every file on every search).

### D18 — `find-skill`'s description starts with "MUST be used first"

**Short:** The `find-skill` description starts with "MUST be used first" (v3), so the agent starts the skill alone. Rejected: the first wording (started in 0 of 10 runs); v2 "Use BEFORE you write, review or debug code" (2 of 5 on a bot task); a trigger line in the global `CLAUDE.md` (ruled out by D15).

## 2026-10-03 — The `find-skill` search by keywords

### D19 — A script matches skills by keywords; no model reads the list

**Short:** `skill_index.py search <word>...` matches the agent's words against each skill's name, description and keywords and prints at most 8 skills; the main agent calls it, also from brainstorming. Rejected: a helper that reads the whole list (407,000–897,000 tokens per search); a shorter list with cut descriptions; keeping the first build.

### D20 — A model writes 20 or more synonym keywords per skill, once

**Short:** Each `INDEX.txt` line holds 20 or more generated synonym keywords; Sonnet writes them in batches, once, and only on `/find-skill --keywords`. Rejected: keywords taken by script from the name and description (repeat what is matched anyway); filling missing keywords during a search (a normal search must spend no model tokens); Haiku.

### D21 — The auto-start wording is paused until the search is cheap

**Short:** The auto-start wording of D18 was paused until the search was cheap. Rejected: keep D18 live while the cost is fixed (a search on every coding task at 400,000–900,000 tokens); keep everything as is.

### D22 — A Sonnet helper picks from the script's results

**Short:** A Sonnet helper picked from the script's result lines, at most 3 skills per topic. Rejected then: the helper also runs the script. Superseded by D23: the helper adds tokens and saves none.

### D23 — No helper: the main agent picks from the script's results

**Short:** No helper: the main agent picks from the script's result lines, also in brainstorming. The project `.claude/CLAUDE.md` tells the agent to refuse a design that raises token use and to explain why. Rejected: a Sonnet helper for the pick (15,000–30,000 tokens of start-up text; the lines are already in the main agent's context).

### D24 — The keyword check uses a one-topic query; the search stays as it is

**Short:** The real-library keyword check uses a one-topic query, `search messaging chatbot commands`; the ranking and the limit of 8 results stay. Rejected: a ranking where a name match no longer beats a keyword match; more than 8 results (more tokens on every search).

## 2026-10-03 — `autonomous-development` stops reading the project `CLAUDE.md`

### D25 — The "Start" step drops the project `CLAUDE.md` and says it is already loaded

**Short:** The "Start" step of `autonomous-development` no longer lists the project `CLAUDE.md`, and a note says it is already in context and must not be read. Rejected: drop the file with no note (agents read it from habit); remove the "(global `CLAUDE.md`, Files)" pointer (it asks for no read).

## 2026-10-03 — A design review runs only when the owner asks

### D26 — One Skeptic helper, on the owner's request only

**Short:** A design review runs only on the owner's request: one read-only helper plays the Skeptic, the main agent plays the other roles. Rejected: the agent starts reviews alone (token cost in every session); all roles in the main agent (no real second opinion); four real helpers (60,000–120,000 tokens per review).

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

## 2026-10-03 — Result reports in closed items

From a `## Discovered` entry: closed items often carry a long result report that
repeats their `CHANGELOG.md` entry. Measured 2026-10-03: craftland 7 of 24 closed
items, about 6,300 characters (about 1,600 tokens) in total, written on 2026-09-06,
before the `TODO_DONE.md` split; MeshBowl 0 of 22; this repo 0 of 9. No rule asks
for a report: the `autonomous-development` skill says only to tick the item and run
the script.

### D32 — No rule against result reports in closed items

**Short:** Nothing changes: the current rules do not produce the reports, and the
old ones stay in craftland's `TODO_DONE.md`. Assumption: the habit does not return;
if it does, a report costs about 230 output tokens per item, and this decision is
open again. Rejected: one sentence in the `autonomous-development` skill (about 15
tokens in every `/goal` session, no measured gain); that sentence plus deleting the
7 old reports (agents never read `TODO_DONE.md` whole, and it rewrites history).

## 2026-10-03 — craftland's `TODO.md` gets the two standard sections

Epic: [craftland-todo-sections](craftland-todo-sections.md)

From a `## Discovered` entry: craftland's `TODO.md` has an empty `## Now` and 16
open items in 5 other sections.

**Understanding.** A one-time reshape of craftland's `TODO.md` to `## Now` and
`## Discovered` only, so `/goal` behaves there as in every other project. Items
move word for word; nothing is deleted without a new home. No script, skill text
or global rule changes. Done when every open item sits in one of the two sections
and the move script still runs clean. Not a goal: improving the items, or deciding
anything in craftland's game design.

**Assumptions.** Gear Store stages 1–6 are ready, as the file itself says. The two
networking items go last, by the owner's rule of 2026-09-06. The playtest item
stays unticked and waits for the owner. Four items without build steps or pass
criteria become `## Discovered` facts. "Tests to keep green" repeats craftland's
`CLAUDE.md`, except one fact. The Gear Store epic already holds the "not in this
build" list.

### D33 — craftland's `TODO.md` is brought in line; the global rule stays

**Short:** Once, craftland's ready items go under `## Now` (Gear Store stages 1–6,
then networking), four unready items and two loose facts go to `## Discovered`, and
the five extra headings and "Tests to keep green" leave the file. Rejected: a
sentence in the global `CLAUDE.md` that allows extra sections (every session in
every project loads it, and `## Now` stops meaning "specified"); leaving it
(`/goal` in craftland finds nothing, or takes unchecked items).

### D34 — `/goal` does the reshape, by targeted edits

**Short:** A `## Now` item in this repo; `/goal` reads the file once and sends
targeted `Edit` calls in one turn. The owner chose this knowing the cost: an
estimated 10,000–15,000 extra tokens, once, for a new session's start-up text, the
design and a second read. Rejected: the edit in the brainstorming session that
already held the file (about 1,000 output tokens; the owner kept the split between
deciding and executing); the owner by hand (about 10 minutes of his time); one
`Write` of the whole file (about 3,000 output tokens for text that does not change).

## 2026-10-03 — A blank line moves away with the last item of a section

From a `## Discovered` entry: `move_done.py` gives the blank lines after an item to
that item, so when the last item of a section moves, an open item can run straight
into the next `## ` heading. Seen once, in craftland's 2026-09-29 rollout; D33
removes that spot. The script still reads such a file correctly, and Markdown still
renders the heading.

### D35 — The missing blank line before a heading stays as it is

**Short:** Nothing changes in `move_done.py`: the defect is cosmetic and misleads
no agent or script. Rejected: the script restores one blank line before each `## `
heading after a move (no cost per session, but an estimated 15,000–20,000 tokens
for one `/goal` run, spent on looks).

## 2026-10-03 — Brainstorming stops the owner once

Epic: [brainstorming-one-gate](brainstorming-one-gate.md)

From a `## Discovered` entry written by the owner: after he confirmed the
Understanding Lock, the model offered three ways "how to carry it out", one of them
"do it in this session", and then asked for a second confirmation.

**Understanding.** The `brainstorming` skill stops the owner once per topic, not
three times. Real design and architecture choices stay his; they come as questions
before the confirmation. The forced "2–3 approaches" step and the second
confirmation go away. The skill never offers options about who does the work or
how. Not a goal: changing what counts as the owner's decision, or changing `/goal`.

**Assumptions.** Only `skills/brainstorming/SKILL.md` changes. "Keep it simple, no
speculative features" moves into the gate. Rejected alternatives still go to this
log. The older epic keeps its copy of the text as history. The open finding about
what a measurement settles stays its own entry. Token effect, estimated: about 100
tokens less skill text, two turns less per topic. Test: one headless session of at
most 4 calls.

**Risk.** The model may put a real choice among the assumptions. The owner reads
that list before he confirms; the same risk exists in the old text.

### D36 — One gate: understanding and design in one message, then write and commit

**Short:** Steps 3–5 of the brainstorming skill become one step: understanding,
design, assumptions and open questions in one message, one confirmation, then
persist and commit. Real design choices are step 2 questions; options about who
does the work or how are never offered. A review asked for at the gate runs on the
epic file before the rest is written. Rejected: two stops, with the approach step
only for real choices (one more turn per topic); three stops plus a ban on "who
does it" options (the flow stays long).
