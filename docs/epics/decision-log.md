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

**Short:** The GitHub repo is private. Rejected: a public repo (license and credit work for the community `brainstorming` skill; the commit email and personal notes would be public). Superseded by D201: the owner made the repo public on purpose, about 2026-12-20.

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

**Short:** A global `find-skill` skill, started by the owner (`/find-skill <topic>`) or by the agent alone; it uses the skill now and offers once to copy it into the project. Rejected: only the owner or only the agent starts it; never copy; always copy without asking; a rule in the global `CLAUDE.md` instead of a skill (about 300 tokens in every session, no command). Superseded by D56 for the agent's own start: the agent started the skill alone in 0 of 26 real sessions.

### D16 — A model matches skills: Haiku for `find-skill`, Sonnet for brainstorming

**Short:** A helper model read all library descriptions and picked: Haiku for `find-skill`, Sonnet for brainstorming. Rejected then: a keyword grep; a ranking script; one model everywhere. Superseded by D19: one search cost 400,000–900,000 tokens.

### D17 — A list file, refreshed by a fingerprint on every search

**Short:** `skill_index.py` keeps `INDEX.txt` in the library and rebuilds it only when a fingerprint of every skill's folder name, `SKILL.md` size and change time differs. Rejected: a background watcher; a rebuild by hand; a newest-change-date check (misses a folder copied in with old dates); a hash of all file contents (reads every file on every search).

### D18 — `find-skill`'s description starts with "MUST be used first"

**Short:** The `find-skill` description starts with "MUST be used first" (v3), so the agent starts the skill alone. Rejected: the first wording (started in 0 of 10 runs); v2 "Use BEFORE you write, review or debug code" (2 of 5 on a bot task); a trigger line in the global `CLAUDE.md` (ruled out by D15). Superseded by D56: the wording started the skill in 0 of 26 real sessions.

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
Superseded by D64: only for auto design sessions, where Jev's score, a changed decision or a phase starts the review and the session's verdict is final; elsewhere a review still runs only on the owner's request.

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

### D47 — Opus proposes a decision; a script checks three facts and asks Jev

**Short:** In an auto triage Opus writes a short proposal for a design entry;
`judge.py` sends it to the owner on a "yes" fact — stored data, a recorded decision,
outside the git folder — and otherwise asks Jev (`typesafe/jev-1.13` on OpenRouter),
which scores it against a written list of what is the owner's; a missing key, no
answer or a broken answer also sends it to the owner. Rejected: Jev on the bare entry
(it passed 0 of 16 real entries); no Jev, with Opus checking its own proposal (no
second opinion); a Claude helper as the judge (15,000–30,000 tokens of start-up text
per call).

### D48 — The owner starts an auto triage and sets the pass line; the run only decides

**Short:** `/brainstorming triage auto [pass line]` runs only on the owner's command,
writes decisions and `## Now` items and builds nothing; a proposal passes at Jev's
score 0.65 or above unless the owner gives another number. Rejected: one run that
decides and builds (no token gain, and nothing stops a build the owner would drop); a
start after every `/goal` run (refused on token cost: an estimated 80,000–150,000
units per run, work started on its own); a pass line fixed in the script (the owner
wants to move it per run).
Superseded by D62: only for the rejected run that decides and builds, which
`auto_loop.py` now is on the owner's command; the auto triage itself still only
decides.

### D49 — Jev sees only design entries; fix and drop are written at once

**Short:** An auto triage routes entries to fix, drop and design as the normal triage
does and takes `[design]` entries too; every fix, every drop and every passed proposal
is written without the owner, marked "Decided by the model"; a fix with a "yes" fact
counts as design; an entry the run cannot close gets `[owner]`, which both triages
skip. Rejected: a Jev check of fix and drop too (the owner: they are simple and
decided); fix and drop wait for the owner's one confirmation (a run with them would
always stop); no new mark (later runs would propose for the same entries again).

### D50 — The auto triage rules live in a side file

**Short:** `skills/brainstorming/SKILL.md` gets one sentence, and the rules of the
auto triage live in `skills/brainstorming/auto-triage.md`, read in an auto run in the
same turn as `TODO.md`; this changes D27 for the auto triage only. Rejected: the rules
inside the skill (about 380 tokens in every brainstorming session, about 0.5% of a
median session, for a command used only sometimes).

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

## 2026-10-05 — Auto triage: six findings of phases 1 and 3

### D52 — The missing session text of D38–D42 is not written afterwards

**Short:** Decided by the model: dropped. The session of D38–D42 (commit 14b2384)
wrote no understanding summary and no assumptions into this log; that text goes
anyway once every decision of a session is cut (`decision-log-cut.md`), and D38–D42
are closed; the next full session (D47–D50, commit 5fdab67) wrote both. Rejected:
writing the text now (the cut would delete it); a new rule in the skill (step 4
already asks for the text).

### D53 — The design review's design names its second measured cost

**Short:** Decided by the model (Jev 0.84): `docs/epics/design-review.md` gets the
measured cost of the second review — 105,775 tokens by the harness's count, 2 tool
uses, 764 seconds — in its cost and risk parts, next to the first measurement; the
review itself stays as it is. Rejected: changing how the Skeptic helper gets the
design text.

### D54 — `judge.py` names the HTTP status of a broken answer

**Short:** Decided by the model (Jev 0.77): `judge.py` adds the HTTP status to a
broken answer, e.g. `owner bad-answer 401`, so the report shows the reason; the
proposal still goes to the owner. Rejected: a network call inside `--check`; stopping
the run with no marks written.

### D55 — A score just under the pass line still prints as the pass line

**Short:** Decided by the model (Jev 0.80): nothing changes. `judge.py` compares the
raw score and prints two decimals, so 0.647 at the pass line 0.65 prints `owner
0.65`; the word `owner` on the line is right, the case needs a score less than 0.005
under the pass line, and it was not seen live. Rejected: printing three decimals;
comparing the rounded score.

### D56 — `find-skill` starts only on the owner's command

**Short:** The auto-start wording leaves the `find-skill` description, so the skill
starts when the owner types `/find-skill <topic>`, and brainstorming still runs its
search; the agent started the skill alone in 0 of 26 real sessions on 3–4 Oct, and
the description cost about 110 tokens in each. This changes D15 and replaces D18.
Rejected: a stronger wording with new test runs; leaving the description as it is.

### D57 — The side file of the auto triage gets no permission rule

**Short:** Nothing changes: the owner starts an auto triage in an interactive
session, where the read of `auto-triage.md` worked on 2026-10-05, and a headless test
run allows the read with a flag. Rejected: a permission rule in the user settings;
moving the rules back into the skill text (against D50).

## 2026-10-05 — Auto triage: three findings of phases 1 and 3

### D58 — The skill finder's design no longer says the agent starts it alone

**Short:** Decided by the model: fixed. `docs/epics/skill-finder.md` still said in
three places that the agent starts `find-skill` alone — "What changes", "After a
match" and the first bullet under "Risks" — after D56 removed that; the three places
are brought in line with D56, and the measured parts stay. Rejected: leaving the text
(the design would contradict the live skill).

### D59 — The cost heading of the design review's design names its measured reviews

**Short:** Decided by the model: fixed. In `docs/epics/design-review.md` the heading
"Cost (estimates, not measured)" stood over a line with two measured values since D53;
it becomes "Cost (estimates, and two measured reviews)". Rejected: leaving the heading
(it contradicts the line under it).

### D60 — The auto triage report says what a confirmation does

**Short:** Decided by the model (Jev 0.66): step 6 of the auto triage rules
(`skills/brainstorming/auto-triage.md`, and its copy in `docs/epics/auto-triage.md`)
gets one more report line before the closing question: a proposal the owner confirms
by its number is written as the owner's decision and its entry leaves `## Discovered`;
a proposal the owner does not name stays in `## Discovered` with `[owner]`. The
question keeps its wording, and the side file grows by about 35 tokens, read only in
an auto run. Rejected: rewording the question alone; leaving the text as it is.

## 2026-10-05 — More review helpers on request: considered, not built

Epic: [design-review](design-review.md), "Considered and dropped: more helpers on

### D61 — The design review keeps its one Skeptic helper

**Short:** The design review stays as D26 set it: "review it" starts one Skeptic
helper, and the main agent plays the Constraint Guardian and the User Advocate; a
number after "review it" is not built. The owner first chose one real helper per role,
after the agent refused it for its token cost, and dropped it after the Skeptic review
of the proposal (8 objections, proposed verdict REVISE). Rejected: one real helper per
role on `review it 2` and `review it 3` (about 62,000–212,000 and 93,000–318,000
tokens per review, estimated from the measured Skeptic helpers); one helper that plays
several roles (an estimated 3,000–10,000 tokens per added role; the roles are less
separate).

## 2026-10-07 — The auto loop: design and build without the owner

Epic: [auto-loop](auto-loop.md)

### D62 — A script runs the loop: one new headless session per step

**Short:** `skills/brainstorming/auto_loop.py`, started by the owner in a terminal with
a limit of sessions (4 without a number), runs one new headless session per step — a
build while `## Now` holds open items, else an auto triage, else a design of one
`[owner]` entry, else the next phase — and stops at the limit, at a failed session, at
no progress, at a build that waits for the owner, after a phase session, or when only
drafts are left; a build session has no time limit. This takes back the rejection in
D48 of a run that decides and builds: the owner now asks for it. Rejected: one session
for the whole loop (each call sends everything before it again); a helper per step
(the main session grows, and a helper cannot start the Skeptic helper); a slash
command that starts the script (an estimated 50,000 units per run for the start
alone); a loop without a limit of sessions (refused on token cost: one command could
spend a whole account limit on work the owner has not seen); a time limit of 240
minutes for a build (the owner: no build limit). Partly superseded by D140: the loop has
no phase step.

### D63 — A design session decides what git can undo; the rest waits as a draft

**Short:** An auto design session asks nothing and decides every design choice —
architecture, new tables, priorities, what the product does; a design waits for the
owner as a draft file, with `[draft]` on its entry and no `## Now` item, when it
spends real money, changes something that is not the project's own (settings, an
environment variable, another repository, an installed program, a deployed service),
or deletes or overwrites data that git does not hold. Rejected: everything decided (a
revert brings back neither money nor data that git does not hold); a stop for every
change of stored data (the owner: what was committed can be restored); a question to
the owner where only he knows the answer (the session records an assumption instead).

### D64 — Jev's `complex` score starts the review in a design session; the session's verdict is final

**Short:** In an auto design session the review that exists — one Skeptic helper, the
session as Constraint Guardian, User Advocate and Arbiter — starts when Jev's `complex`
score is at or above the review line (0.70, or the number the owner gives), when the
design changes a recorded decision, or when it designs a phase; the Arbiter's verdict
is final, accepted objections are applied once, a changed design is checked once more,
and REJECT leaves a draft. This changes D26 for auto design sessions only. Rejected:
three real helpers, the full `multi-agent-brainstorming` skill (refused on token cost:
93,000–318,000 tokens per review; the owner chose one helper); no review; a review of
"nothing changes" decisions (the report shows them as `parked` instead). Partly
superseded by D140: no session designs a phase.

### D65 — With an empty queue the run designs the next phase and stops

**Short:** When `## Now` and `## Discovered` are empty and no draft design waits, a
phase session designs the first phase of `PLAN.md` that is not done, always with the
review, and the run ends after it, so the owner reads the design before a new run
builds it. Rejected: build the phase at once (a wrong phase design costs an estimated
1–3 million units of builds before the owner sees it); no phases in the loop; a phase
session while `[draft]` entries wait (the owner: the next phase only with an empty
queue). Superseded by D140: only the owner shapes a phase; the loop never designs one.

### D66 — The rules of a design session live in a side file that the script's prompt names

**Short:** `skills/brainstorming/auto-design.md` holds the rules, and the prompt that
`auto_loop.py` writes names the file; both `SKILL.md` files and the global `CLAUDE.md`
stay as they are, so no other session loads a word of it. Rejected: a sentence in
`SKILL.md` (text in every brainstorming session for a prompt that a script writes);
the rules inside the skill (about 900 tokens in every brainstorming session).

### D67 — `judge.py` gets a design mode with three questions

**Short:** `judge.py --design` answers `wait`, `review` or `plain` for one design: a
true fact (`money`, `outside`, `lost`) or a call that breaks gives `wait`; otherwise
Jev scores `complex`, `money` and `lost`, a `money` or `lost` score at or above 0.6
gives `wait`, a phase or a changed decision gives `review`, and `complex` at or above
the review line gives `review`; `design_cases.json` holds 35 cases for the live check.
Rejected: the triage's questions `may` and `touch` (they score every heavy design
alike); one question for "git cannot undo" (a Redis design scored 0.61–0.69 next to
real loss at 0.74); a Jev question for `outside` (Jev cannot know what belongs to the
project). Partly superseded by D140: no design names a phase.

### D68 — The review of the auto loop: REVISE, ten objections

**Short:** After a Skeptic review the design changed: `outside` means what is not the
project's own; the paragraph for Jev names every paid call, delete and outside change;
a phase session starts only with an empty queue, and the script sees a waiting draft
itself; a design that leaves its entry unchanged is skipped, and two in a row end the
run; a design that the review changed is checked once more; "nothing changes" is
reported as `parked`; a new untracked file fails a session; the time limits follow
measured sessions and a build has none; the report ends with what waits for the owner.
Rejected: a mark for an unread phase design (the owner's next run is his "go");
another judge than the session in the review (it follows from a review without the
owner); a measured basis for the default of 4 sessions (a default the owner overrides).
Partly superseded by D140: the loop has no phase session.

### D69 — A run ends with a summary that the script writes

**Short:** At the end of a run `auto_loop.py` prints the part `what the run did:` and
saves everything it printed to a file outside the project, in
`<home>/.claude/auto-loop-reports/` (the place is the agent's default): for each
session its commits, the `## Now` items it closed or wrote, the decisions it wrote and
the queue entries it added, then the git range of the whole run; all of it comes from
git and the files, at no token. The owner asked for a review of what a run has done
and chose this form. Rejected: a review session by the model at the end of every run
(refused on token cost: an estimated 100,000–250,000 units for a run of 4 sessions,
started on its own, with a model reading every diff); that session on a flag (the
owner chose the summary alone); a summary file inside the project (an untracked file
in every project, or one more commit per run).

## 2026-10-07 — Auto triage: four findings of phases 3 and 4

### D70 — The docstring of `judge.py` names the real place of its design

**Short:** Decided by the model: fixed. The docstring of
`skills/brainstorming/judge.py` named its design at
`~/.claude/docs/epics/auto-triage.md`, a folder that does not exist; the line becomes
`Design: docs/epics/auto-triage.md in the workflow repo.`, like the line for the design
mode under it. Rejected: leaving the line (it sends a reader to a missing folder).

### D71 — The rules say that the JSON reaches `judge.py` by a pipe or a heredoc

**Short:** Decided by the model (Jev 0.75): step 4 of
`skills/brainstorming/auto-triage.md` and step 3 of
`skills/brainstorming/auto-design.md`, and their copies in the two designs, say that
the JSON goes in by a pipe or a heredoc, never by `< file`; `judge.py` stays as it is.
On the owner's PC `python` is the pyenv-win batch shim, and `< file` delivers 0 bytes,
so the call fails and every proposal goes to the owner. Rejected: a file argument for
`judge.py`; nothing changes.

### D72 — A report file whose name exists gets `-2`, `-3` and so on

**Short:** Decided by the model (Jev 0.68): when the report file of that minute
already exists, `auto_loop.py` adds `-2`, `-3` and so on to the name, so a run never
overwrites the report of another run. Rejected: seconds in the name (two fast runs can
still share a second); nothing changes.

### D73 — The rules of a design session say that "nothing changes" gets no review

**Short:** Decided by the model: fixed. D64 and the design
(`docs/epics/auto-loop.md`, "A decision of the model") say that a decision that
changes nothing gets no review, but `skills/brainstorming/auto-design.md` had no step
for it, and the live run of 2026-10-07 reviewed such a decision with one helper; step
4 of the side file, and its copy in the design, now says so first. Rejected: leaving
the text (each such review costs one helper, 31,000–106,000 tokens in the measured
reviews).

## 2026-10-08 — The skill library follows its collection

Epic: [skill-library-update](skill-library-update.md)

### D74 — The library follows the whole collection; one command updates it

**Short:** `/find-skill --update` brings `~/.claude/skills-archive/` to the newest
release of `sickn33/agentic-awesome-skills`, all of its skill folders (2,560 on
2026-10-08, 1,640 of them new); the library is not listed in any session, so its
size costs no tokens. Rejected: refresh only the 920 skills the library already has
(none of the new skills); new skills only from topics the owner picks (topics to
choose now, and a filter to apply on every update).

### D75 — The owner's folders are protected

**Short:** An update skips a folder the owner edited and keeps a folder the
collection no longer has, and names both in its report; to take the collection's
version the owner deletes the folder. On 2026-10-08 that is `imagen` (D43) and 9
removed skills. Rejected: the collection always wins (the owner's edits are lost
silently); edits protected but removed skills deleted (the owner deletes by hand
when he wants).

### D76 — A plain download of the newest release, and a state file with checksums

**Short:** `skills/find-skill/skill_update.py` downloads the release archive over
HTTPS (135 MB, 12.6 s measured), unpacks only `skills/`, checks the download before
any change, and records a checksum per folder in `UPSTREAM.json` inside the
library; a folder whose checksum differs from its record, or that has no record, is
the owner's. The first run uses `--edited-since 2026-02-26`, a full backup and a dry
run. The mechanism is the agent's default, confirmed with the design. Rejected: a
git copy that is pulled (git could not connect to `github.com` from this PC on
2026-10-08, and the repository is about 280 MB); one download per file through the
API (about 12,000 requests against 60 per hour); a side folder for the owner's own
versions (he must remember to edit there); the unreleased state of the main branch;
a schedule or a reminder (the owner starts each update).

### D77 — An update never starts the keyword run

**Short:** The update calls no model; a new skill and a skill with a changed
description wait for the owner's `/find-skill --keywords`, as before, and are found
by name and description until then. Estimated for the first update: about 2,190
skills, 22 Sonnet calls, $5–9, 0.5–1.05 million tokens. Rejected: the keyword run
starts after the update (refused on token cost: paid work started on its own); old
keywords stay when only the description changed (they can stop fitting the skill;
it would save about 550 skills, 6 calls).

## 2026-10-08 — A folder with a blocked or missing file is skipped

Epic: [skill-library-update](skill-library-update.md), "A file the antivirus blocks"

### D78 — A folder with a file that is blocked or missing is `failed`

**Short:** `skill_update.py` marks a downloaded folder `failed` when one of its files
cannot be read, or when a file the unpacking wrote is missing after the checksum or
just before the move; the folder is skipped and named, and the rest is updated. The
owner chose it on 2026-10-08, after Windows Defender blocked one file of
`pentest-tools` (`Trojan:HTML/Redirector.BQ!atmn`) and the first dry run stopped.
Rejected: only a read error counts (a file deleted silently leaves an incomplete
folder in the library); the owner excludes the library from Defender (a security
setting changes, and flagged files land in the library); phase 5 stops (the owner
wants the collection).

## 2026-10-09 — The keyword run keeps stopped answers

Epic: [skill-finder](skill-finder.md), "A stopped answer (D79–D81)" and "Measured

### D79 — The keyword run reads every answer of a call

**Short:** `ask_model` reads the streamed output (`--output-format stream-json
--verbose`) and joins the text of all answers of the call; every answer but the last
loses its last line, which may be cut. Measured 2026-10-09 on one stopped batch: 100
of 100 skills, against 81 from the last answer alone. Rejected: the last answer
only, as built (59 and 81 of 100 in two test calls, 0 of 100 in 12 of the owner's 32
calls); smaller batches alone (more calls, and the lines before a stop are still
lost).

### D80 — One retry round, in batches of 25

**Short:** After the batches of 100, one run asks the still empty skills once more,
in batches of 25, then ends and names the skills still empty. The owner chose it on
2026-10-09. Cost: these skills need a second call anyway; a small call adds about
$0.02 of start-up, at most about $0.50 on a run over the whole library, an estimate.
Rejected: no retry (a batch can stop at the same skill in every run, so several
runs by hand); a mark for blocked skills that later runs and the search skip (no
such skill was seen in 4 test calls; it needs a new list format; the next step if a
real run shows them); retrying until nothing is empty (no limit on the cost).

### D81 — The keyword run does not work around the safety filter

**Short:** No prompt wording that hides a skill's topic and no choice of model made
to avoid the filter; a skill the filter blocks every time stays without keywords and
is found by its name and description. The script only keeps text that Claude Code
delivered. Rejected: a reworded prompt; calling Sonnet 5 directly because the filter
of Sonnet 5.5 stopped the answer.

## 2026-10-09 — Auto triage: five findings of phases 1 and 5

### D82 — The update report names every library folder the collection lacks

**Short:** Decided by the model: fixed. `skill_update.py` built the line `not in the
collection` from the folders that hold a `SKILL.md` directly, so a group folder such as
`security/`, with its skills one level deeper, was kept but not named when the
collection removed it; the line now lists every top-level folder of the library that
the download does not have, as D75 says. The check for a download with too few skill
folders stays as it is. Rejected: leaving the report (a kept folder that nobody is
told about).

### D83 — A search takes one topic; the list of 8 stays for all words together

**Short:** Decided by the model (Jev 0.80): nothing changes. The `find-skill` text
already tells the agent to run one search per topic, and `search telegram` lists
`telegram-bot-builder`; only `search telegram postgres`, two topics in one search,
left it out. Rejected: places in the list of 8 kept for each query word.

### D84 — Session text stays while `TODO.md` names one of its decisions

**Short:** In `cut_log.py` a decision that `TODO.md` still names does not count as
cut, so the session text above it stays until the item closes; the report line also
counts the session texts it removed, e.g. `decision log: cut 0, 1 session text`. The
owner confirmed it on 2026-10-09. Before, a decision written in short form from the
start counted as cut at once: commit 994cd66 removed the session text of D74–D77 while
their item was open, and the line said `cut 0`. Rejected: keep the rule as it is and
only fix the report line.

## 2026-10-10 — Genre research for mobile projects

Epic: [genre-research](genre-research.md)

### D85 — A low-cost model tags the reviews; Claude reads counts and quotes

**Short:** The script sends about 3,000 reviews to a low-cost model through
OpenRouter, one app per batch; the model tags each review with themes, and the script
counts per app, per star group and for winners against losers, and keeps quotes with
their app. Every review stays bound to its app, as the owner asked. Claude reads
about 43,000 tokens per run; with no key or network the script stops, and Claude
never reads the raw reviews instead. Rejected: Claude reads a cut sample of about 500
reviews (refused on token cost: about 70,000 tokens that every later call of a
brainstorming session sends again); a Claude helper reads the sample (15,000–30,000
tokens to start, and the same shallow sample).

### D86 — The script builds the set of apps and stops once for the owner

**Short:** From the owner's links the script proposes about 5 winners and 5 losers,
found through similar apps, store search and Apple's genre charts; Claude shows one
line per app and waits, and the owner removes or adds apps before anything paid
runs. Rejected: only the owner's links (he must find the losers himself); no stop (a
wrong app in the set costs the whole run, and store categories are broad).
Superseded by D94 for the marks and the size of the set: the store shows almost no
app under 4.0, and the owner wants no filter by the number of ratings. The stop for
the owner stays.

### D87 — A manual run writes the facts and shows the rules

**Short:** On an existing project the skill writes `docs/epics/genre-research.md`,
shows a `CLAUDE.md` block of at most 12 lines and waits for the owner's yes; a
finding that contradicts an existing design goes to `## Discovered` as a fact. Inside
a first `/brainstorming` the block is part of the step 3 confirmation. Rejected: the
skill writes the rules itself (rules of a running project change unseen); facts only
(always one more session).

### D88 — A video is 4 still frames of the Google Play trailer

**Short:** Next to 5 small screenshots and the icon per app, the script downloads
the cover and 3 middle frames that YouTube offers for each Google Play trailer,
about 900 tokens per app; Claude sees no motion and hears no sound. Rejected: real
frames cut from every video of both stores (35,000–45,000 tokens more per run, the
tool `yt-dlp`, fragile downloads); no video (nothing on what trailers sell).

### D89 — The skill lives in this repo and starts only by the owner's command

**Short:** `skills/genre-research/` is the fourth linked skill; its frontmatter hides
it from the model's skill list, so it costs no tokens in other sessions, and
`/brainstorming` asks once for store links on a new mobile project and then reads the
skill's file. The agent's default, confirmed with the design. Rejected: a listed
skill (a line in every session of every project); a library skill (the library is
not in git and follows a foreign collection); brainstorming starts the research
itself (paid work started on its own).

### D90 — The tagging model is Haiku on OpenRouter, not Jev

**Short:** Decided by the model after the confirmation: the script calls
`anthropic/claude-haiku-5.5` on OpenRouter's chat endpoint, $0.10 and $0.50 per
million tokens on 2026-10-10, about $0.10 per run; one constant sets it. The
confirmed design named the model of `judge.py`, but `typesafe/jev-1.13` answers typed
yes-or-no questions and cannot tag text. Rejected: `claude -p` with Haiku (it uses
the owner's session limit).

## 2026-10-10 — Genre research: one store is enough, and Chrome for a silent feed

Epic: [genre-research](genre-research.md), "One store is enough; Chrome reads the

### D91 — One store is enough: no search for an app's Google Play page

**Short:** The script looks for an App Store app's Google Play page under the app's
bundle id only, as built; an app that is not there is studied in the App Store alone
and named in the report. The owner's reason: the goal is the genre, through reviews,
and the pair is not needed for it. Measured cost: 3 of 7 test apps, three of the five
proposed winners, get no Google Play reviews, no installs and no trailer frames. If
the measurement of D92 fails, this decision opens again. Rejected: a Google Play
search by the app's name (chosen first, then withdrawn by the owner: one more
unofficial source, a wrong pair is possible, and the goal does not need it); the
owner gives each missing Google Play link by hand (work in every run).

### D92 — Chrome through Selenium reads App Store reviews when the feed gives none

**Short:** For an app whose feed gives no reviews while its store page shows some,
`run` starts Chrome once — no window, a new empty profile, driven by the script
through Selenium — opens the app's "all reviews" page, scrolls to at most 150
reviews within 60 seconds per app and 5 minutes per run, and saves them with the
order `web`; such an app is not asked again in that work folder. An app whose page
shows no review has no written reviews: no failed source, no Chrome. Any start
failure leaves a failed source with its reason. The report prints failed sources of
one kind once, and `facts.json` holds each app's reviews per source. "Standard
library only" now excepts Selenium for this fallback. A measurement on the 7 test
apps comes before the build. Token cost: 0 for Claude. Rejected: name the failed
source and go on, as built (a run during a feed fault has Google Play reviews
only); wait a day and decide then; Claude drives the browser (refused on token
cost: about 260,000 tokens of raw reviews for 12 apps, sent again at each of about
100 scroll steps, and against D85); a browser path for Google Play (its plain call
answers). Superseded by D93: the measurement on the 7 test apps did not pass, Chrome
read 10 reviews per app and the page loads no more.

## 2026-10-11 — Genre research: the App Store site's review address for a silent feed

Epic: [genre-research](genre-research.md), "One store is enough; the site's review

### D93 — The App Store site's review address reads the reviews when the feed gives none

**Short:** `run` asks Apple's feed first, as built. For each feed order whose first
page fails, it asks the App Store site's own review address with plain requests: 100
most recent and 50 most helpful, 20 a call, one call at a time and half a second
apart, saved with the orders `web-mostrecent` and `web-mosthelpful` and counted as
`web`. On HTTP 429 it waits 5 seconds and asks again, up to 3 times, then asks the
address no more in that run; what was read is kept, and the rest are failed sources.
An order with `web` reviews is not asked again in that work folder. D91 stays: one
store is enough. "Standard library only" is whole again, and Selenium is
uninstalled. Measured 2026-10-10: 159–160 reviews for each of the 6 big test apps and
111 for the small one, 55 seconds for all 7. Token cost: 0 for Claude. Rejected: the
site's address first and the feed as the fallback (about 96 calls in every run to an
address measured for one hour, and no thumbs-up count); the site's address alone
(when it fails, a run has no App Store reviews); Chrome through Selenium, D92 (10
reviews per app); name the failed feed and go on (3 of 7 test apps then have no
reviews); wait for the feed (13 of 14 first pages still empty).

## 2026-10-11 — Genre research: the set of 20, the higher limit, two measurements

Epic: [genre-research](genre-research.md), "The set of 20: top-income apps, every

### D94 — The set is 20 apps: 10 top-income apps, every loser the store shows, the search for the rest

**Short:** `find` asks the search for 200 results a phrase and proposes up to 20
apps: the links' apps, 10 apps of the genre's top-income chart, every loser that has
written reviews while places are free, then apps from the keyword search in the
store's order. A loser has a score under 4.0, at least one rating, and is older than
91 days; the number of ratings decides nothing. A winner is in the top-income chart,
or is shown by the search and is no loser. The list has at most 30 lines, and the
owner confirms it as before. Measured 2026-10-11: none of the 244 candidates of the
first run is under 4.0; of 383 apps of a search with 200 results for three phrases, 8
are, with 6 to 285 ratings. Rejected: only the top-income apps (the owner's question
about losers stays unmeasured); half winners and half losers (the store does not
show 10 losers); the first 20 search results whatever their mark (almost all have
4.5 or more); the reviews of 50 apps with pictures of 12 (about $0.40 a run, 2 or 3
starts of `run`); 50 apps in full (refused on token cost: about 147,000 tokens of
Claude's reading in a run, estimate); the old loser rule with fewer than 2,000
ratings (the owner wants no filter by the number of ratings).

### D95 — The limit of Claude's reading in one run is 100,000 tokens

**Short:** The owner moved the limit of phase 6 from 50,000 to 100,000 tokens on
2026-10-11, after he saw the estimate: 20 apps with pictures are about 53,000–65,000
tokens in a run, against about 43,000 for 12 apps. His reason: the results of the
script's work matter most for a right design. Every session of every project stays
at 0. Rejected: 4 screenshots per app instead of 5, to stay under 50,000 (not asked
for by the owner; the first real run measures what the pictures give, D96).

### D96 — The first real run measures the losers' reviews and the pictures

**Short:** The digest gets the table "Losers against winners' low-star reviews": per
theme, the share of losers' reviews with 3 stars or fewer that dislike it, next to
that share among winners' reviews with 3 stars or fewer; the 10 biggest gaps, marked
`weak` under 20 reviews of losers; about 500 tokens. In the research epic of the
first real run each finding of "What attracts" and "Visuals" is marked `pictures
only` or `also in the text`, and the run's record names the picture tokens and the
number of findings of each kind. The owner then decides on losers and on the number
of screenshots. Rejected: a count of words in the reviews now, without the tagging
model (weak evidence); Claude looks at saved screenshots now (4,000–13,000 tokens
for what the real run shows at no extra cost).

### D97 — At most 3 losers in the set, those with the most ratings

**Short:** The proposed set holds at most 3 losers: those with the most ratings whose
App Store page shows a review. The search winners at the first places of the search
take the places after them. It replaces "every loser while places are free" of D94;
the rest of D94 stays. Decided by the owner on 2026-10-11, after the first real
`find` with the rule of D94: 9 losers showed written reviews and took every place
after the 10 chart winners, so the set held no search winner. His words: "Too much
loosers, let's limit them by 3 what has most reviews. Search winners (at first
places) should be included in the analysis." Read by Claude, not asked again: "most
reviews" is the store's number of ratings, the only number `find` has before the
fetch. Measured after the change: the link, 10 chart winners, 3 losers with 285, 108
and 94 ratings, and 6 search winners.

### D98 — The tagging model reasons, its instructions are strict, and a genre has at most 20 themes

**Short:** The model call keeps `anthropic/claude-haiku-5.5` and switches its
reasoning on, at medium effort. The instructions say: a theme only when the review
names it in its own words, empty lists for praise or blame with no reason, one theme
for one complaint, `quit` only for a player who has left. The 10 fixed themes carry a
short meaning, and the theme call may add at most 10 more that do not overlap: 20 in
all, not 30. Decided by the owner on 2026-10-11, after the first real run failed its
hand check (23 of 50 reviews with no wrong tag; 45 needed). His words: "Do step by
step each of 1, 2 and 3. If 1 didn't help - try 2, if 2 not good enough - try 3.
And reasoning should be switched on [...] quality defines the results. Medium
quality is not acceptable. Need exceptional quality with reasonable price per
project (I'm ok to spend $2-5 for this skill per project)". Measured on the same 50
reviews: step 1, the strict instructions and fewer themes, 39 of 50; step 2,
reasoning on as well, 50 of 50, at about $0.35 for 3,312 reviews and $0.53 for
5,000. Step 3, a stronger model, was not tried: step 2 passed.
`anthropic/claude-sonnet-5.5` costs 20 times as much per token. It replaces "up to
30 theme names" of D85 and the cost of about $0.16 a run of D90 and D95.

## 2026-10-11 — Queue triage: five findings of phases 1 and 6

### D99 — The blank line that moves away with the last item of `## Now` stays as it is

**Short:** Dropped by the owner: `move_done.py` does not change. D35 decided the same
defect on 2026-10-03: it is about looks only and misleads no agent or script. The
sighting of 2026-10-09 (commit 33d21b1) adds no new fact, and the blank line was back
after the next run. Rejected: the script restores one blank line before each `## `
heading (the cost of D35, spent on looks).

### D100 — The Git Bash fault with a slash argument stays a rule of the agent's memory

**Short:** Dropped by the owner: no workflow file changes. Git Bash turns the argument
`/genre-research` of `claude -p` into a file path; the same command passes from
PowerShell. It is a fact about the agent's shell in hand-run headless checks. The
agent's memory of this project holds the rule, and `genre-research.md` records the
lost run. Rejected: a line in `CLAUDE.md` or in a skill (text that sessions load, for
a fault of test runs in this repo only).

### D101 — The `digest:` line counts a picture at width × height / 375 tokens

**Short:** `PIXELS_PER_TOKEN` in `genre_research.py` goes from 750 to 375, and the
design names the same number. Measured 2026-10-11, one run: the line gave about
27,739 tokens for 140 pictures; the reading session grew by 65,156 tokens for them
and a digest of about 10,000, so the pictures cost about 55,000. Only the printed
estimate changes; no code decides by it. Rejected: leaving 750 (the line reports half
of the cost that counts against the limit of D95); fewer pictures (the owner's
decision after D96, not part of this fix).

### D102 — `run` keeps its time limit of 10 minutes and its second start

**Short:** Dropped by the owner: nothing changes. `run` took 14 minutes 20 seconds for
3,312 reviews with reasoning on; the shell tool allows no limit above 10 minutes. The
skill starts `run` again and it goes on: each batch's tags are written through a
temporary file, so saved tags stay whole. The loss is the batches on their way, at
most 4: about 2 cents (estimate, from $0.39 for about 67 batches) and one more call.
Rejected: more model calls at once (not tested against the provider's limits); a
background run (more steps in the skill text, for 2 cents).

## 2026-10-14 — `/goal` hands a design decision over through the queue

### D103 — `/goal` queues a blocking design decision and stops; brainstorming runs on it in a new session

**Short:** When a design decision blocks `/goal`, `autonomous-development` does not
invoke `brainstorming`. It appends a `[phase N] [design]` entry to `## Discovered`:
the question, what the owner already chose, the numbers no file holds, and the files
that hold the rest. The blocked `## Now` item says that it waits for that entry. The
agent commits `TODO.md` and stops; the owner types `/clear`, then `/brainstorming` on
the entry. Rejected: brainstorming in the same session (it carries the build's whole
context: about 11 million tokens in MeshBowl, against an estimated 2–3 million in a
new session); a rule that depends on the session's size (the agent has no reliable
count of its context, and a session that reaches a decision is usually large).

### D104 — A text rule only; the model may still start `brainstorming` itself

**Short:** The owner chose a text rule in `autonomous-development` only. The
brainstorming skill keeps its model invocation, so "let's design X" without the slash
command still starts it. Rejected: `disable-model-invocation: true` on `brainstorming`
(a hard block; it would also take the skill's description out of every session's
start-up text, but "let's design X" would no longer start the skill).

## 2026-10-15 — A hand-over reply ends with the request for a new session

### D105 — A hand-over reply names the question in one line; the request for `/clear` comes last

**Short:** When `/goal` hands a design decision over (D103), the reply names the
question in one line, with no options and no pick. The last line above
`AWAITING USER DECISION` asks the owner to type `/clear`, then `/brainstorming` on the
entry. The Stop rule "put the question or the choice last" yields to this. Reason: in
the hand-over test run (scratch session af035000, 2026-10-14) the reply ended with the
design question, two options and a pick, so the owner could answer inside the build
session, the costly path D103 rejected. Rejected: drop the entry (the owner would
sometimes answer in the wrong session).

## 2026-10-19 — The skill finder reads skills one folder deeper

### D106 — A router's sub-skills fold into the router; a group without a main skill lists its sub-skills

**Short:** A router — a group folder with its own `SKILL.md` — gets its sub-skills'
folder names and descriptions as search words; a sub-skill gets no line and no
keywords, and a copy takes the whole router folder. A sub-skill of a group without its
own `SKILL.md` gets its own line, named `<group>/<sub>`. Only one folder level deeper
is read. The owner's idea; it replaced option 1, which the owner had picked first.
Rejected: every sub-skill on its own line (one group took 4 of 8 places in 2 of 6
searches; a keyword run for 104 skills, about 35,000–45,000 tokens); model keywords
for the routers' sub-skills (a keyword run for 91 skills, while names and descriptions
already hold the words); lines only for the 13 skills with the routers unchanged (a
router's description does not name its sub-skills); any depth (only `synced/` lies
deeper, and every session loads it).

### D107 — A copied `<group>/<sub>` skill goes to `.claude/skills/<sub>/`

**Short:** `find-skill` copies a `<group>/<sub>` skill to the project's
`.claude/skills/<sub>/`, the last part of the name, which equals the skill's `name:`.
Rejected: `.claude/skills/<group>/<sub>/` (Claude Code lists only folders directly in
`.claude/skills/`, assumed); copying the whole group (it has no main skill, so Claude
Code would list nothing).

### D108 — A router's result line names the sub-skills that matched

**Short:** A router's result line ends with ` [sub-skills: …]`: at most 3 sub-skills
that a query word matched, most query words first. It adds about 5–15 tokens to such a
line; a router entered the list in 10 of 50 broad searches. From the review (D109),
objection 1. Rejected: the line unchanged (the agent cannot see why the router is
listed, e.g. `super-code`, whose description names no language, for "elixir phoenix
liveview").

### D109 — The review of the nested skills: REVISE, twelve objections

**Short:** After a Skeptic review (30,741 tokens) the design names: words split and
points count as today, at most once per place; only a router's own description keeps
its keywords and goes to the keyword run; `LINE_FORMAT` stays; the fingerprint uses
`st_mtime_ns`, as today; an empty or odd sub-skill line is defined; the real-library
checks start with a baseline search, and a failed check stops the item; Risk 1 rests on
50 more searches; the keyword-run estimates follow the run of 2026-10-09; a router's
line names its matched sub-skills (D108). Rejected: a copied sub-skill that needs its
group's files (none of the 104 links outside its folder, and the 3 groups hold only
their sub-skill folders); a check that a sub-skill's `name:` equals its folder name
(top-level copies have none, and no such case exists).

## 2026-10-23 — A description with a space at its end loses its keywords on a rebuild

### D110 — A description is unquoted first, then joined to single spaces

**Short:** `description()` removes the quotes first and then joins the words with single
spaces, so a description has no space at either end and the list reads back exactly
what it wrote; a skill such as `bash-pro`, whose closing quote follows a blank line,
keeps its keywords on a rebuild. The nested-skills item builds it, restores
`INDEX.txt` from `INDEX.before-nested.txt` and runs its 5 real-library checks again.
Rejected: only cutting the spaces at both ends (the same result today, 0 differences
on the real library, but escapes such as `\n` could still leave double spaces); a
keyword run for the 11 skills instead of the fix (the bug would drop them again on the
next library change, and the count check would still fail); changing the count check
(a failed check stops the item, and the checks do not change, D109).

## 2026-10-26 — The auto loop runs until a plan limit

### D111 — Two options set the effort: `--b-effort` for brainstorming, `--g-effort` for builds

**Short:** `auto_loop.py` passes `--effort` to each session: `--b-effort` (default
`high`) to triage, design and phase sessions, which all run `/brainstorming`;
`--g-effort` (default `medium`) to builds, which run `/goal`. Values: `low`, `medium`,
`high`, `xhigh`, `max`; a bad value is a failed start check. Rejected: the owner's
global default for every session (today; builds and designs cannot differ); one option
for all sessions (the owner wants cheaper builds than designs).

### D112 — The console prints `time | sentence` with full texts; Jev's cost shows, Claude's dollars do not

**Short:** Every line is `HH:MM |  <sentence>`; entries, items and decision headings
show in full; the session end shows the plan use; no lines about commits, tests or
reads; the report file is written line by line. Claude sessions show no dollars; Jev's
cost on OpenRouter shows when Jev ran, from a log that `judge.py` writes when
`AUTO_LOOP_JEV_LOG` is set. Rejected: the old report lines plus sentences (option B;
code-like lines and sentences mixed); entries cut to their first words (the owner: "not
informative at all"); dollars per session (the `$20` plan covers sessions, the numbers
are API prices); every tool call as a line (the owner: no noise). Superseded in part
by D133: `## Now` items show as their title, a closed one with its `Done:` line;
entries and decision headings still show in full.

### D113 — Live progress: each session writes `PROGRESS:` lines, the script reads its stream

**Short:** Sessions run with `--output-format stream-json --verbose` and an appended
system prompt that asks for one `PROGRESS: <what is done>` line per finished piece of
work, never in the final reply. The script prints those lines live, ignores helpers'
text and every other line, and drops `PROGRESS` lines before it reads a reply's end
markers. Rejected: start, heartbeat and end only (option 2; the owner would not know
what a session does); sentences built by the script from tool calls (a script cannot
know "generated 10 images"); a model that summarizes events (tokens or money for every
event). Cost: under 3,000 units per session, an estimate.

### D114 — Triage first; a waiting build no longer stops the run; its items stay blocked

**Short:** The step choice is triage, then a build of an open item that is not blocked,
then the design of one `[owner]` entry; open items that are all blocked end the run
like waiting entries. A build that waits records its open items as blocked and its new
entries as its hand-over. The set clears when an item is added or changed, or a design
decides a hand-over entry; it lives for one run. Rejected: build first (today; the
owner's flow puts the triage first); a waiting build stops the run (today; nono-grid
stopped after 1 of 4 sessions); clearing on any decided design (Skeptic 3: a whole build
re-asks each time); a file that keeps the set between runs (one re-ask per run is
cheaper than the file). Partly superseded by D141: a build blocks only what it could
not do, and a new item clears nothing.

### D115 — `--until week|5h` and `--week-line` handle the plan limits

**Short:** A start probe on haiku and every session's `rate_limit_event` lines give the
plan use of every window. Before a session, with the biggest rise of one session of the
same kind as headroom: a weekly-like window that would reach the week line (default 80; superseded by D130: the default is 100)
stops the run; a 5-hour window at 90%, or that would reach 100%, makes `--until week`
(default) wait for its reset and `--until 5h` stop; `rejected` counts as reached. No
plan numbers and no `sessions` cap: exit 2 before session 1. `sessions` becomes an
optional cap with no default. On Windows the script keeps the computer awake. Rejected:
a session count only (option C; a session that hits the limit fails midway); waiting
only (the owner wants to choose per run); no start probe (Skeptic 8: session 1 could
pass the week line); a probe before every session (one probe per run is enough with the
headroom).

### D116 — The review of the unattended loop: REVISE, fifteen objections

**Short:** A Skeptic review (37,881 tokens) brought 15 objections; the owner agreed
with every proposed verdict. Accepted: the headroom rule (1, 15); no plan numbers
without a cap stops the run (2); a narrower clearing of blocked items (3); the progress
rule kept out of the final reply, and its lines dropped before the end markers are read
(4); Windows kept awake (5); the report and Jev log outside the project, the log named
per run (7); the start probe (8); every limit window and `rejected` (9); a manual note
not to work in the project during a run (11); helpers' text ignored, a build's start
line says "first in line" (12); Jev's answer format read before its code (13); unit
tests of the limit path (14). Rejected: a waiting build with uncommitted files (6; the
build skill commits before it waits); an untested `--effort` (10; measured 2026-10-26);
a cap on Jev's spend (13; at most one or two calls per session); a real test of a wait
(14; it costs a whole 5-hour window).

## 2026-10-26 — Jev 1.14

### D117 — Jev 1.14 in both modes, same lines, pinned version

**Short:** `judge.py` asks `typesafe/jev-1.14` in the triage and in the design mode;
every line stays. Rejected: the triage only (a second model setting and more tests,
and the same work again when 1.13 goes); the alias `~typesafe/jev-latest` (it switches
versions with no live check); new lines (both live checks passed on 1.14 at today's
lines, measured 2026-10-26).

## 2026-10-26 — One item per build session

Epic: [one-item-sessions](one-item-sessions.md)

### D118 — One `/goal` session builds one `## Now` item, then stops

**Short:** The `/goal` line names "the next open item of TODO.md ## Now", earliest phase
first; after its close and commit the session stops, and by hand its report ends with
"Next: /clear, then the /goal line." The loop starts a new build for each item. Rejected:
the current outcome in one session (today; the 14-item session reached 564,000 tokens
and 11.0 million units); a split at 100,000 tokens after a commit only (the first option
offered; the owner's rule replaced it). Cost, accepted by the owner: up to about 100,000
units for each extra session start, so a session of a few tiny items costs more; about
11% less in all, an estimate from 21 sessions.

### D119 — Brainstorming sizes each `## Now` item for one session

**Short:** Each item fits one `/goal` session under about 100,000 tokens of context, as a
guide 3–4 code files with their tests, and ends with its tests passing; bigger work
becomes several items in build order. When brainstorming replaces or splits an item with
a `HANDOVER.md` section, it carries what the new items need into them and deletes the
section. Rejected: nothing more (sessions like session 2 stay costly and the limit cuts
them); a safety stop alone (session 2 had no clean point after 90,000 tokens); naming
the items an item builds on (review 13: nothing reads it). Its `HANDOVER.md` sentence
superseded by D126: the file is removed.

### D120 — A hook starts a safety stop at 100,000 tokens; the session stops where the item's own tests pass

**Short:** `context_line.py`, a `PostToolUse` hook in the skill's frontmatter started with
`py`, reads the context size from the end of the session log, only in sessions that
began with the `/goal` line and never for a helper. At 100,000 it adds one message that
holds the stop's rules, then a short reminder every 25,000 tokens. The session goes on to
the next point where the tests that the item's "Done when" names pass, commits, writes
`HANDOVER.md`, commits it and ends with `PART DONE`, which the `/goal` line accepts.
Rejected: a stop at any point with failing tests (broken code on `main`); every test of
the project at a part (the owner: more test time, and the same risk as at an item's
close today); one message only (review 6); a line for brainstorming (the owner). Gain:
not measured at a clean point; at most 1.7–3.8 points over D118, an upper estimate, and
none for session 2.
Superseded by D126: the safety stop is removed.

### D121 — `HANDOVER.md`: one section per item in progress, with pointers; `move_done.py` removes it

**Short:** In the project root, one section per item in progress, at most one page: the
item's title, "Part N of this item. Code at commit <hash>.", what is done and left, the
choices made, the tests, and pointers (file, function or section, lines). The next
session reads those parts first: by lines when the files are unchanged since that
commit, else by name; the item, the epics and the log win over it. Headings match items
after a loose clean-up. `move_done.py` removes a closed item's section and deletes an
empty file. Rejected: a note in the `TODO.md` item (every session reads `TODO.md`, and
the item is the plan, not the progress); one file deleted whole (a waiting item keeps its
section while another is built); whole-file reads (the owner). Superseded by D126:
`HANDOVER.md` is removed.

### D122 — The loop counts a checked part as progress; an item at part 5 stops the run

**Short:** After a build that ends with `PART DONE`, `auto_loop.py` checks that HEAD
moved, the context passed the line, a file besides `HANDOVER.md` and `TODO.md` changed,
and exactly one section is new or one part higher for one open item; then it counts
progress and builds again, and a failed check fails the session with its reason. Before
a build, an open item at part 5 or more that is not blocked stops the run; the owner
splits it in brainstorming or builds it by hand. The summary warns about a hook that did
not fire and about sections with no open item. Rejected: a limit of 4 (the owner chose
5); no limit (one item could spend the plan); a count per run (review 7: each new run
would start the item again). Superseded by D126: the loop counts no parts.

### D123 — The review of one item per build session: REVISE, seventeen objections

**Short:** A Skeptic review (84,520 tokens) brought 14 objections, and the designer added
3; the owner agreed with every proposed verdict, with fix 1 changed. Accepted: the item's
own tests at a part, the same in both places (1; the owner changed it from every test of
the project); a loose heading match with a clear error (2); code checks of a part (3);
the code commit in a section (4); `py` and a loop warning for a silent hook (5);
reminders every 25,000 tokens (6); part numbers that count across runs (7); exactly one
section new or one higher (8); the first-prompt check (9); the carry-over at a split and
the warning for a section with no item (10); a split cost of 30,000–50,000 units (11); a
live check at 50,000 with at most 3 sessions (12; its line superseded by D125: a run cost about 500,000 units); no "builds on" names (13); skipped
log lines (15); the cost of tiny items recorded (16); the "Next" line (17). Partly
rejected: "no measured gain" (14): the text costs about 900 units per session, under
0.5%; the epic now says the gain is not measured, and the stop's rules moved into the
hook's message.

### D124 — No library skills for phase 8

**Short:** The owner chose no library skill for phase 8: the design fixes every format,
the hook facts were read from Claude Code 2.1.310 itself, and each skill adds a line to
every session of this repo. Offered, not chosen: `claude-code-guide` (a community guide
to settings and hooks, maybe older than the installed Claude Code); `session-handoff`
(handoff notes; the `HANDOVER.md` format is fixed); `python-testing-patterns` (pytest;
this repo's tests use `unittest`).

## 2026-10-26 — The phase 8 live check runs at a line of 35,000

Epic: [one-item-sessions](one-item-sessions.md), "Testing".

### D125 — The live check runs at the line 35,000 with a toy item of 5 modules

**Short:** The live check runs with `GOAL_CONTEXT_LINE=35000` and a toy item of 5
modules: about 300,000–350,000 units per run, about 8 points of the 5-hour use, at most
2 runs. Rejected: the line 50,000 with about 10 modules, as "Testing" said (about 500,000
units per run, 400,000–650,000, about 12 points, for the same checks); the line 50,000
with the toy's 7 modules (too little room: smaller modules than measured would never
reach the line, and the run would fail at full cost). Superseded by D126: the live check is dropped
with the safety stop.

## 2026-10-26 — The safety stop and `HANDOVER.md` are removed

Epic: [one-item-sessions](one-item-sessions.md), "The safety stop, removed".

### D126 — Remove the safety stop, `HANDOVER.md` and the loop's parts; phase 8 keeps D118 and D119

**Short:** The hook `context_line.py` and its entry in `~/.claude/settings.json`, the
part checks, the part 5 stop and both warnings of `auto_loop.py`, the `HANDOVER.md`
code of `move_done.py`, `PART DONE` in the `/goal` line and every skill or manual line
about them are removed. Phase 8 is done when the unit tests pass and the text checks
find no trace. Rejected: a warning rule that counts only steps with a tool call, then
run 2 checked again from its log (the owner: the stop's complexity is not worth a gain
never measured); a third live run (about 375,000 units, past D125's 2 runs, and the same
false warning could return); accepting run 2 with the rule unchanged (the warning stays
a false alarm).

## 2026-10-26 — A cut session goes on after the reset

Epic: [limit-resume](limit-resume.md)

### D127 — `--until week` waits only at the limit and resumes a cut session

**Short:** With `--until week`, the 5-hour window holds the run before a session only at
100% use or `rejected`; a session cut by the 5-hour limit waits for the reset and goes on
with `claude -p --resume`: a build sends its `/goal` line again, the other steps the
hand-run prompt "Your claude.ai usage limit has reset. Continue the task ...". At most 3
cuts per session; a cut session counts as one session. `--until 5h` and the weekly rules
stay. Rejected: the 90% line kept, only the guess dropped (up to 10% of each window
unused); the rules kept, with the resume as a safety net (the 72% wait of 2026-10-26
stays); a new build after the reset (the current step is done again, and leftover files
need handling); smaller work to fill the window (it reaches 100% only by luck). Cost,
accepted by the owner: one cache write of the context per cut, about 250,000 units for a
context of 200,000 tokens, an estimate.

### D128 — The review of the resume of a cut session: REVISE, thirteen objections

**Short:** A Skeptic review (27,674 tokens) brought 13 objections; the owner agreed with
every proposed verdict. Accepted: a build sends its `/goal` line again on a resume (1);
each part takes its own session id, and the next part resumes the latest (2); a live
check of the resume on haiku before any code, 40,000–80,000 units (3); the week line,
without the headroom, after the wait (4); no 5-hour rise for a cut session (5); a reset
time in the past waits 5 minutes and does not count, three in a row fail (6); no result
text check (7); the cut line prints the session id and `claude --resume <id>` (8); the
time limit and Ctrl+C are never a cut (9); no resume for a build or triage that is
already done (11); the cost of a cut helper written down (12). Rejected: overage (10;
it is off on this account); a stale use number (13; one event per model call, measured
2026-10-26).

### D129 — A file that a session's own commands made belongs to its item

**Short:** `autonomous-development`, step 8: a file that the session's own commands made
(a tool's generated file, even for an older source) is a file of the item; the session
commits it, or deletes it if it is junk. Seen 2026-10-26 in nono-grid, session 10: Godot
made two `.uid` files for older scripts during the session's test runs; the session took
them for earlier work and recorded them in `## Discovered`; the loop failed the session
for new untracked files and stopped the run. Rejected: the loop ignores `.uid` files
(fixes only Godot and hides the same case for other tools); no change. Cost: about 30
tokens per build session, an estimate.

### D130 — The default week line is 100

**Short:** `--week-line` defaults to 100 in both `--until` modes. The owner passes
`--week-line N` to keep part of the week. The headroom check stays, so a run still
stops before a session that would likely reach 100%. Rejected: 100 only for an
explicit `--until week` (two defaults for one mode, harder to explain); 100 for the
`week` mode and 80 for `5h` (the owner wants one simple default); a way to switch the
weekly check off (a session cut by the weekly limit fails midway).

## 2026-10-27 — The review runs at its own effort

Epic: [review-effort](review-effort.md)

### D131 — A design or phase session pauses before its review and resumes at `--r-effort`

**Short:** `--r-effort LEVEL` (default `xhigh`) sets the effort of the review in design
and phase sessions. The session writes its epic file and ends its turn with `AUTO DESIGN
review <epic file>`; the script resumes the same conversation with `--effort
<r-effort>` and the prompt `review it`, as the owner does by hand. Rejected: only the
Skeptic helper at the review effort (the session's own verdicts and changes stay at the
lower effort, unlike the work by hand). Cost, accepted by the owner: one resume per
reviewed design, likely one cache write of about 75,000–125,000 units, about +30% on a
reviewed design, an estimate.

### D132 — The review of the review effort: REVISE, thirteen objections

**Short:** A Skeptic review (24,799 tokens) brought 13 objections; the owner agreed with
every proposed verdict. Accepted: the pause line once per session, and a second check
that answers `review` goes on to persist (1, 11); a source other than the script must
show the new effort, with a pre-check before any code (4); a warning when a helper
starts before the pause (7); the expensive cache case is the expected one (8); no pause
when both efforts are equal (9); the pause uses the existing `AUTO DESIGN` match and is
checked first (10). In part: the live check records each part's time, and the limits
change only on evidence (3). Rejected: files left by a failed review part (2; as a
failed design session today); no effort setting for the helper (5; the helper tool has
one); `review it` starts a bigger review (6; the skill's review allows one helper); phase
sessions miss the rule (12; they read the same rules file); a stray pause line in a build
or triage (13; the script reads the pause only in design and phase sessions).

## 2026-10-27 — The report names items by their title

Epic: [short-report](short-report.md)

### D133 — Report items show as their title, a closed one with the build's `Done:` line

**Short:** In the run-end summary a `## Now` item shows as its bold title (or its first
sentence) with its decision numbers, matched by that title with counts: closed (it
reached `TODO_DONE.md`, or was ticked during the session), new, changed or removed.
Under a closed item stands the `Done:` line that the build skill now asks for at the
start of its report. Decisions are matched by ID at any heading level. "First in line"
goes. Rejected: the title only (no cost, but vague titles; D112 called cut texts "not
informative at all"); a purpose line written into each item by brainstorming (an
estimated 2,500 units per build, since every build reads all open items; three skill
files; old items have none). Cost, accepted by the owner: an estimated 300–350 units
per build, 0.05% of a run like the one of 2026-10-26. Superseded by D135, in part: the
item lines also print live, under each session's end line.

### D134 — The review of the short report: REVISE, ten objections

**Short:** A Skeptic review (22,655 tokens) brought 10 objections; the owner agreed with
every proposed verdict. Accepted: several closes print their `Done:` lines as one group,
not paired (1); a ticked item counts only if it was open before the session (2); the key
is the bold text at the line start, marks-only bold does not count, the decision group is
not part of the key (3); the bullet and bold forms of `Done:`, an empty one skipped, the
skill asks for a plain line (4); a new line `Changed item` for an open item whose text
changed (5; it replaces the confirmed "no line"); "open" defined, and one manual
sentence on `Removed item` (6, in part); decisions matched by ID (7); the sentence end
defined, the fallback cut at 120 characters (8); keys counted, so duplicates work (9);
tests for 1, 2, 4 and 7 (10, in part). Rejected: a new count in the end line (2; rare,
listed as an edge case); a word other than "Removed" (6; it is true and simple); a count
of M without waiting items (10; "M open items" is true). The Constraint Guardian's check:
the build skill file keeps its CRLF line endings. The User Advocate's: the live end line
still names no item; kept, as the owner confirmed.

## 2026-10-28 — The item lines print live

Epic: [short-report](short-report.md), "Live item lines (D135)"

### D135 — Each session's item lines also print live, under its end line

**Short:** Right after a session's end line (Ctrl+C included), the loop prints the
session's item lines: closed, new, changed and removed items by title, a closed item's
`Done:` line, new decisions and new entries, as in "What the run did". The run-end list
stays. No model tokens; the report repeats these lines, an estimated 100–150 lines for
50 sessions. Rejected: live lines only, without the run-end list (after a run nobody
watched, the owner would scroll the whole log); item info at a session's start (the
script cannot know which item a build takes, D133).

## 2026-10-28 — The report names each session's id

### D136 — A session prints its id when it starts

**Short:** When a session's stream brings its `init` event, the loop prints
`Session 4 id: <session id>` under the start line. A resumed part (a cut, the pause
before the review) prints a line only for a new id. No id in the event: no line. The
line goes to the report file, so the id survives a closed window. No model tokens; one
report line per session. Rejected: the id in the end line (it already fills a line, and
a run that dies mid-session would lose it).

## 2026-10-30 — The loop allows the project's MCP tools

Epic: [auto-loop-mcp](auto-loop-mcp.md)

### D137 — The loop allows the tools of each server in the project's `.mcp.json`

**Short:** Before each session and each resume, the loop reads `.mcp.json` in the
project root and adds `mcp__<name>` to `--allowedTools` for each key under
`mcpServers`. No file: no change. A broken file, or a name that is empty, holds `__` or
a character other than a letter, a digit, `_` or `-`: a warning line, and no rule for
it. No model tokens. Rejected: an allow rule in each project's `.claude/settings.json`
(the owner would have to remember it in every new project); single tools instead of
whole servers (the loop cannot know which tools an item needs).

### D138 — The review of the MCP allow rules: REVISE, eight objections

**Short:** A Skeptic review (23,006 tokens) brought 8 objections; the owner agreed with
every proposed verdict. Accepted: read the file as `utf-8-sig` for a BOM (6); skip
unusable server names with a warning instead of guessing Claude Code's name rule (5); a
live check from the session log, plus one Haiku call that shows the CLI rules add to the
settings rules (4). Accepted as text: a session can add a server by itself, but Bash is
already unlimited (1); local-scope and plugin servers are out of scope (7); MCP results
cost tokens that the items need anyway (8). Rejected: a refusal that still happens goes
unseen (2; the build closes nothing, says why, and the run stops); risky or stuck tools
of a harmless server (3; the owner chose whole servers, and a stuck Bash command has the
same risk).

## 2026-11-01 — The loop's order

Epic: [loop-order](loop-order.md)

### D139 — Findings stay first; the loop does not change to core first

**Short:** The step order stays triage, build, design, and core work gets no rank of its
own, because a new order moves only 23% of the tokens to later and no plan limit has
stopped a run. The owner chose this after the numbers. Rejected: three levels with a Jev
alarm and a side pass per phase (much to build, side work stays the same size, and a
rebuild risk nobody can measure); free numbers per entry (each session rates its own
finding, so numbers climb; rating the whole queue costs an estimated 150,000 units); a
token share for side work (one side design costs 400,000–600,000 units, and the count
is about 20% too low).

### D140 — The loop never designs a phase

**Short:** The `phase` step, its session and its code leave `auto_loop.py`, `judge.py`
and `auto-design.md`. Only the owner shapes a phase, by hand in `/brainstorming`. When
nothing is left that the run may do, the run ends and says that new plan work needs his
brainstorming. Rejected: a phase session when only waiting work is left (the model's
proposal; the owner: "Auto-loop.py shouldn't brainstorm any of phases"); keeping the code
unused (dead code and text in every design session).

### D141 — A build that waits blocks only what it could not do

**Short:** The open items whose text a waiting build changed join the blocked set; if it
changed none, every open item joins. A new item clears nothing; an item leaves the set
by a new text, or when a design decides a hand-over entry. `[phase 999]` items never
start a build. Reason: since D118 a build tries one item, and each new item made a build
read the waiting ones again. Rejected: only narrowing the clearing (one wait would block
every item for the run); reading the words "waits for" in items (a game item can say
"the hand waits for a tap", and a skipped core item costs more than an idle build); a
`[waits]` mark (two skills and every project change); a file that keeps the set (D114).
Superseded in part by D180: an item leaves the set by a new title, not by any new text;
11 of 13 builds that a changed text started found nothing to do.

### D142 — An entry that an open item waits for goes first among designs

**Short:** Among design entries, one whose first 4 words stand in an open item goes
first, then the earliest phase, then the file order. Rejected: only the hand-over list of
this run (nono-grid's Klein grid pilot waited for an entry of an earlier build, so the
list was empty); a `[blocks]` mark (writers change, and the item text already names the
entry).

### D143 — A finding from a design session goes to the end of the run

**Short:** The entries a design session adds are held: no triage and no design while
anything else can run, then they take their turn and the run goes on. Rejected: holding
them for the next run (the model's proposal; the owner runs the loop overnight and must
not find it stopped in the morning); no rule (each link of a chain goes ahead of open
items: circle-draw, D41 to D43).

## 2026-11-01 — What waits for the owner

Epic: [waits-list](waits-list.md)

### D144 — The run ends with a short list of what waits

**Short:** "Waits for you:" moves to the very end of the run: each waiting build as
`Session N: <question>` and `claude --resume <id>`, each draft by its first sentence and
`/brainstorming`, one line for `[phase 999]` items. Each build writes an `Asks:` line
(about 300 units per waiting build). Full replies stay in the report file, in a part
`Full replies:`, and leave the console. The owner chose this after the options. It
replaces D112's full print for drafts in this list. Rejected: removing them from the
file too (to read one, he must open the session); keeping them on the console (the noise
stays above the list); the script finding the question alone (the last paragraph was
sometimes "Which do you want?"). Changed in part by D181: of the waiting builds that
found nothing to do, only the latest is listed.

### D145 — `--ask` lets the owner answer a waiting build during the run

**Short:** With `--ask` the loop pauses after a waiting build, shows the question and
waits for one line, for at most 50 minutes. An answer resumes the same session; Enter or
the limit puts it on the list. Without the option nothing changes. Reason: the cache
keeps a context about an hour, so an answer costs about 20,000 units in time and
240,000–330,000 a day later (measured). The owner chose this after the numbers.
Rejected: questions at the run's end only (most sessions are too old by then, so it
saves only typing); always pausing 10 minutes (a run with 11 waits stands still about 2
hours); the list alone (each late answer pays the full cache write).

## 2026-11-01 — A cut session that is done but has no result line

### D146 — A missing `result` line counts as an empty reply

**Short:** `reply_lines` takes `None` and treats it as an empty reply, so a cut session
that is done ends as finished, as `limit-resume.md` says. Rejected: treating such a
session as failed (its work is done and committed, and the next session would redo
nothing but the run would report a failure); resuming it to get a final reply (it costs
a session's cache write and the wait for the reset, for a reply that adds nothing).

## 2026-11-06 — An answer that the limit cuts

### D147 — Drop: an answer cut by the limit stays in the session

**Short:** The `## Discovered` entry "an answered part of `--ask` cut before the model
reads the answer" is dropped; the loop needs no change. Evidence: a prompt that the limit
rejects is still written to the session log, and the next turn reads it. nono-grid session
`0af71fd4` (by hand, 2026-10): the owner answered "2", the weekly limit rejected it, and
after the reset the model's first reply acted on "2". The limit-resume check (D127,
2026-10-26) showed that a headless `--resume` loads the earlier conversation from that
log. Not seen: this exact case in a headless run. Rejected: a live check (it needs a
headless build cut by a real limit right at the answer, costly and hard to time).

## 2026-11-06 — An answer to a hand-over

Epic: [waits-list](waits-list.md), "An answer to a hand-over (D148)"

### D148 — An `--ask` answer to a hand-over is the decision

**Short:** After a hand-over, the loop sends the owner's `--ask` answer inside a fixed
text of about 130 tokens. If the answer settles the `[design]` entry the build waits
for, the build adds a short decision that quotes the answer to the log, deletes the
entry, puts the decision's ID in place of each waiting note, commits and goes on. If
not, it adds the answer to the entry, commits and asks again. The owner chose this
after the options. Rejected: the answer only as input to the entry, for a design
session to decide (`--ask` would save almost nothing on a hand-over, and the build
would not go on); the rule in the build skill (every build would pay for it).

### D149 — The review of the answer rule: REVISE, nine objections

**Short:** A Skeptic review (74,353 tokens) brought 8 objections, and the designer added
one; the owner agreed with every proposed verdict. Accepted: the decision quotes the
answer, and the live check needs a real question on the console (1); "the entry you
wait for" and every waiting note (2); the live check needs the hand-over commit and
`You answered:` (3); `D1` in a new log (4); a partial answer goes into the entry (5);
the item gains the decision's ID, not new text (6); test 51 covers the whole path (7);
a new estimate of 8,000–32,000 units per answered hand-over (8); the last ID by a
search, not by reading the log, which here is about 24,000 tokens (9). Rejected: a loop
check for a build that keeps its entry (3; code for a failure not yet seen); doubts on
`cut_log.py` and a reused ID (4; D84 already covers short decisions, and the loop does
not start on uncommitted changes).

## 2026-11-17 — Test scope in build sessions

Epic: [test-scope](test-scope.md)

### D150 — A build runs only the tests of what it changed, and each full suite once at the end

**Short:** While it works, a build runs only the test files that name what it changed;
when none do, it waits. After its last change to code or data, it runs each full suite
once, each in its own command with the tool's longest time limit, and all suites again
after a fix for a failure it caused. The owner chose this after the options. Rejected:
only the changed area's suites at the end (about 60% saved, estimate, but a list of
shared files per project, and a missing entry hides a break); full suites only at a phase
end (about 80% saved, estimate, but a break stays on `main` for many items); both suites
at the same time (about 4 minutes less per item, but mixed output); no tests for an item
that changed only `.md` files (tests in this repo read `SKILL.md`).

### D151 — The review of the test scope: REVISE, ten objections

**Short:** A Skeptic review (22,752 tokens) brought 10 objections, and the designer added
none; the owner agreed with every proposed verdict. Accepted: after a fix, every full
suite runs again (1); "because of this item", and the safety claim becomes "as safe as
today" (2, in part); "when no test names them, wait for the full run" (4, in part); the
gain is "at most about a third, not measured" (5); calls "about the same, an estimate"
(6); the full run comes after the last change to code or data (7); no `.md` exemption (8);
the check compares with the start, and a second run after a fix is correct (10, in part).
Rejected: a rule for a suite longer than the limit (3; the skill's Stop rule covers it); a
selection that finds almost every test (4, in part; no worse than today); project wrapper
commands (9; the project's own command wins while it fits the limit).

## 2026-12-19 — Fable for design sessions on a Max plan

Epic: [fable-designs](fable-designs.md)

### D152 — On a Max plan, designs and their reviews run on Fable

**Short:** On a Max plan a design session runs on Fable at `medium`, and its review part
on Fable at `high`; on Pro, or with no known plan, both stay on Opus at `high` and
`xhigh`. `--b-effort` and `--r-effort` still win over these defaults. Rejected: Fable at
`high` for designs (most of the gain, but more tokens than the owner asked for); the
review on Opus (a model switch inside a session writes the whole context into a new cache
and loses Fable's reasoning); the review on Fable at `xhigh` (meaningfully more tokens
than `high` for a small gain, by Anthropic's docs).

### D153 — Triage runs on Opus at `medium` on every plan

**Short:** Triage moves from `high` to `medium`, on Opus, on Pro and Max alike; it keeps
`--b-effort` as its option. The owner chose it after the design. Rejected: `high` as
before (triage is about 6% of a run, and the owner judged `medium` enough); Sonnet (it
would save only about 3% of a run).

### D154 — The loop names the model of every session; sessions by hand stay the owner's choice

**Short:** Every part of every loop session gets `--model`; the owner's default model no
longer reaches the loop, and sessions started by hand do not change. Rejected: Fable in
the brainstorming skill's front matter (refused for token cost: tested 2026-12-18, a
skill's model lasts one turn, and each switch writes the context into another model's
cache, about 50,000–100,000 tokens per session, estimate); a launcher command that reads
the plan and starts Claude by hand (the owner keeps choosing by hand); the owner's
default model in the loop, as before (one `/model fable` by hand would move every build
to Fable).

### D155 — The plan tier comes from Claude Code's config file

**Short:** The loop reads `oauthAccount.organizationRateLimitTier` in `~/.claude.json`:
no model call, no tokens. An unreadable or missing value counts as an unknown plan, and
the run uses Opus as on Pro. Rejected: `claude auth status` (it reported `pro` on the
owner's Max 5x login, 2026-12-18); a short Fable call at the start (plan use on every
run, and it does not tell the plan size); an option the owner sets (the owner asked for
the plan to decide).

### D156 — The review of the Fable design: REVISE, twelve objections

**Short:** A Skeptic review (24,694 tokens) brought 10 objections, and the designer
added 2 (11, 12); the owner agreed with every proposed verdict. Accepted: the live check
proves only the mechanics, and one early end stops a whole run (1, in part); the cost
estimate becomes 1.4–1.8× per design and 15–25% per run (2); a stale tier after a
downgrade is a named risk (3, in part); the epic and the manual say what `--b-effort
high` does on Max (7); the Skeptic helper on Fable is a pass condition of the live check
(8); the check accepts any `claude-fable-` id (10, in part); with no plan numbers from
the probe the plan is unknown, so a login with an API key never gets Fable (11); the
first Fable design of a run may pass the week line by a little, a named risk (12).
Rejected: a session that changes its model between script starts (4; sessions resume
only inside one run, which reads the tier once); Fable designs that fail one after
another (5; the first failed session stops the run); a check of triage at `medium` (6;
the owner's choice, `--b-effort high` undoes it, and Jev still checks light decisions);
a louder sign of an unreadable config file (9; the run says `Plan tier: unknown`, and
Opus is the cheaper side); a fixed model id in place of the alias (10, in part; the
probe and `find-skill` use aliases too).

## 2026-12-19 — The toy entry of the Fable live check

Epic: [fable-designs](fable-designs.md), "The live check". From the `[phase 10] [design]`

### D157 — The Fable live check runs on the output-mismatch entry

**Short:** Run 2 of the Fable live check uses the toy of the review-effort check: run 1's
toy with the README saying `Hello, world` and the entry "The README promises the output
`Hello, world`, and `main.py` prints `Hello`". A fix of this defect changes the README or
`main.py`, so the decision gets a review. Rejected: the toy of auto-loop's Part 5 again
(its entry does not match the code, and every run parked it); two `claude -p` calls by
hand in place of the loop (about 70,000–100,000 units against 150,000–400,000, an
estimate, but the loop's pause and resume on Fable stay untested live, and condition 5
gets no real design numbers); a switch that forces a review on any decision (product
code for a test).

## 2026-12-19 — A key that stops the run after the current session

Epic: [soft-stop](soft-stop.md)

### D158 — Ctrl+X stops the run after the current session

**Short:** Ctrl+X asks the run to stop after the session that runs; the run prints one
line at once, lets the session end by its usual rules, and stops with exit code 0 and
the reason `you pressed Ctrl+X`. Ctrl+C stays the stop at once. The owner chose this
after the options. Rejected: Ctrl+C once for this stop and twice for the stop at once
(Windows sends Ctrl+C to the session too, the shield against that is untested with
`claude`, and one Ctrl+C would no longer stop at once); the plain `q` key (a stray key
press ends the run early); Ctrl+S, Ctrl+Q, Ctrl+D, Ctrl+Z (terminals give them a meaning
of their own); Ctrl+Break (it reaches the session too, and many keyboards have no such
key); a stop file (not a key, and the owner asked for one).

### D159 — After Ctrl+X, a cut session still waits for its reset

**Short:** When the 5-hour limit cuts the session after Ctrl+X, the run waits for the
reset and resumes the session as today, then stops; Ctrl+X pressed in that wait does the
same. The owner chose this after the options. Rejected: stop at the cut without the wait
(the run ends soon, but the session stays unfinished and counts as failed with exit code
1, a new way for a session to end).

### D160 — The key's limits: Windows with a console, one request, no key check in a question

**Short:** The key is on only on Windows with a console as standard input, and the start
line about it prints only then. A request cannot be taken back, and a second press does
nothing. With no session running, the run stops at once. While `--ask` reads an answer,
the run checks no key. Waits sleep in steps of one second so that the key line comes at
once. A failed session, no progress and the session cap keep their own reason and exit
code. The owner's check in a real console is a `[phase 999]` item. Rejected: the key on
Linux and macOS (another terminal mode for the whole run, and the owner does not use
them); a second press that takes the request back (a held key repeats itself, so the
result would be a matter of luck); a key check during the question (it would take keys
from the answer); an option to turn the key off (no need known).

## 2026-12-20 — Audit of the workflow: three changes after its review

Epic: [workflow-audit](workflow-audit.md)

**Understanding.**

- A full audit of the workflow: faster development, fewer tokens with no loss of quality,
  and the most exact designs.
- It measured 306 sessions since 2026-10-26 and found one new fact: cache reads seem to
  count almost nothing toward the plan limit.
- Three parts get built: a live check of the cache with the loop's cache switch, nine
  skills that leave the start-up text, and a small roles file for the design review.
- Two parts of the first design were dropped in its review: a rule for outside tools in
  designs, and a narrower unblock in the loop. The split of long builds waits.
- Nothing may add tokens to every session without a measured gain.
- It works when the check gives a clear yes or no, every unit test passes and the text
  checks pass.
- Not wanted: changes to effort levels, models, the size guide, the `/goal` question or
  the loop's unit weights.

**Assumptions,** confirmed with the design and its review: the plan counts the two caches
alike for every model, so a check on Opus also decides for Fable sessions; a run with
`--ask` keeps the 1-hour cache; if the 5-minute switch has no effect on the owner's plan,
the cache part ends there; `claude-approvals` stays in the skill list; text changes get
text checks only, with no headless test run; one new epic, phase 11, four `## Now` items;
the read weight of the old reports goes to `## Discovered` as a fact.

### D161 — Designs get no new rule for outside tools

**Short:** Brainstorming gets no rule to check how an outside tool behaves before a
design is written; nothing changes. Of 17 long builds that ended waiting, 8 stopped on an
outside tool's behavior, and a check at design time could have caught 2 or 3. Rejected:
the rule of the first design (dropped in the review, D168: it saves about as many tokens
as it costs, and an unattended design session would judge by itself which targets it may
run a tool against); a narrower rule, the same tool against the same target and the
expected result in the item (still no measured gain).

### D162 — One live check measures what cache writes and reads count toward the plan limit

**Short:** Five headless Opus runs and six Haiku probes, in a fixed order and with fixed
rules, measure the 5-hour points of a 1-hour cache write, a 5-minute cache write and
cache reads; about 25–35% of one 5-hour window, once. The owner chose this after the
options. Rejected: drop the cache question (a possible 14–27% by session type stays
unused); turn the 5-minute cache on without a check (up to 13% more use on builds if both
writes count the same, and nobody would know); a fit of old reports alone (done: it
cannot tell the weight of a write); smaller prompts when the plan number has decimals (a
second way to run a check that runs once); runs in turn, A B A B (more rounding error).

### D163 — The loop gets the 5-minute cache only after a clear yes of the check

**Short:** After `Writes: yes` from the check of D162, `auto_loop.py` sets
`FORCE_PROMPT_CACHING_5M=1` for every session it starts; a run with `--ask` keeps the
1-hour cache, so D145 holds. `yes` needs a ratio of 1.3 or more, two runs of each type
within 2 points, at most 10% of the B runs' writes in the 1-hour cache, and a start-up
text that B2 reads from the cache like A2; every other case is `no`, and nothing is
built. The line is 1.3: the price list gives 1.6, equal counting 1.0, and the break-even
is 1.22 for builds, 1.09 for designs and 1.02 for triage. Rejected: a line of 1.5 (one
percent of rounding could turn a true 1.6 into a no); the 5-minute cache with `--ask`
too (an answer after 50 minutes would write the whole context again); a second check on
Fable (the cost again; a named risk in its place).

### D164 — Nine new skills become slash-only

**Short:** Nine skills that joined the skill list after D38 get `"user-invocable-only"`
in `skillOverrides`: six `anthropic-skills` ones (two widget builders, two browser
skills, computer use, deep research), `ship-local`, `steward` and `eval-builder`. About
1,400 tokens leave every session's start-up text (an estimate; two Haiku runs measure
it). The rules of D38 hold. Rejected: `claude-approvals` too (its description guards
edits to a Claude Approvals policy file); removing unused tools from loop sessions as
well (under 1%, and a changed tool list loses the shared cache).

### D165 — The design review reads its roles from a small file, not from the library skill

**Short:** The four roles of a design review move to
`skills/brainstorming/review-roles.md`, about 300 tokens; step 1 of "Design review" reads
that file, and the loop no longer adds the library skill's folder. The review of D26 and
D61 is unchanged, and `auto-design.md` is not touched. Reason: the 73 auto designs read
the library skill's 1,729 tokens 56 times for the roles alone, about 0.3% of all units.
Rejected: the whole "Design review" section in a side file (the first design: six files
for the same gain); the roles inside `SKILL.md` (text in every session for a rare step);
moving "Queue triage" and "Choosing project skills" too (under 1%, edits in four files);
moving "Goal condition" (the loop reads the `/goal` line there).

### D166 — The blocked set stays as D141 set it

**Short:** A decided hand-over still empties the whole blocked set; nothing changes.
About 30 builds since November started later in a run and found every item waiting,
about 55,000 units each; why each one started was not counted. Rejected: a decided
hand-over unblocks only the items that name its entry (dropped in the review, D168: an
item that names the entry in other words would stay blocked, and an unattended run would
end early); a `[waits]` mark on items (D141 ruled it out).

### D167 — The split of long builds waits for the live check

**Short:** Nothing changes in the size guide of D119 now; the `[phase 8]` entry stays in
`## Discovered` with the new numbers, and the check of D162 adds whether cache reads
count. The owner chose this after the options. Reason: long builds close an item as often
as normal ones (68% against 66%), and if reads count nothing a split only adds session
starts. Rejected: drop the entry now (long builds use 51% of build cost even without
reads); a live run of an outside tool as its own item now (more sessions, and maybe more
cost in all).

### D168 — The review of the workflow audit: REVISE, twelve objections

**Short:** A Skeptic review (58,941 tokens) brought 12 objections before the commit, and
the designer corrected 3 of his own numbers (13–15); the owner agreed with every proposed
verdict. Accepted: the check runs in block order, each type's two runs must agree within
2 points, and the odds of a wrong result are worked out (1); the break-even by session
type is in the epic and Fable is a named risk (2, in part); run C has chained steps, a
line that scales with the tokens read, and `Reads: unclear` (3); the check's rules are
exact: 10% for "no effect", no smaller prompts, output in the reads rule (4); the rule
for outside tools is dropped: it can run a tool against a host the owner does not own,
and its cost and gain are unproven (5 in part, 6, 9); the narrower unblock is dropped: it
can keep a buildable item blocked, and its need is unproven (7, 10); every share is given
without reads too (8); the review's file shrinks to the roles, with `auto-design.md`
untouched (11, in part); `claude-approvals` stays listed and two Haiku runs measure the
skills' saving (12); 8 of the 17 long waiting builds stopped on an outside tool, not
"nearly all" (13); 30 empty builds since November, not 38 (14); the start-up growth is
partly the projects' own files (15). Rejected: a higher line than 1.3 (2, in part; the
two likely results are 1.0 and 1.6); "a headless session may not find the roles file"
(11, in part; the loop adds that folder, and `auto-design.md` is read from it in every
design); "the `skillOverrides` value is unverified" (12, in part; 27 such keys work
today).

## 2026-12-20 — Auto triage: eight findings of phases 2, 7 and 8

### D169 — The phase order reads the letter of a phase mark

**Short:** Decided by the model: fixed. `phase_number` in `auto_loop.py` reads
`[phase 4b]` and `[phase 4c]` as 4, so the file order decided between them (nono-grid,
2026-10-26). The sort now reads the letter too: `4` before `4b`, `4b` before `4c`, `4c`
before `5`. Rejected: leaving it (a later sub-phase can run before an earlier one).

### D170 — A pasted `/goal` line: the README says to type it

**Short:** Decided by the model (Jev 0.83): nothing in the tools changes; the README gets
one line: a pasted `/goal` line sets no goal, so type `/goal` as a command. Rejected: a
hook that turns a pasted `/goal` line into a goal.

### D171 — The two questions that ended long builds: dropped

**Short:** Decided by the model (Jev 0.78): nothing changes and the entry is dropped. The
audit of 2026-12-20 already weighed these stops; D161 and D166 decided no new rule and no
change to the blocked set. Rejected: a check whether the second build could see the first
one's question.

## 2026-12-20 — Auto design: a late answer in a long `/goal` session

### D172 — A late answer in a by-hand `/goal` session: nothing changes

**Short:** Decided by the model (plain 0.38): nothing changes and the entry is dropped.
What is lost: an answer that comes more than an hour late in a by-hand `/goal` session
writes that session's context to the cache once more, about 100,000 tokens for a normal
build and up to about 200,000 for a long one; it was 408,000 before D126. Rejected: a
line in the build skill that tells the owner to start a new session after an hour (a new
start costs about the same as the write, and the line would load in every build session
with no measured gain); a keep-alive call every 50 minutes (it needs a running process,
reads the whole context each time, and loses on an overnight wait); a size stop (D126
removed it).

## 2026-12-20 — Auto design: failed folders after a library update

Epic: [skill-library-update](skill-library-update.md), "Failed folders after the run"

### D173 — Failed folders after an update: nothing changes

**Short:** Decided by the model (plain 0.09): nothing changes in `skill_update.py` and
the entry is dropped. What is lost: for about one day, until the collection's next
release, a second run prints `up to date` without naming the folders that failed, and
a folder that failed for a passing reason waits for that release. Rejected: a list of
failed folders in the state file with a second line after `up to date` (a build of
about 100,000 tokens for a gap of about one day); a flag `--retry` (no seen case needs
it; for `pentest-tools` a 135 MB download that fails again); an automatic retry on
every update (an endless download while one folder always fails); keeping the old
release in the state file (the same).

## 2026-12-20 — Auto design: tiny apps among the search winners

Epic: [genre-research](genre-research.md), "The marks and the set (D94)"

### D174 — Tiny apps among the search winners: nothing changes

**Short:** Decided by the model (plain 0.08): nothing changes in `genre_research.py`
or its skill, and the entry is dropped. A tiny app at a first search place stays a
winner, in one group with the chart apps (D94, D97). What is lost: such apps took 2 of
the 20 places of the test set and about 12 of its 140 pictures, gave about 4% of the
winners' reviews, and count as winners in "Must-haves", "Can a small team compete" and
"Store words". The owner can remove them when he confirms the list. Rejected: a lowest
number of ratings for a search winner (the owner wants no filter by ratings, D94); a
third group for search winners in the counts (the digest is at its size limit, and
Claude would read more in every run); a warning line in the skill (the list already
shows the ratings and the search place).

## 2026-12-20 — Auto design: a headless build that did not hand over

Epic: [one-item-sessions](one-item-sessions.md), "The safety stop, removed (D126)"

### D175 — A headless build that did not hand over: nothing changes

**Short:** Decided by the model (plain 0.05): nothing changes in `auto_loop.py` or the
build skill, and the entry is dropped. The failure had one cause: the settings rejected
a skill with a hook in its frontmatter, so the build ran without the hand-over rule.
D126 removed the hook, and a later headless build handed over as D103 says (session
93a038b1, 2026-11-06). What is lost: if a build runs without its skill again, it can
repeat this. The loop then fails the session for uncommitted changes and names the
files, but it does not say that the skill did not load. The owner cleans the tree by
hand. Rejected: a loop check that the build skill loaded (code for a failure not seen
since its cause went); the hand-over rule copied into the `/goal` line (text that every
build session pays for).

## 2026-12-20 — Auto design: the run total of units is too low

Epic: [auto-loop](auto-loop.md), the line "The units come from…" under the report's format

### D176 — The run's units come from `modelUsage`, with helpers, counted once per session

**Short:** Decided by the model (plain 0.58): `auto_loop.py` counts units from the
`modelUsage` numbers of every `result` event, which hold the main agent and its
helpers. These numbers run on over a session and its resumes, so the loop keeps the
last total per session id and adds only the growth; a total lower than the kept one
counts in full. A `result` with no `modelUsage` counts from `usage`, as before, once per
event. This also answers the entry "The report's units leave out the calls of helpers".
Still lost: a session killed before any `result` event. Rejected: reading the session
log files of Claude Code (exact for killed sessions too, but a private file layout, and
more code); summing the `usage` of each message in the stream (it missed output tokens:
55,538 against 56,998, and needs a rule for repeated messages); nothing changes (the
total stays about 7% low, 20% and more for reviewed designs).

## 2026-12-20 — Auto design: the weight of a cache read in the loop's units

Epic: [workflow-audit](workflow-audit.md), "What the plan limit counts"

### D177 — The loop's unit weights stay; a cache read counts 0.1: nothing changes

**Short:** Decided by the model (plain 0.04): nothing changes in `auto_loop.py`, and the
entry is dropped. The units are price weights by design
([cheaper-sessions](cheaper-sessions.md)), not a model of the plan limit, and the report
prints the plan numbers next to them. The fit of 210 old reports is weak evidence: an
error of 2.7 points at a weight of 0 against 3.5 at 0.1. The live check of D162 measures
reads directly and writes a `Reads:` line to the epic; the audit's confirmed design also
left the unit weights alone. What is lost: if reads count nothing, the units show
sessions with many cache reads, long builds most of all, as heavier on the plan than
they are. Until the check runs, compare costs with the "without reads" numbers of the
audit as well. The fact stays in the epic. Assumption: a clear `Reads:` line is the
moment to ask again about the weights; nothing starts that by itself. Rejected: a read
weight of 0 now (one fit decides, and every older unit number stops matching new ones);
a second total without reads in the report (a longer report line before the check
says it is needed).

## 2026-12-22 — A build that the run answered leaves the list

Epic: [waits-list](waits-list.md), "A build that the run answered leaves the list (D178)"

### D178 — A waiting build leaves the list when a design session of the run decides what it handed over

**Short:** The loop keeps, for each waiting build, the `[design]` entries it added. When
a design session of the run decides the last of them, the build leaves "Waits for you:"
and `Full replies:`, and the loop says `Session N no longer waits: session M decided
what it asked.` The blocked set stays as it is (D141, D166). Known loss: a question with
a second part, such as "and allow web access", leaves the list with its build; a later
build asks again, and the item's text keeps it. Rejected: a design for the repeated
questions in the same session (D166 decided their cause; the list side needs its own
design, and the owner chose the small fix); the line kept with a mark "answered" (still
a line to read); leaving when the entry is gone for any reason (a parked entry is no
answer); keeping the build until a later build ran (more code for a rare case).
Changed in part by D179: the reply stays in `Full replies:`, and the line says "decided
what it handed over".

### D179 — The review of the answered-build rule: REVISE, twelve objections

**Short:** A Skeptic review (40,244 tokens) brought 10 objections after the commit of
D178, and the designer added 2 of his own (11–12); the owner agreed with every proposed
verdict, and chose that only a design session's `decided` counts as an answer. Accepted:
the answered build's reply stays in `Full replies:`, in the file only, under a head line
that says it no longer waits (2; 1 in part); the line says "decided what it handed
over", is a change line of the deciding session, and so stands in "What the run did"
too (8; 1 in part); an entry with no text after its marks is not kept (3, in part);
`decided` is the word the loop reports today, and a failed or cut design session answers
nothing (4); a text with more words at its end still matches, and a rewritten start
leaves the build listed (5, in part); two more tests, a grown text and `--ask` after
Enter, and test 1 also checks the file, the reply and the old line (6, in part); the
cost part names the build that asks again in the next run, an estimated 55,000–68,000
units (7); only the end list and `Full replies:` read the run's waits (9); the sentence
"only a design session can answer a `[design]` entry" was false: an auto triage can
decide one by a passed proposal, and a later build can by an `--ask` answer, and in
both cases the build stays listed (10, 11); `parked` is explained in the epic and stays
no answer (12). Rejected: "a short entry can be the start of another build's entry" (3,
in part; that entry would have to repeat the first one whole, and the blocked set uses
the same comparison); a warning when no text matches (5, in part; the dead line is the
sign, and it is the safe side); new tests for the blocked set and the hand-over list (6,
in part; the tests of D141 guard them and must still pass); a triage decision or
`parked` as an answer (the owner's choice: the item stays blocked then (D141), so a run
could say "only work that waits for you is left" and then "Nothing waits for you.").

## 2026-12-22 — Idle builds after an edited item, and one line for builds that found nothing to do

### D180 — A blocked item leaves the set by a new title, not by a new text

**Short:** The blocked set holds item titles (the item key), so an edit that keeps the
title keeps the item blocked; a new item, a new title and a decided hand-over still
start a build. Reason, from a replay of 16 runs: 11 of 13 builds started only by a
changed text found nothing to do, about 750,000 units (estimate), while 73 of 89 builds
started only by a new item closed one. The owner chose this after the options.
Rejected: keeping D141 (about 11 idle builds per 16 runs for 2 useful ones); a decided
design frees the items that hold the first 4 words of its entry (measured: it would
have started none of the 13 builds); only edits by a design or a triage keep the block
(the 2 useful builds were also edits by a design); a line from the editing session that
says the item is free (new text in every design session); reading "waits for" in items
and a `[waits]` mark (D141 ruled both out). Changed in part by D182: a decided design
frees the items that hold the first 4 words of its entry after all, as a guard for the
case of D142.

### D181 — Of the waiting builds that found nothing to do, only the latest is listed

**Short:** A waiting build that changed no open item and added no entry found nothing
to do; "Waits for you:" shows only the latest of them, then one line `N earlier builds
found nothing to do. Their replies are in the report.` The report file keeps every
reply. It narrows D144, rule 2. The owner chose this after the options. Reason: in the
run `outer_audit_tool-20261222-1728` 10 of 14 lines asked one thing, and with D180 5 of
7 still would. Rejected: keeping every waiting build listed (5 lines with one question);
merging lines with the same question (the script cannot compare meanings: the builds
word one question in many ways). Changed in part by D182: such a build is one that made
no commit; the line names the hidden sessions and stands under the listed build; and 7
lines are left only with D178 and D180 together.

### D182 — The review of the blocked-title and latest-idle-build rules: REVISE, ten objections

**Short:** A Skeptic review (55,858 tokens) brought 10 objections after the commit of
D180 and D181; the owner agreed with every proposed verdict. Accepted: "found nothing to
do" means that the build made no commit, so a build that closed an item or worked in the
code and then asks stays listed (1); a decided design frees the items that hold the
first 4 words of its entry, the rule that D180 had dropped, because the replay holds no
run of nono-grid, where the case of D142 comes from (2 in part, 7); the text no longer
says that the latest build's question covers everything that waits (3); the `--ask` edge
case says what the owner sees, and triage is named as a session that edits items (5, in
part); the text says that the replay sorted builds by title and that its numbers are no
re-run under the new rule (6, in part), and it states the sample's limits: 14 of 16 runs
from one project, 6 of the 11 idle builds from one run (7); the line names the hidden
sessions and stands under the listed build, `Sessions 13, 28, 32 and 49 also found
nothing to do. Their replies are in the report.`, with a test for its place (9, in
part); the counts are corrected: D180 removes 5 of the 10 repeated lines and session 23,
and 7 lines are left only with D178 and D180 together (10). Rejected: an old line that
stays on the list after a later session settled its question (2, in part; it happens
before D181 too: D178's edge cases); two items with one title as a real risk (4;
measured: 0 of 552 versions of `TODO.md` in 5 projects since 2026-11-01, and rule 3 now
says so); a new rule for an `--ask` answer that edits a blocked item (5, in part; it
needs `--ask`, an earlier unanswered wait on that item and a later answer, and it was
not counted); keeping the replay script (6, in part; brainstorming leaves no tools
behind, and the text gives the method); preferring a listed build with an `Asks:` line
(8; measured: 88 of 100 waiting builds since 2026-11-02 have the line, the fallback is
the reply's last line, and the rule would add code and blur "latest"); tests for a build
with no session ID and for `--ask` with Enter (9, in part; the rule does not branch on
them).

## 2026-12-22 — Auto triage: one finding of phase 7

### D183 — A triage that decides a hand-over entry changes nothing in the loop

**Short:** Decided by the model (Jev 0.67): nothing changes; only a design session's
`decided` empties the blocked set and takes a build off "Waits for you:" (D141, D179).
Reason: the reports of 82 runs hold 126 triages, 44 of them after a waiting build that
added an entry, and no clear case of a triage that decided a build's blocking question
(found by comparing decision titles with entry texts, so a case can be missed); the
next run starts with an empty blocked set. Rejected: `settle` also counts a hand-over
entry that a triage decided as answered, for the blocked set and the list (a few lines,
but no seen case; it can be added later).

## 2026-12-23 — Role skills are proposed after a brainstorming session

### D184 — At its end, a brainstorming session with the owner names up to three role skills

**Short:** Decided by the owner, 2026-12-23: at step 5, when the project has
`docs/business/roles.md`, the agent reads it and names at most three role commands with
the epic's path and a reason, or none when no line fits. Not in a triage, not in an
auto design or auto triage session. The agent never runs a role. Cost: about 90 tokens
of skill text per brainstorming session, about 300 more in a project with the list
(estimates). Rejected: a helper agent per role (15,000 to 30,000 tokens of start-up
text each; refused for token cost); running the fitting roles at once (costly work
that starts on its own); role skills in the session's skill list so the model picks
them (text in every session's start); a proposal after a triage (the owner ruled it
out). Changed by D186: the proposal stands in the summary message of step 3, before the
owner confirms, and the roles list is read with the step 1 reads.

## 2026-12-23 — The review of the role proposal

### D185 — The review of the role proposal and the business roles: REVISE

**Short:** Decided by the owner, 2026-12-23: the design is revised after one review of
both epics, this one and `business-roles.md` in `outer_audit_tool`; the full list of the
24 objections and their outcome is that project's D184. Accepted, of the points on this
epic: a role looked at a design only after its commit (D186); the triggers of three
roles overlapped and the rule was about twice its own word limit (the eight trigger
lines stand in that project's epic, and the rule's exact words stand in
`role-proposal.md`); one more model step at the end of every brainstorming session to
find the roles list (D186: the list is read with the step 1 reads). Rejected: the rule
is global while the roles serve one business (the owner confirmed it; about 100 tokens
per brainstorming session, and the project's own rules file would load in every session
of that project); text checks do not prove the agent's behavior (a headless session
cannot reach the summary step with no owner; the first real session is the check); a
line for `auto-triage.md` (a triage replaces steps 1 to 3, which hold the read and the
proposal). The Skeptic helper used 30,916 tokens (measured).

### D186 — The role proposal stands in the summary message, before the owner confirms

**Short:** Decided by the owner, 2026-12-23: in a session with the owner, the roles
list is read with the step 1 reads, and the step 3 message names at most three role
commands with a reason each, or none. The owner may run a role before he confirms; it
reads the design from the session, and the agent then asks the confirmation question
again. Nothing happens at step 5. Changes D184 in its place and time. The owner asked
whether the design review can come as early: it already can; asked for at step 3, the
epic file is written first, because the Skeptic is a separate helper and reads a file.
No change there. Rejected: the proposal after the commit (the build items are queued
before a role has looked, a finding needs a new design session, and every project pays
one more model step at the session's end).

## 2026-12-23 — Role learning: a direction that waits for real use of the roles

Understanding: the owner wants role skills that learn: they gain knowledge the model
lacks, keep it per project and answer better over time. First for the roles of
`checkup`; the engine is general. Limits: the lowest token cost, a flat cost per use,
learning only at his word, stored web text is data. Success: answers to fixed real
questions get better after a learning run. Not included: the paper's loop for roles,
whole books, a search that starts on its own, a knowledge graph from the start, any
build now. Epic: `role-learning.md`.

Assumptions: the engine will live in this repo and the store in each project; no
`PLAN.md` line before the design session; the roles design of `checkup` does not change
now.

### D187 — The paper's loop is not used to train role skills

**Short:** Decided by the owner, 2026-12-23: the loop of "EvoSkill v2" (arXiv
2610.25931: a solver runs a fixed task list, a grader scores each try, a second agent
rewrites the skill) is not used for role skills. No program can grade advice on law or
marketing, and one role would cost 8 to 13 million tokens (estimate: 270 runs of 30,000
to 50,000 tokens). Kept from the paper: a change counts as learning only when a test
shows better answers. Rejected: the loop with a model as the grader (the role learns to
please the judge, and the paper itself warns that a higher score does not prove a
better skill); the loop for skills with a result a program can check (a separate topic,
not designed here).

### D188 — The full learning form is refused for token cost; a small core is the direction

**Short:** Decided by the owner, 2026-12-23, after the agent refused his first form for
token cost: no training session that reads whole books and articles into a role's
instructions, and no role that searches the web on its own. Estimates: one book is
110,000 to 160,000 tokens, five books for each of nine roles 5 to 7 million; the model
already knows the well-known books. The direction: a learning run only at the owner's
word; local or low-cost models do the heavy reading; stored text is data and never
changes a role's instruction file; no client detail in the store; a before-and-after
test on real questions. Rejected: the full form (the cost, and web text as instruction
text can carry hidden commands); a file per role that is read whole (it presses on the
context as the knowledge grows, D189).

### D189 — A role looks its knowledge up: hybrid search with a local model, under a fixed limit

**Short:** Decided by the owner, 2026-12-23: the store may hold many documents, and he
accepts the local setup work. One script returns the few fitting pieces under a fixed
limit of text, at most once per answer, so one use costs the same at any store size
(about 500 to 1,000 tokens and one more model step, estimate). The search is hybrid:
word search and meaning search together, with a local model. The files are the truth,
and every index can be built again from them. A knowledge graph stays open for the
later design, measured on the test questions. Rejected: a file read whole (it grows
with the knowledge); word search alone as the start (the owner expects many documents);
a knowledge graph from the start (it helps with questions that link many documents, not
with finding one fact; a small local model builds wrong links; a graph answer brings
several thousand tokens per use); a search in several model steps (each step sends the
context again); a database server, an MCP server or a helper agent.

### D190 — The design waits for real use of the roles and starts with one role

**Short:** Decided by the owner, 2026-12-23: nothing is built now. He collects weak
answers by hand in `docs/business/role-notes.md` of `outer_audit_tool`. The design
session starts at his word, a good moment being about 10 lines for one role, and the
engine is first built for that one role. The session first sorts the lines by cause;
when few come from a missing fact, the engine is not built. Starting ideas for that
session, not fixed: the engine as a slash-only skill with scripts in this repo, the
store in each project, the form of a note, a cleaning command. No `PLAN.md` line until
then. Rejected: the design now (nobody knows yet where a role answers badly, so the
weak spots would be guesses); all nine roles at once (10 lines cannot test nine roles).
Changed by D192: the lines are no longer collected only by hand.

### D191 — The review of role learning: REVISE

**Short:** Decided by the owner, 2026-12-23: all 12 objections of the Skeptic are
accepted, and none is rejected. Changed in what the epic fixes: only the owner's
decisions stay fixed, and the note form, the cleaning command and the engine's home
became starting ideas (objection 11); one role first, and the sort by cause (10, 11);
the cost of the test, 300,000 to 500,000 tokens per compare as an estimate, and at most
one lookup per answer (5); the rule "drop old notes" is gone (9); no client detail in
the store, and only local models read the business's own results (12); "no change to
the roles of `checkup`" means now (6). New open points for the later design: the form
and the judge of the test (1); questions kept apart from the learning (2); whether a
note is true, and what the scan checks (3); other sessions that find the store by a
plain search (4); when a role calls the lookup (6); nothing fits, or the script or the
local model does not run (7); facts the model already knows (8); notes that disagree
(9); the language of the sources (12). A limit that stays: the owner cannot notice an
answer that is sure but wrong, so it is never collected (10). The Skeptic helper used
30,568 tokens (measured); the helper that read the paper used 29,936 (measured).

## 2026-12-23 — Weak answers of the roles are collected with three helpers

### D192 — A log, a web review and a note command in `checkup` fill the notes file

**Short:** Decided by the owner, 2026-12-23: the owner asked to automate the collection
of weak answers. In `checkup`, a script logs every role answer at no token cost,
`/review-role-answer` checks every claim of one answer on the web at his word and
proposes lines, and `/role-note` records what he finds out later. The design, its
review and the build items stand in that project: `role-answer-check.md`, its D214 to
D217. Changes D190 in one point: the lines are not collected only by hand. A line now
names the matter, the origin (`review` or `owner`) and a link. Nothing is built in this
repo. Rejected: the role writes its own log entry (one more model step and about 500
tokens at every role use, estimate); a rule that makes every session watch for wrong
role answers (text in every session, and a later session does not hold the old
answers); the three parts in this repo now (only one project has roles; they can move
when a second one has them).

## 2026-12-23 — Auto design: the update holds back skills with hidden characters

Epic: [skill-update-hidden-characters](skill-update-hidden-characters.md)

### D193 — The update holds back a new or updated folder with hidden characters

**Short:** Decided by the model (review, fact: decisions): before a new or updated
folder moves into the library, `skill_update.py` looks for Unicode tag characters
(U+E0000–E007F) and text-direction controls (U+202A–202E, U+2066–2069) in the folder's
name, in every file path and in every file without a NUL byte, decoded as UTF-8 with
bad bytes replaced; a folder with a hit gets the state `hidden`, is not moved in, and
is named with its first hit in a report line that appears only on a hit. No model is
called. This narrows D74, as D78 did. What is lost: harmful plain text, harmful
scripts and other hidden forms pass. Rejected: nothing changes (a hidden instruction
arrives unseen); a phrase list (16 skills match today, ordinary security skills among
them); a model that reads every skill (refused on token cost, an estimated 5 million
tokens per pass); a check only at the copy into a project (`/find-skill` uses skills
straight from the library); a scan of the whole library on every update (a second
read of unchanged folders); only valid UTF-8 files (one bad byte switches the check
off); zero-width characters in the list (ordinary texts hold them); a flag that lets
a folder in (no seen case).

## 2026-12-23 — Roles in a loop design session

Epic: [roles-in-loop](roles-in-loop.md)

Understanding: the owner wants role skills inside the auto loop. A design session of
the loop lets the roles that fit its design look at it before the design is written,
prints one line per role, and the run's end shows a count per role. He wants to see how
often roles come into the workflow. His idea also held a web review of every role
answer (`/review-role-answer auto` of `checkup`). Limits: the lowest token cost, no
helper agent. Success: the role lines and the count line come in a real run. Not
included: a review of role answers now, roles in a triage or a build, any change of the
owner's own sessions.

Assumptions: only loop design sessions; at most three roles per design, as in D186; the
session reads the role file itself, because the model cannot start a slash-only skill;
a wait that a role causes skips the judge check and the Skeptic review; the count rests
on the lines that the session writes; the rule is global, as D185 accepted for the
proposal; phase 12 of `PLAN.md` gets a second outcome and is open again; the review
waits as a draft entry in `## Discovered`; the `checkup` epics are corrected by a
session there, because a loop run was active in that project.

### D194 — A loop design session runs the roles that fit its design; role answers get no review now

**Short:** Decided by the owner, 2026-12-23: in a design session of the loop, which
follows `auto-design.md`, the session reads the project's roles list, takes at most
three roles whose line fits its design, reads their files and answers as each role
before the design is checked and written. No review of role answers now; it comes
later, after `/review-role-answer` is built in `checkup` and one real review is
measured. Changes D184 and D186 in one point: in the loop the agent runs a role itself;
a session with the owner stays as D186 says. Measured: a design session of `checkup`
costs about 390,000 units (31 sessions). Estimates: one role 30,000 to 40,000 units,
each further one about 12,000, a large run 150,000 to 300,000 units, 1 to 2%. Rejected:
a count only, with no role run (about 15,000 units per run; the designs get no business
view); a review of every role answer (refused by the agent for token cost: about 80,000
units and 7 to 13 web searches per answer, 2.5 times the answer it checks, 550,000 to
1,100,000 units per large run); a review only of an answer that changed the design (it
waits with the review); a helper agent per role (15,000 to 30,000 tokens of start-up
text each); the script starts a role as a slash command (a new process per role, and
the whole session is sent again).

### D195 — A role can make a loop design wait as a draft

**Short:** Decided by the owner, 2026-12-23: a loop design waits when it rests on a
point that only the owner can settle: a price, a text a client signs, or a rule of law
or tax that the project's files do not confirm. The session skips the judge check and
the review and writes a draft whose reason names the role and the point. In every other
case the session uses the advice and decides. Cost: one session with the owner per
draft, about 100,000 to 150,000 units more than a decided design; a guess of 1 to 3
drafts per large run with no lookups. Rejected: advice only (no new stops, but the loop
can build against a role's warning, and the owner sees it only after the run).

### D196 — A line per role, a line when none fits, and a count at the run's end

**Short:** Decided in the session and changed by the review (D198), 2026-12-23: after
it decided, the session writes `PROGRESS: Role /<command> <no change, changed or
waits>: …` for each role, or `PROGRESS: Roles: none fits.` The script counts these
lines in design sessions and uses no tokens. The run's end shows the designs with a
role, the count per role, how many answers changed a design, made it wait or changed
nothing, the designs that no role fit, and the designs that wrote no roles line.
Rejected: counting reads of role files (a design about a role file reads it as context;
3 or 4 of 14 entries in one run); no line when none fits (`0 of 14` looks the same when
the session ignored the rule); the result word before the decision (it would count what
the role wanted); the result word after free words (a colon in them can give the wrong
result). Superseded by D200 in one point: the lines stand in the session's final reply,
not "after it decided".

### D197 — A role in the loop works as its file says, the web included

**Short:** Decided by the owner, 2026-12-23, against the agent's proposal: `/lawyer`,
and any other role that needs it, has access to the internet in the loop. So a role
works as its file says: in `checkup`, `/lawyer` and `/accountant` look a rule up on an
official site and write its row, at most 3 lookups per use, and the session commits the
row with its files. What a role would ask the owner stays an open point. The loop adds
no web tool of its own; a lookup works where the project's settings allow it. Cost:
about 15,000 to 30,000 units more per use with lookups (estimate). Risks that stay: a
row written with nobody watching is trusted for 90 days; a web page is untrusted text
in a session that has a shell. Rejected: no web and no file write for a role in the
loop (the agent's assumption; `/lawyer` would have little to say, and an open rule of
law would always make the design wait).

### D198 — The review of roles in the loop: REVISE

**Short:** Decided by the owner, 2026-12-23: the design is revised after one review
with 12 objections. Accepted: 1, the count can be wrong both ways (the none line, the
state "wrote no roles line", and a missing file counts only by a line); 4, the result
word was written before the decision (the lines come after it); 5, the role file can
overrule one sentence of the rule (by D197 the file rules; the words "as the design
session again" and "stays an open point" are added); 8, the first test was a real run
on real work (one headless run on a toy, about 150,000 to 250,000 units, agreed by the
owner); 9, the script parsed free text (the result word stands directly after the
role's name). Accepted in part: 2, `/lawyer` has little to say without the web (the
owner gave the roles their web access, D197; the guess of waits per run stands in the
epic); 3, a made-up point parks a design that nothing checked (the skip stays; the
owner's session on the draft is the check); 6, the edge cases never reach the session
(each is marked as rule text, script or expectation; no more rule text, for token
cost); 7, `no change` does not show a role that wrongly agrees (the risk text is
corrected; the full answer stays in the session's log); 10, the cost numbers are soft
(the share in a small session and the base of the estimate are added; no size limit).
Rejected: 11, the `checkup` files change before the rule is built (a design file comes
before its build; nothing is written there while a loop run is active, so the
correction waits as an item); 12, the global rule holds one project's paths (the
convention of D186 and Claude Code's own skill folder; the failed read is checked by
the next loop run of a project with no list). The Skeptic helper used 30,038 tokens
(measured).

## 2026-12-23 — Auto triage: one finding of phase 1

### D199 — A done phase in `PLAN.md` loses its "Done when" paragraph

**Short:** Decided by the model (Jev 0.69): `PLAN.md` comes back under 150 lines. Each
phase marked done loses its "Done when" paragraph; its heading, goal line and outcome
lines with their epic links stay. An open phase keeps its "Done when". Git history keeps
the removed text. Rejected: a higher limit than 150 lines (every build session reads the
file whole); a file of its own for the done phases (one more file to keep). Superseded by
D218 in one point: a done phase keeps its heading and its links only.

## 2026-12-23 — Auto design: the roles lines stand in the final reply

### D200 — The roles lines of a loop design stand in its final reply

**Short:** Decided by the model (review, fact: decisions; it changes D196): a loop
design session writes its roles lines in its final reply, directly before the
`AUTO DESIGN` end line. `auto-design.md` changes in two places: step 2 says that step 7
writes the lines; step 7 says "With a roles list, first write the roles lines of step
2", and that the rule against `PROGRESS:` lines in a final reply does not hold for
them. `auto_loop.py` does not change: it already reads the final reply; one unit test
proves it. No second live run. The live check item waits for the owner's next real
loop run, and closes on an end line with at least one design with a role and no part
`wrote no roles line`. Rejected: stronger words for a line in the middle of the session
(the failed session wrote no text there); a change of `PROGRESS_RULE` (more text in
every build and triage session); a script that reads `## Roles` in the epic file (a
design with one decision has no epic file); plain role lines with no `PROGRESS:` word
(new script code for the same thing).

## 2026-12-29 — The repo is public

### D201 — The GitHub repo is public

**Short:** The GitHub repo is public, by the owner's choice, since about 2026-12-20; it
replaces D7. The commit email stays in the history. `PLAN.md` and
`docs/epics/workflow-repo.md` stop saying "private"; `CHANGELOG.md` and `TODO_DONE.md`
keep their old words, as history. `README.md` gets a credit paragraph for the
`brainstorming` skill and its review roles: the two community skills, their collection
`sickn33/agentic-awesome-skills`, its CC BY 4.0 license, and that the owner rewrote the
text. Rejected: a rewrite of the history to remove the email (a forced push, hard to
undo, and copies may exist); the repo back to private (the owner wants it public); a
credit line in the skill file (it loads in every brainstorming session); no credit (the
license asks for it).

## 2026-12-29 — A live viewer for the loop

### D202 — The viewer is a separate script that reads the report and the transcript

**Short:** The owner chose it, 2026-12-29: `skills/brainstorming/watch_loop.py` reads
the loop's report file and the worker's transcript file, and writes nothing. It can
start before, during or after a run; closing it does not touch the loop; a bug in it
cannot stop a run. Its cost is 0 tokens per use and per session. It depends on the
transcript format, which Claude Code can change: an unknown line is skipped, and a
viewer that understands nothing says so (D207). Rejected: a `--verbose` option of
`auto_loop.py` (it cannot join a running run, a bug in it can break a run, and the
loop's file of about 21,000 tokens grows for every later session that works on it);
an activity file that the loop writes for a small viewer (two pieces to build and
test, the loop's code grows, one more file per run). Superseded in part by D222:
with `--watch` the loop shows the viewer itself, inside its own process; the separate
script stays.

### D203 — One detail level, no quiet mode

**Short:** Decided by the model, confirmed by the owner, 2026-12-29: the viewer has
one detail level. Measured on three build sessions of GTB: 15 to 20 tool calls and 3
to 8 worker texts per session, so about 30 to 50 lines in 20 minutes. Rejected: a quiet
mode (it would hide almost nothing); a replay of a whole ended run (the report file is
the history).

### D204 — A helper is one tool line

**Short:** Decided by the model, confirmed by the owner, 2026-12-29: a call of the
tool `Agent` prints as a normal tool line, and the status line says `still running`
while it works. The helper's own tool calls are not shown. Rejected: following the
helper's own file under `<session id>/subagents/` (more code, and none of the three
measured builds used a helper); a `Helper finished` line (the review: a helper that
runs in the background returns at once, so the line could be false).

### D205 — The loop writes its process id into the report

**Short:** Decided by the model, confirmed by the owner, 2026-12-29: `auto_loop.py`
writes `Process id: <N>.` as the last of its start lines, into the report only, not on
the console. The viewer needs it to see that the loop died. It is the loop's only
change. A report without the sentence gets no process check. Accepted limit: Windows
can give the id to another Python program, and then the viewer never says that the
process is gone. Rejected: the process id as an argument of the viewer (the owner
would look it up by hand); a search for the process by its command line (slow, and
unclear with two runs); no process check (a dead loop would look like a long command).

### D206 — Three levels, and colours on top

**Short:** The owner asked for it, 2026-12-29: sessions and the actions inside them
are easy to tell apart, by hierarchy first and colour on top. The output has three
levels: the run; a session, with a header line and a bar before each of its lines;
inside it, report sentences at the bar, the worker's text moved in by 2, tool calls by
4. A session's header, bar and status line take cyan, magenta and blue in turn. A tool
is coloured by its kind: looking is grey, running is bold white, changing files is
orange, `Skill` and `Agent` are violet. Red, green and yellow belong to the marks
alone: `FAILED`, `COMMIT`, and the warnings with `WAITS FOR YOU`. The model chose the
exact colours; the table stands in `loop-viewer.md`, "The colours". Without colours
the levels and the marks' words stay. Rejected: a colour per session only (actions
would all look alike); colour without levels (nothing left in a file or an old
console).

### D207 — The review of the viewer: REVISE, all points built in

**Short:** The owner accepted the proposed verdict, 2026-12-29. The Skeptic raised 8
objections; all are built into `loop-viewer.md`, two in part. (1) A blind viewer says
so: no transcript after 60 seconds, or 20 lines of which none counts. (2) The
transcript is read before the report, and once more when a session ends; open calls
are dropped then; accepted limit: after a start in the middle of a session, its
progress sentences stand above its tool calls. (3) The normal end is read from the
report alone; the death needs two "not there" checks in a row, and a failed check is
"unknown"; accepted limit: a reused process id. (4) A report sentence is complete at
the next line with a time, or after one quiet read. (5) The session's time comes from
the transcript's first timestamp, the quiet time from real timestamps, and the item is
shown as `likely:`. (6) Report marks match at the start of a sentence; `COMMIT` needs
git's `[branch hash]` line; a failed commit is `FAILED` only; both forms of a tool
result are named. (7) The viewer turns on the console's ANSI codes itself, and works
as for a file when that fails; the status line is one column short of the width. (8)
The proof calls the viewer's functions on real files; `Helper finished` is removed
(D204). The User Advocate added: `RUN ENDED` names the date and time of the run. The
Constraint Guardian had no objection.

## The blind rule of the viewer takes 75 lines (2026-12-29, auto design)

### D208 — The viewer says that it is blind after 75 lines, not 20

**Short:** Decided by the model (review fact:decisions): the viewer prints "The viewer
understands no line of the transcript" when the first 75 whole lines of a session's
transcript file are there and none of them counted. The count runs from the start of
the file, over all reads; one line that counts ends the rule for that transcript. It
changes point 1 of D207, which said 20. 75 is twice the largest measured start (37
lines, 638 loop sessions), rounded up. Cost: after a real format change the warning
comes near the middle of a usual session (median 157 lines, 833 transcripts), and the
16% of sessions with fewer than 75 lines never warn. Accepted limit: a start that
grows past 75 lines brings the false alarm back; then the number is raised. Rejected:
a time rule, 20 lines and still none counted 60 seconds later (the model's first
thinking block can pass any fixed time; the tests would need a clock); 100 lines (25%
of the transcripts are shorter); counting only lines of the types `assistant` and
`user` (a format change may rename the type); no warning (a format change would look
like a quiet session).

## The loop lock (2026-12-29)

### D209 — A hook guards the lock, not a rule

**Short:** The owner asked for the cheapest way, 2026-12-29: a `PreToolUse` hook checks
the lock; the model never watches it. 0 tokens without a loop, about 50 per refused
call (estimate). Rejected: a `CLAUDE.md` rule "check the lock before you write" (about
60 tokens in every session, one call per check, and a model can forget it); a warning
at session start (not needed: the first refused call says it); an override word (a
model could use it by itself).

### D210 — The hook blocks the file tools and git, not the whole shell

**Short:** The owner chose option B, 2026-12-29: during a loop the hook refuses `Edit`,
`Write`, `NotebookEdit` inside the project, and git commands that change the repo.
Tests, scripts and reading pass. Rejected: file tools only (a manual commit could mix
with the loop's commit); file tools and all shell commands (the session could only
read, and run no test).

### D211 — The lock is a file the loop touches every 10 seconds

**Short:** The owner's idea, 2026-12-29: `auto_loop.py` touches
`<project>/.git/auto-loop.lock` every 10 seconds from a thread; a lock older than 30
seconds means nothing, so Ctrl+C and a kill free the project. A normal end deletes the
file. The loop's own sessions carry `AUTO_LOOP_WORKER=1` and pass. Rejected: a lock
with the process id and a process check (`tasklist` on every call is slow, and Windows
can reuse an id, D205); a lock under `~/.claude` named by a hash of the path (more code
than a file inside `.git`).

### D212 — The hook has a shell step and a Python step

**Short:** Decided by the model, confirmed by the owner, 2026-12-29: measured on his
machine, `python` through the pyenv shim starts in about 1.0 s, a shell check in 0.07 s.
So `loop_lock.sh` only looks whether the lock file exists, and `loop_lock.py` runs only
then. A manual session pays about 0.1 s per write or shell call. Rejected: one Python
script (1 second on every call of every manual session); a Node script (the repo needs
only Python); the real `python.exe` by its full path (different on every machine).

### D213 — The review of the loop lock: REVISE

**Short:** The owner accepted the proposed verdict, 2026-12-29. The Skeptic raised 8
objections. Built in: (1) the shell step uses no `stat` and no `date`; Python checks
the age and deletes a stale lock. (3) Loop and hook find the project by the same walk
up; a `.git` that is a file gives no lock and a report sentence. (5) A touch creates a
missing lock, so a second loop is covered again within 10 seconds. (6) The thread
catches an `OSError` and goes on. (7) The git rule is turned around: eight reading
subcommands pass, every other is refused, and `git` counts only at a command's place.
(8) The start of a `.sh` hook on Windows is checked first, with `--settings` and a temp
file; the README shows the install lines. Rejected, and written down as accepted
limits: (2) a session of another project can write into the loop's project (a fix
would start Python on every call); (4) a manual edit that is half done when the loop
starts; (7, part) scripts that commit, aliases and `gh`, by D210; (8, part) file tools
of an MCP server. The hook still passes when Python is missing. The Constraint Guardian
had no objection; the User Advocate noted that an unusual reading command is refused
during a loop.

## What the workflow takes from `agent-skills` (2026-12-29)

**Understanding.** The owner asked for a comparison with `addyosmani/agent-skills` and
for the best ideas to take. The library already holds 25 of its 26 skills, so the
question was which ideas enter the core: the two skills, `CLAUDE.md` and the loop. The
one gap found: nothing looks at built code a second time; a build's only proof is tests
that the same agent wrote. Two ideas for the gap were designed, a guard for weaker
tests and a measurement for a red-first rule. Token cost comes first: no new text in a
session without a measured gain. Not a goal: a code review by helpers, any change to
the skills now. Design and numbers: `agent-skills-ideas.md`.

**Assumptions.** Only ideas are taken, no text and no code, so the README needs no new
credit line. The measurement runs on two Python projects, this repo and
`outer_audit_tool`. Its script is kept in `docs/epics/` and has no test file.
`PLAN.md` gets a short phase 16, so the item has a phase.

### D214 — Nothing of `agent-skills` is copied into the core

**Short:** Found 2026-12-29: `~/.claude/skills-archive/` holds 25 of the repo's 26
skills under the same names, and `/find-skill` reaches them. The owner took none of
the other ideas into the core. Rejected: the session-start text `using-agent-skills`
(about 2,700 tokens in every session; their own hook file says not to use it on Claude
Code); tables of excuses and checklists in the two skills (about 600 tokens per skill
in every session, estimate, no measured gain); `SPEC.md` and the `tasks/` files (the
same job as the epics, `PLAN.md` and `## Now`); a code review by new helpers after each
build (15,000 to 30,000 tokens per helper before it reads anything, and `/ship` starts
three; Claude Code's own `/code-review` can be run by hand); the Skeptic on another
model (reopens D152 to D156, costly to test).

### D215 — No guard for weaker tests now

**Short:** The owner chose this after the review, 2026-12-29: `build_guard.py` and its
call in the loop are not built. Measured on 646 commits of his 11 projects that touch
test files: 31 have a test file with fewer checks; about 27 of them are planned by
their title and the names of the removed tests, about 4 are unclear, none is a proven
weakening. Rejected: the guard with a report sentence and a `## Discovered` entry for
triage, the owner's first choice (five sessions to build, a triage cost with no upper
limit, the loop's first write to a project file); the guard with a report sentence
only (three sessions, and a warning that is planned 27 times in 31); a guard that
blocks (about 1 build in 21 would stop for a planned change). A real case of a
weakened test reopens this; `agent-skills-ideas.md`, Part 2.

### D216 — The red-first rule waits for a measurement

**Short:** The owner chose this, 2026-12-29: the build skill gets no rule "a new test
must fail before the code makes it pass" now. A script first runs the new tests of 30
past commits of two projects on the code from before each commit and counts the tests
that pass anyway; then the owner decides. Rejected: the rule now (about 40 tokens in
every build session and one more test run per item, with no measured gain); no
measurement (the question stays open, and one session can answer it).

### D217 — The review of the guard and the measurement: REVISE

**Short:** The owner chose option 1 of the proposed verdict, 2026-12-29. The Skeptic
raised 10 objections. The strongest, "the guard rests on zero proven cases", was
confirmed by a list of the 31 commits and is the reason for D215. Built into the
measurement: renamed tests are left out, the script is committed, and the time limit
is per commit (9, 10). Written down as accepted limits: tests that cannot load look
red, no Godot project, today's interpreter runs old tests (9, 10). Rejected: weak
tests left uncommitted escape a guard (the loop fails such a session); the manual text
costs tokens (no session loads the manual). The objections 1, 3, 4, 5, 6 and 8 were
accepted and fall away with the guard. The table: `agent-skills-ideas.md`, "The
review".

## 2026-12-29 — Auto design: done phases in `PLAN.md` shrink by a script

### D218 — A done phase keeps its heading and its links only

**Short:** Decided by the model (review fact:decisions): in `PLAN.md`, a phase whose
heading ends with `· done` or `· done <date>` keeps its heading and a list of its
`[text](target)` links, one per line. Its goal sentence, outcome text and "Done when"
paragraph leave; an open phase stays whole. About 85 lines and 1,000 tokens (estimate).
This changes D199 in what stays. Rejected: a limit above 150 lines (every build session
reads the file whole); a file for done phases (one more file, D199); keeping the goal
sentence (about 125 lines, over 150 again after a few phases); all links on one wrapped
line (needs wrap rules).

### D219 — `move_done.py` cuts done phases through a new `cut_plan.py`

**Short:** Decided by the model (review fact:decisions): a new script
`skills/autonomous-development/cut_plan.py`, called by `move_done.py` after a move,
does the cut of D218 when a build session closes an item, at 0 model tokens. It cuts a
phase only when the committed `PLAN.md` holds every line it removes, so git keeps the
text; with no git repo it cuts nothing. A done phase with no link stays. It prints one
line, and one more while the file has 150 lines or more. One sentence of the build
skill names the cut, about 8 tokens. Rejected: a rule that the model shortens done
phases by hand (D199 was one, and was not applied); a cut inside `cut_log.py` (that
file is about the decision log); a cut at every session start (costs a call each time).

## 2026-12-29 — Jev 1.16

Epic: [auto-triage](auto-triage.md), "The switch to Jev 1.16". Phase 3.

### D220 — Jev 1.16 in both modes, same lines, pinned version

**Short:** The owner chose this, 2026-12-29: `judge.py` asks `typesafe/jev-1.16` in the
triage and in the design mode; every line stays. Both live checks passed on 1.16 at
today's lines, but the triage passed 5 light cases of 7, where 1.14 passed 7: more
light fixes may stop for the owner. Rejected: stay on 1.14 (nothing gained, and 1.14
has no support promise); 1.16 with moved lines, so the two light cases pass again (a
looser line weakens the guard, and one run is too little data to tune on). Numbers:
`auto-triage.md`, "Measured 2026-12-29".

## 2026-12-29 — Auto triage: the worker variable in the lock test (phase 15)

### D221 — The lock test clears `AUTO_LOOP_WORKER` for itself

**Short:** Decided by the model: `test_lock_e_every_worker_environment_names_the_worker`
runs with `AUTO_LOOP_WORKER` removed from its own environment, and keeps both checks.
Rejected: drop the last check (it proves that the loop does not mark its own process);
skip the test inside the loop (build sessions would then never run it).

## 2026-12-29 — The loop shows the viewer itself: `--watch`

Epic: [loop-viewer](loop-viewer.md), "Inside the loop: `--watch`". Phase 14.

### D222 — `--watch`: the viewer runs inside the loop's process

**Short:** The owner chose it, 2026-12-29: with `--watch` the loop loads `watch_loop.py`
and calls its `Viewer` itself, once a second and at each sentence; it has no thread and
no process of its own. Every call is guarded: on an error the loop drops the viewer,
says so and prints plain lines. It supersedes one part of D202; the separate script
stays. Accepted: the guard catches an error, not a hang. Rejected: the viewer as a child
process in the same terminal (its status line is drawn on the row where the owner types
an `--ask` answer, a dead viewer leaves a silent terminal, Ctrl+C reaches both); the
loop's own stream as the viewer's source (a second reader in the viewer, the same
screen); the option on by default (the owner asked for an option).

### D223 — The name `--watch` / `-w`, and how the loop calls the viewer

**Short:** Decided by the model, confirmed by the owner, 2026-12-29: the option is
`--watch`, short `-w`. The viewer follows the one report file that the loop gives it;
`say` prints nothing itself and lets the viewer show the sentence at once; the tick
runs where the loop checks Ctrl+X; the status line is cleared before an `--ask`
answer and at every end of the run; no process check and no `RUN ENDED`. Cost: 0
tokens per use and per session; `auto_loop.py` grows by about 60 lines, about 900
tokens (an estimate). Rejected: `--verbose` / `-v` (it promises more log lines, and
the screen is another one); `--live` / `-l` (it does not name the viewer).

### D224 — The review of `--watch`: REVISE, the accepted points are built in

**Short:** The owner accepted the proposed verdict, 2026-12-29. The Skeptic raised 8
objections; the review cost about 34,000 tokens, one helper. Built into
`loop-viewer.md`: (1) a report write that fails in the middle of a run drops the
viewer, so the screen never stands still without a word; (2) the status line is
cleared at every end, after an error too; (3) at a failure the failed sentence stands
above the warning, and may print twice; (4) after a failure the console keeps UTF-8
and its ANSI mode, and the design says so; (5) the start order is written down: the
report file, the viewer, then the first sentence; (6) the size estimate is 60 lines,
not 35, and three tests are added. Accepted as limits: a text selection in the classic
Windows console holds the loop until it ends, since the loop now writes every second;
the status line stands still between sessions; `--w` alone is no longer clear.
Rejected: other console output garbles the screen (the run prints only in `say`, a
session's errors go to a pipe, the `--ask` reader prints no prompt); the viewer draws
while the owner types (`read_answer` calls no tick); the viewer swallows Ctrl+C (no
code of `Viewer` catches it); a broken console stops the run (the same holds without
the option); the search for a missing transcript is slow (one folder level).

## 2026-12-29 — The README gets a GitHub look and a logo

Epic: [readme-style](readme-style.md). Phase 1.

**Understanding.** The README gets the usual visual signs of a GitHub project, and the
project gets a logo. It is for a visitor of the GitHub page. The sections, their order
and their words stay. No skill, rule or shipped script changes. Done when the checks of
the epic pass. Not included: moving text to `docs/`, emoji in headings, a GIF, a CI
setup.

**Assumptions.** The logo is 160 px wide in the README. The `---` lines between
sections go away. The contents list and all `##` headings stay. The "Keywords" block
moves to the end. One `## Now` item, no `PLAN.md` line. Tokens per session: 0, since no
session loads the README.

### D225 — Light polish of the README, and a logo made by the model

**Short:** The owner chose it, 2026-12-29: a centered title block with a logo and four
static badges, GitHub alert boxes at four places, folding blocks for three optional
parts, fresh numbers in "About this project". The logo is a hand-written SVG: a ring of
two arcs that do not touch (decide and build) and a dot in one gap (the agent waits for
the owner). The owner does not approve the picture and asked the model to confirm the
design after the review. Rejected: a short landing page with the long parts moved to
`docs/` (more files to keep in sync, readers must click for details); emoji headings
and a banner or GIF (the anchors change, the owner must make or approve pictures); a
"tests passing" badge (no CI proves it).

### D226 — The review of the README design: REVISE, the accepted points are built in

**Short:** Decided by the model on the owner's word ("review it and auto confirm
after"), 2026-12-29. The Skeptic raised 8 objections; the review cost about 19,000
tokens, one helper. Built into `readme-style.md`: (1) the logo's geometry and colors
are fixed in the epic, as dashed circles, so no arc flag can break the picture, and the
build looks at it when a browser tool is at hand; (2) the arcs differ in length and the
dot in shape, so the picture does not rest on color; (3) the 32 px icon use is dropped;
(4) an alert stands only as a block of its own, and the four smallest rewordings are
named; (5) the title block is plain HTML and quotes the present pitch; (6) no folded
part holds a heading, each summary line is given, the link check is a throw-away
script; (7) each count has its command, and the numbers carry "as of December 2026";
(8) each badge has its text, color and link, "tested on: Windows" replaces "Windows",
only bare `---` lines outside code blocks go, and "Keywords" stands last. Accepted as a
limit: nobody sees the alerts and folding blocks drawn before the push. Rejected: the
numbers are stale the next day (the section held dated counts before); the "Keywords"
move breaks "the order stays" (the owner confirmed the move).

## 2026-12-29 — The macOS/Linux warning in the README names its systems

Epic: [readme-style](readme-style.md), "Change: the macOS/Linux warning names its
systems". Phase 1. An auto design session; no owner in it.

**Understanding.** The warning box above the folded macOS/Linux steps did not name
macOS or Linux. A Windows reader could take "the first command" for `link.ps1`. The box
gets a label and a clearer pointer. It is for a visitor who installs the workflow. Only
`README.md` changes. Done when the check of the epic section passes. Not included:
moving the box, a word about Windows, a test for the README.

**Assumptions.** A warning seen before the block is opened is worth more than one next
to the command. The label "macOS or Linux:" is enough for a Windows reader to skip the
box. GitHub draws bold text in an alert. Tokens per session: 0, since no session loads
the README.

### D227 — The macOS/Linux warning gets a label and says "the manual commands below"

**Short:** Decided by the model (review fact:decisions): the alert stays above the
folding block and reads "**macOS or Linux:** the first of the manual commands below
overwrites your global `~/.claude/CLAUDE.md`. Back it up first." This replaces the
wording of D226, point 4, for this one alert. Rejected: the alert inside the folding
block (GitHub may not draw it there, nobody sees the page before the push, a folded
warning is easy to miss); a sentence that calls `link.ps1` safe on Windows (false for a
file that holds one `@` import line, which `link.ps1` replaces); no change (a Windows
reader fears `link.ps1` or backs up for nothing).

The review: one Skeptic helper at high effort, 6 objections, verdict REVISE, all built
in before this decision. Accepted: (1) the Windows sentence was false for a file with
one import line; (2) "real rules text" was not defined; (3) the label sent Windows
readers away from their own sentence; (4) "On Windows" named the system, not the
script — these four removed the sentence. Accepted in part: (5) "the block below" was
vague, so the text says "the first of the manual commands below" and the check looks
at the first command; (6) the claim about `link.ps1` stands in one place again and the
check covers the alert's place. Rejected: the reader cannot see the command while the
block is folded (the summary line and the comment at the command cover it); a lasting
guard for the README's text (no test harness for the README).
