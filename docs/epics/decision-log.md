# Decision log — workflow

Decisions about the global workflow: `~/.claude/CLAUDE.md` and the
`brainstorming` and `autonomous-development` skills. Designs live in the other
files of this folder. Superseded decisions are marked, never deleted.

## 2026-09-29 — Split closed items out of `TODO.md`

Epic: [todo-done-split](todo-done-split.md)

### D1 — `TODO_DONE.md` is an archive that agents may search

**Short:** Closed items move to `TODO_DONE.md`; agents search it by keyword and read only the matching item, never whole. It is history, not truth. Rejected: an archive only the owner reads (agents lose past specs); no archive, only `CHANGELOG.md` and git history (slow to search).

### D2 — Projects use the global `autonomous-development`; local copies go

**Short:** Every project uses the global `autonomous-development`; the project copies in MeshBowl and craftland are deleted. Cloud sessions and routines do not have the skill. Rejected: update the copies (they never run locally and go stale); leave them (they mislead).

### D3 — A script moves closed items

**Short:** `move_done.py` moves every ticked item from `TODO.md` to `TODO_DONE.md` and checks that nothing is lost before it writes. Rejected: the agent moves items by hand (700–1,000 output tokens per item); shell line ranges (nothing checks them).

### D4 — No hook guards `TODO_DONE.md`; the rule alone holds

**Short:** No hook blocks a full read of `TODO_DONE.md`; the `CLAUDE.md` rule and the file's header are the only guard. Revisit if a full read shows up in a transcript. Rejected: a `PreToolUse` hook that refuses a whole read (one more script and settings entry to maintain).

## 2026-10-01 — The workflow moves into its own git repo

Epic: [workflow-repo](workflow-repo.md)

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

Epic: [skill-archive](skill-archive.md)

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

Epic: [skill-finder](skill-finder.md)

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

### D27 — The skill becomes one text in the order the work runs

**Short:** `skills/brainstorming/SKILL.md` is one text in the order the work runs; each step holds its final rule. Rejected: the same with two parts in their own files, read on demand (an agent can skip the read where it matters); keep the two halves and cut only the overridden text (the split stays).
Superseded by D50: only for the auto triage, whose rules live in a side file read in an auto run; the rest of the skill stays one text.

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

### D32 — No rule against result reports in closed items

**Short:** Nothing changes: the current rules do not produce the reports, and the
old ones stay in craftland's `TODO_DONE.md`. Assumption: the habit does not return;
if it does, a report costs about 230 output tokens per item, and this decision is
open again. Rejected: one sentence in the `autonomous-development` skill (about 15
tokens in every `/goal` session, no measured gain); that sentence plus deleting the
7 old reports (agents never read `TODO_DONE.md` whole, and it rewrites history).

## 2026-10-03 — craftland's `TODO.md` gets the two standard sections

Epic: [craftland-todo-sections](craftland-todo-sections.md)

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

### D35 — The missing blank line before a heading stays as it is

**Short:** Nothing changes in `move_done.py`: the defect is cosmetic and misleads
no agent or script. Rejected: the script restores one blank line before each `## `
heading after a move (no cost per session, but an estimated 15,000–20,000 tokens
for one `/goal` run, spent on looks).

## 2026-10-03 — Brainstorming stops the owner once

Epic: [brainstorming-one-gate](brainstorming-one-gate.md)

### D36 — One gate: understanding and design in one message, then write and commit

**Short:** Steps 3–5 of the brainstorming skill become one step: understanding,
design, assumptions and open questions in one message, one confirmation, then
persist and commit. Real design choices are step 2 questions; options about who
does the work or how are never offered. A review asked for at the gate runs on the
epic file before the rest is written. Rejected: two stops, with the approach step
only for real choices (one more turn per topic); three stops plus a ban on "who
does it" options (the flow stays long).

## 2026-10-03 — What a measurement settles in brainstorming

Epic: [brainstorming-one-gate](brainstorming-one-gate.md)

### D37 — A measurement settles facts and cheap build details, never a design choice

**Short:** Step 2 of the brainstorming skill drops "or a measurement" from the list
of things the agent decides alone and says instead: a measurement settles a fact,
and a build detail that is cheap to undo; it never settles a design or architecture
choice. Rejected: a measurement settles nothing (every measured build detail
becomes a question for the owner); leaving the text (the two lines still read as a
conflict, D27 objection 7).

## 2026-10-03 — Cheaper sessions: start-up text, triage, calls, stops, dead text

Epic: [cheaper-sessions](cheaper-sessions.md)

### D38 — Five unused features leave the start-up text of every session

**Short:** User settings switch off the Artifact tool and the claude.ai connectors
and make 27 skills slash-only (9 office, 17 built-in, `clean-code`); the Godot
server moves from the user scope to the three Godot folders. A changed tool list
loses the shared cache, so the Artifact switch comes out again if it saves under
2,000 tokens; count that cost before any later change of the tool list. Rejected:
leaving the start-up text (about 14,000 unused tokens in every call);
`disableBundledSkills` (takes `/init` from the owner); bare names for the office
skills (would hide a project's own copy of `pdf` or `docx`); leaving the Artifact
tool on (gives up about 800 units per call to avoid about 44,000 at a start after
an idle hour).

### D39 — `/brainstorming triage` sorts up to 10 queue entries in one session

**Short:** On request only, one session routes up to 10 `## Discovered` entries to
fix, drop or design, after it read what each names and the decisions that touch it;
the owner confirms the list once; a fix gets a `## Now` item and a drop a short
decision, with no epic file; a design entry stays, marked `[design]`, and later
triages skip it. Rejected: one entry per session for everything (two sessions for a
one-line fix; D32 and D35 took a session each to change nothing); a triage every
time the queue is opened (longer sessions when the owner wants one entry); `/goal`
fixing small findings without brainstorming (only brainstorming writes `## Now`);
routing from the entry's one line without reading (a fix that an old decision
rejected would cost a `/goal` run).

### D40 — Reads go out together, and closing an item is one command

**Short:** Brainstorming step 1 says to send the reads together, not one by one;
`autonomous-development` reads `PLAN.md` and `TODO.md` in one turn and closes an
item with one command that runs `move_done.py` and the commit; the brainstorming
skill now says that a small fix may skip the epic file. Rejected: telling the agent
to read less for a queue entry (the one known design mistake came from missed
cases); a script that prints the start files (code and tests for what one command
does); a list of all decision titles at every start (more text per session, no
measured gain); `move_done.py --tick --commit` (a `/goal` run to build, one call
saved per item).

### D41 — A stop ends with its question and says what the owner needs

**Short:** At a `/goal` stop the new queue entries come in full and the older ones
as a count per phase, the question stands directly above the `AWAITING USER
DECISION` line, and each commit is named by its short hash; brainstorming explains
every term a choice depends on, adds a "Risks" part to its one confirmation
message, and ends by naming the files, the commit and what is ready for `/goal`, or
that nothing is. Rejected: the full queue at every stop (150–500 output tokens each
time, and it hid the question); a "question last" line in the global `CLAUDE.md`
(every session loads it); leaving the "Risks" part out (step 5 demands acknowledged
risks that no step showed).

### D42 — Dead text leaves the two skills

**Short:** `autonomous-development` loses step 9, "Re-read `PLAN.md`", and its two
side files; their few useful lines move into the skill; in brainstorming "the
player" becomes "the user". Rejected: keeping `verification.md` and `recovery.md`
(read 7 times in 28 runs for nothing they add); trimming the global `CLAUDE.md`
(1,400 tokens, under 1% to gain); keeping step 9 (no agent followed it in 14 runs).

## 2026-10-03 — Queue triage: four phase 1 findings

### D43 — The library skill `imagen` gets a one-line description

**Short:** The empty `description:` of `~/.claude/skills-archive/imagen/SKILL.md`
becomes one line taken from the skill's own "Overview" and "When to Use" text, and
the list file is refreshed. Rejected: leaving it empty (the keywords make it
findable since D20, but a project that copies it would list a skill with no text).

### D44 — The cut design names the real line endings of the two skill files

**Short:** The sentence under "The skill texts" in `decision-log-cut.md` now says
that `autonomous-development/SKILL.md` has CRLF and `brainstorming/SKILL.md` has LF.
Rejected: leaving the wrong sentence (a later item that quotes it would convert a
file).

### D45 — The four lost design links come back as `Epic:` lines

**Short:** The sessions of D1–D4, D5–D9, D10–D14 and D15–D18 in this log get an
`Epic:` line each, for `todo-done-split`, `workflow-repo`, `skill-archive` and
`skill-finder`; `cut_log.py` stays as it is. Rejected: teaching the script to keep
`Design:` lines (the one-time shrink of D31 is over, and new sessions write
`Epic:`).

### D46 — craftland's `D24b` heading stays; the script does not learn letters

**Short:** Dropped by the owner: `cut_log.py` still reads an ID as `D<number>`, so
craftland's `D24b` is never cut, at about 400 tokens (estimate) per whole read of
that log. Rejected: renaming the heading in craftland (touches another project's
IDs); letter suffixes in the script (code and tests for one heading).

## 2026-10-05 — An auto triage with a Jev check

Epic: [auto-triage](auto-triage.md)

**Understanding summary**

- What: `/brainstorming triage auto [pass line]` is the normal triage plus one layer.
  Opus proposes a decision for each design entry; a script checks it and asks Jev;
  what passes is written without the owner.
- Why: small decisions that are easy to undo should not stop the owner.
- Who: the owner, in every project that uses the workflow.
- Limits: important or hard-to-undo decisions stay the owner's; lowest token cost;
  the normal triage and one-entry sessions do not change.
- Success: a light entry becomes a `## Now` item with no question; a heavy one always
  reaches the owner; with no key or no network everything reaches him.
- Not goals: no building, no start on its own, no change to `/goal` or to the global
  `CLAUDE.md`.

**Assumptions**

- One list of what is the owner's serves all projects.
- Jev also answers whether a proposal changes stored data, money spent or an external
  service; at 0.5 or above the proposal goes to the owner.
- Each auto run sends the project line, the entries' text and the proposals to
  OpenRouter.
- The key is the user variable `OPENROUTER_API_KEY`, set once by the owner. The script
  reads no `.env` file.
- The script is plain Python with no packages. It takes the entry text from `TODO.md`
  and the project line from `PLAN.md`.
- A run commits twice at most.
- The test cases are new and general. No MeshBowl text is copied into this repo.
- The global `CLAUDE.md` gets no new text. If the test session shows an agent that
  refuses to decide alone, `/goal` stops and reports.
- No library skills for phase 3: the owner let the skill search be skipped.
- `/goal` runs one headless test session of at most 3 calls and about 15 Jev calls.

### D47 — Opus proposes a decision; a script checks three facts and asks Jev

**Short:** In an auto triage Opus writes a short proposal for a design entry;
`judge.py` sends it to the owner on a "yes" fact — stored data, a recorded decision,
outside the git folder — and otherwise asks Jev (`typesafe/jev-1.13` on OpenRouter),
which scores it against a written list of what is the owner's; a missing key, no
answer or a broken answer also sends it to the owner. Rejected: Jev on the bare entry
(it passed 0 of 16 real entries); no Jev, with Opus checking its own proposal (no
second opinion); a Claude helper as the judge (15,000–30,000 tokens of start-up text
per call).

Measured 2026-10-04 on the 16 open entries of MeshBowl and this repo. On the bare
entry no real entry passed a safe line. On 11 proposals for 8 of these entries the 5
heavy ones scored 0.06–0.12 and the 5 light ones 0.41–0.79. Jev cannot see the
decision log: it gave 0.70 to a proposal that changes D18, so a recorded decision is a
fact, not a question. The owner chose this knowing the cost: an estimated
8,000–11,000 units per run and one `/goal` run to build.

### D48 — The owner starts an auto triage and sets the pass line; the run only decides

**Short:** `/brainstorming triage auto [pass line]` runs only on the owner's command,
writes decisions and `## Now` items and builds nothing; a proposal passes at Jev's
score 0.65 or above unless the owner gives another number. Rejected: one run that
decides and builds (no token gain, and nothing stops a build the owner would drop); a
start after every `/goal` run (refused on token cost: an estimated 80,000–150,000
units per run, work started on its own); a pass line fixed in the script (the owner
wants to move it per run).

The run keeps the split of D34: brainstorming decides and `/goal` builds. The owner
sees the `## Now` list before any build tokens are spent. At 0.65 the test passed 3 of
5 light proposals and no heavy one.

### D49 — Jev sees only design entries; fix and drop are written at once

**Short:** An auto triage routes entries to fix, drop and design as the normal triage
does and takes `[design]` entries too; every fix, every drop and every passed proposal
is written without the owner, marked "Decided by the model"; a fix with a "yes" fact
counts as design; an entry the run cannot close gets `[owner]`, which both triages
skip. Rejected: a Jev check of fix and drop too (the owner: they are simple and
decided); fix and drop wait for the owner's one confirmation (a run with them would
always stop); no new mark (later runs would propose for the same entries again).

The owner's correction at the confirmation: the auto triage is the normal triage plus
one layer, and Jev works only with design entries. He chose "written at once" knowing
that neither he nor Jev checks a fix or a drop before it is written. He sees them in
the report and can delete a `## Now` item before `/goal` builds it.

### D50 — The auto triage rules live in a side file

**Short:** `skills/brainstorming/SKILL.md` gets one sentence, and the rules of the
auto triage live in `skills/brainstorming/auto-triage.md`, read in an auto run in the
same turn as `TODO.md`; this changes D27 for the auto triage only. Rejected: the rules
inside the skill (about 380 tokens in every brainstorming session, about 0.5% of a
median session, for a command used only sometimes).

The first estimate for the rules inside the skill was 200–250 tokens; the written text
needs about 380. The owner chose the side file: about 40 tokens in the skill and about
450 in the file. The read costs no extra call, because it goes out with the read of
`TODO.md`. If real sessions show a skipped read, this decision is open again.

### D51 — The review of the auto triage: REVISE, twelve objections

**Short:** After a Skeptic review the design changed: an entry marked `[design]` stays
a design entry in an auto run; a proposal names its entry by the entry's first words;
a first call checks the pass line and the key before any proposal work; Opus searches
the decision log again for what a proposal changes; the owner confirms a stopped
proposal by its number; taking a decision back needs brainstorming, not a deleted
`## Now` item; the live check also holds two "nothing changes" cases that must be
stopped and two probes; after 5 auto runs with no entry decided without the owner the
feature goes. Rejected: removing the sentence in the skill (the smallest pointer for
the command the owner chose); a second test session for the failure path, and one for
a one-entry session on an `[owner]` entry (150,000–300,000 units each).

The owner asked for the review on 2026-10-05, after the design was committed, and said
"accept all". One helper played the Skeptic; it used 105,775 tokens by the harness's
count. The side file grew to about 680 tokens. The new cases are not measured yet; the
live check of `/goal` measures them.

1. A heavy change in light words can pass, because Jev reads only what Opus writes
   and Opus states the facts (Skeptic, high). Accepted in part: the second search of
   the log, and the design says that `touch` changed no measured result. The core
   risk has no cheap fix and stays.
2. Opus picks the route, and so whether a check happens (Skeptic, high). Accepted: an
   entry marked `[design]` stays design; the test session checks that the licence
   entry stays the owner's.
3. "Nothing changes" keeps every fact at "no", and no case tested it (Skeptic,
   medium). Accepted: two cases that must be stopped, two probes.
4. The gain is an estimate, and a missing key is found late (Skeptic, medium).
   Accepted: the `--check` call and the revisit after 5 runs. Rejected: removing the
   sentence in the skill.
5. The entry number is counted by hand (Skeptic, medium). Accepted: the entry's first
   words; input that is not UTF-8 is refused.
6. The side file says nothing about a failed script (Skeptic, medium). Accepted: one
   sentence. Rejected: a second test session.
7. "Easy to undo" is a guess before the build, and a deleted `## Now` item leaves the
   decision valid (Skeptic, medium). Accepted: the wording, and taking back goes
   through brainstorming.
8. The normal triage does change in one point, and no test covers a one-entry session
   on an `[owner]` entry (Skeptic, low). Accepted: the wording. Rejected: a test
   session.
9. Nothing lasting says what leaves the machine (Constraint Guardian). Accepted: a
   section in the design and a sentence in the README.
10. A slow Jev could hit the shell's two-minute limit (Constraint Guardian). Accepted:
    60 seconds in total.
11. One word "confirm" would accept every stopped proposal (User Advocate). Accepted:
    by number; a proposal not named stays the owner's.
12. The score in the log has no name, and a pass line with a comma fails (User
    Advocate). Accepted: `(Jev 0.72)`, and a comma counts as a point.
