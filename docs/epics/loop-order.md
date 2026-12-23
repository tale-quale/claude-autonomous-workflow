# The loop's order

Status: confirmed by the owner, 2026-11-01.

This file changes parts of [auto-loop](auto-loop.md) and
[auto-loop-unattended](auto-loop-unattended.md): the step choice, the stop rules and the
blocked items. Decisions: D139–D143 in [decision-log](decision-log.md). D180, confirmed
2026-12-22, changes how an item leaves the blocked set; D182 is its review.

## Why

The owner saw runs spend their tokens on small things, with no visible progress, and
asked for a priority system that puts the core of a phase first. The measurements below
showed another picture, and he chose to keep findings first (D139). Four things change:

1. The loop never designs a phase (D140).
2. A build that waits blocks only what it could not do (D141).
3. Stuck work goes first among designs (D142).
4. A finding from a design session goes to the end of the run (D143).

Side work stays about the same size. This design does not try to cut it.

## The step choice

Replaces "The step choice" of [auto-loop-unattended](auto-loop-unattended.md). The first
line that holds, from `TODO.md` as it is on disk:

1. `## Discovered` holds an entry without `[owner]` that is not held: **triage**.
2. `## Now` holds an open item that is not blocked and has no `[phase 999]` mark:
   **build**.
3. An entry with `[owner]`, without `[draft]`, that is not held and that this run has
   not skipped: **design** that entry. An entry that an open item waits for goes first,
   then the earliest phase, then the order in the file.
4. A held entry is left: lines 1 and 3 again, with the held entries counted.
5. `## Discovered` holds any entry: the run ends. Only entries that wait for the owner
   are left.
6. `## Now` holds open items: the run ends. Only work that waits for the owner is left.
7. Nothing of these: the run ends. Nothing is left to do.

Lines 5–7 cost no session. Each prints one more line: `The loop starts no new plan work:
that needs your /brainstorming.`

The stop rule "A phase session ran" goes. The other stop rules stay, with "lines 5–7" in
place of "lines 4–6".

## The loop never designs a phase (D140)

Only the owner shapes a phase, by hand in `/brainstorming`, and he reads it there. So
the loop has no phase session. It builds what is planned and handles what it finds.
When that runs out, the run ends and says so.

- circle-draw has "Math mode world 1" in `PLAN.md` and no `## Now` item for it. The loop
  does not start it. The owner does, in `/brainstorming`.
- What leaves `auto_loop.py`: the `phase` step, its time limit and effort, `PHASE_WORDS`,
  its report lines, the "A phase draft" line and `draft_files()`.
- What leaves `judge.py`: the `phase` key, `find_phase`, `ABOUT_PHASE` and `review
  phase`. A design object must hold `entry`. `design_cases.json` holds no phase case, so
  `MIN_REVIEW` and `MIN_PLAIN` stay.
- What leaves `auto-design.md`: "No entry: take the next phase", the rule for it, the
  `phase` line of the check, and `AUTO DESIGN nothing`.
- An entry's draft stays as it is: `[draft]` and its epic file.

## Blocked items (D141)

Replaces "Blocked items" of [auto-loop-unattended](auto-loop-unattended.md).

Since D118 a build tries one item, so its wait says nothing about the other items. Two
faults follow from the old rule:

- Every open item is blocked. circle-draw, run of 2026-10-30: session 4 waited on Living
  pictures 2, and the design of a finding (1.24 million units) then ran ahead of Living
  pictures 3.
- Any new item clears the whole set, so the next build reads the same waiting items and
  stops. circle-draw, run of 2026-11-01: sessions 7, 11 and 14.

The new rule. When a build's reply ends with `AWAITING USER DECISION`:

- The open items whose text this build changed join the blocked set. The skill tells a
  build to write in the item that it waits, so this finds the item it stopped on.
- If it changed no open item, every open item joins. Such a build read them all and
  found nothing to do.
- The entries this build added are its hand-over, as before.

A blocked item leaves the set in three ways. Its title changes: the set holds the titles
of the items, so a new title no longer matches (D180, below; before D180 the set held
full texts, and any new text freed the item). Or a design decides a hand-over entry
(`decided`, not `parked` or `draft`): the whole set empties, as before. Or a design
decides an entry that the item names: that item leaves (D182; rule 4 below). A new item
is free at once. The set lives for one run, as before (D114).

An item that starts with `[phase 999]`, with or without `**` in front, never starts a
build. It is still an open item, so line 6 counts it. The owner's convention in both
game projects: phase 999 waits until he says so (circle-draw D27).

The script does not read the words "waits for" in an item. A game item can say "the hand
waits for a tap", and a core item skipped by mistake costs far more than an idle build.

### A new text no longer frees a blocked item (D180)

Confirmed by the owner, 2026-12-22. Reviewed the same day (D182); the text below holds
the changes of the review.

**Why.** A design session often edits a waiting item: it adds its new decision to the
item. Under D141 the item then had a new text and left the set. A build started, found
the item still waiting, asked the old question and stopped after about a minute. Such a
start costs about 68,000 units (`waits-list.md`, "The cache, measured").

**Measured 2026-12-22.** A read-only replay of 16 runs of November and December 2026:
14 reports of outer_audit_tool and 2 of circle-draw. For each session the replay took
`TODO.md` at the last commit before the session's first log line and before its last
one, and ran the blocked set with the loop's own functions. 30 more reports of these
projects, of nono-grid and of walkbing had no session IDs or no logs, and were skipped.
The script was a throwaway and is not kept.

The replay sorts a build by titles, as D180 does. A build started "only by a changed
text" when every free item had a title that an earlier wait of the run had blocked.
These are the builds that the rule of D180 does not start. The numbers say what happened
in these runs. They are not a re-run under the new rule: with fewer builds, the later
sessions of a run would differ.

The sample is narrow. 14 of the 16 runs are one project, and 6 of the 11 idle builds
below are one run. No run of nono-grid is in it, and the case of D142 comes from
nono-grid.

The 16 runs hold 64 waiting builds and 123 builds that closed an item. Why each waiting
build started:

| Why the build started | Waiting builds | Builds that closed an item |
| --- | --- | --- |
| The first wait of the run | 13 | — |
| An older item that no build had tried yet | 17 | not counted |
| Only a new item (13 by a design, 3 by a triage) | 16 | 73 |
| The set was emptied by a decided hand-over (D166) | 7 | not counted |
| Only a changed text of a blocked item (8 by a design, 2 by a triage, 1 by a build) | 11 | 2 |

So of the 13 builds that a changed text started and that waited or closed an item, 11
found nothing to do: about 750,000 units, an estimate. Of the 89 such builds that a new
item started, 73 closed an item: that rule stays. In the run
`outer_audit_tool-20261222-1728`, 6 of the 11 builds that repeated a question started
only by a changed text (sessions 20, 23, 26, 39, 45, 61), 4 by a new
item (28, 47, 49, 53) and 1 by an emptied set (32).

**The rule.**

1. The blocked set holds titles, not full texts. The title is the item's key, as the
   script already works it out: the bold text at the start of the first line, or else
   the first sentence, cut at 120 characters.
2. What a waiting build blocks does not change: the open items whose text it changed,
   or every open item if it changed none. The loop stores their titles.
3. An open item is free when its title is not in the set. So an edit that keeps the
   title keeps the item blocked. A new item with the title of a blocked item would be
   blocked too. Measured 2026-12-22: no version of `TODO.md` since 2026-11-01 held two
   open items with one title, in 552 versions of 5 projects.
4. A decided design frees the items that name its entry (D182). When a design session
   ends as `decided`, the open items whose text held the first 4 words of its entry
   before the session leave the set. This is the match of D142. It reads only the text,
   so it works for an entry of an earlier run. `parked` and a draft free nothing. An
   entry of this run's hand-over still empties the whole set (D166).
5. So four things still start a build: a new item, an item with a new title, a decided
   hand-over, and a decided design for the items that name its entry.
6. `[phase 999]`, the hand-over list, `--ask` and the step choice's order stay as they
   are.

**Edge cases.** The first three keep an item blocked that could go on. No question is
lost. The run can then end with `only work that waits for you is left` though that item
is free, and the next run builds it. A later build of the same run can still take the
item: a build chooses its item itself, and the set only decides whether a build starts.

- **An edit really frees the item.** A design or a triage rewrites the item so that it
  no longer needs the owner and keeps the title, and the item does not name a decided
  entry. In the 16 runs a changed text started 2 useful builds of 13.
- **An `--ask` answer.** A later build gets an answer and replaces the waiting note in
  another item with the new ID (D148, rule 5). If an earlier wait of the run blocked
  that item, it stays blocked, and the run can end right after the owner's answer. Not
  counted in the replay.
- **Two items with one title** are blocked together (rule 3: not seen in 552 versions).
- **An entry's first 4 words stand in an item by accident** (rule 4): the item leaves
  the set, and one idle build can start.
- **A design rewrites the first sentence** of a waiting item: the title is new, and an
  idle build starts as before D180. Not counted.

**Rule 4 and the replay.** The first design dropped rule 4: in the replay it would have
started none of the 13 builds. The review brought it back (D182). The replay holds no
run of nono-grid, where the case of D142 comes from: an item waits for an entry of an
earlier run, the design of that entry goes first, and its decision must let the item go
on in the same run. In the replay the rule starts none of the 11 idle builds, so it
costs nothing there.

**Testing.** In `skills/brainstorming/test_auto_loop.py`, with the stand-in for
`claude`:

1. A build waits and changes nothing. A design session then changes the text of an open
   item, keeps its title and adds no item: no build starts. This replaces "A changed
   text frees that item alone" (test 34).
2. The same, but the design changes the item's title: the next step is a build.
3. A build waits and changes one item. A later session changes that item's text again
   and keeps its title: that item stays blocked, and the other items are free.
4. A build waits and changes nothing. An open item holds the first 4 words of an
   `[owner]` entry that no build of this run added. A design decides that entry, changes
   the item's text and keeps its title: the next step is a build. When the design parks
   the entry, no build starts.
5. The other tests "For D141–D143" still pass: a new item is free, and a decided
   hand-over empties the set.

**Cost.** No tokens: only the script changes, and no session gets new text. Expected
gain: about 6 fewer idle builds in a run like `outer_audit_tool-20261222-1728`, about
410,000 units, an estimate.

## Stuck work first (D142)

An entry counts as waited for when the text of an open item holds its first 4 words,
without its marks. The skill tells a build to name the entry in the item, and the real
items quote it: `*waits for the `## Discovered` entry "[phase 4b] [owner] The study's`.
This reads only the text, so it works across runs.

The case: nono-grid, run of 2026-10-26. The Klein grid pilot waited for a `[phase 4b]`
entry from session 8 on. Two `[phase 3]` designs and their builds ran first, and the
pilot's design came in session 16.

## A design's finding goes last (D143)

After a design session, the entries it added are held for the rest of the run. They
start no triage and get no design while anything else can run. Then line 4 gives them
their turn, and the run goes on: a held entry is never a reason to stop. The owner runs
the loop overnight, so nothing here waits for the next run.

What it gives: a chain cannot go ahead of open items or other designs. The case:
circle-draw, run of 2026-11-01, where D41 found the entry for D42, D42 the one for D43,
and D43 the next. A triage that runs for another entry may still take a held entry; that
is cheap, and no rule stops it. The set lives for one run.

## What stays

Triage first, then build, then designs (D114). Earliest phase first among builds, in
`autonomous-development`. A design that spends money, reaches outside the project or
loses data waits as a draft. Blocked items and held entries live for one run, in no
file.

## Cost

- No new text in any session. `auto-design.md` gets shorter, so design sessions get a
  little smaller.
- The script's rules use no model tokens.
- A build that waits on one item leaves the others free. When none of them can go on,
  the next build is idle and blocks them all: about 40,000–160,000 units, once.
- Of the 15 idle builds measured, about 9 would not have run (an estimate, from reading
  the runs). The first build of a run can still be idle.

## Edge cases

- A build changes an item and closes another: the changed item joins the set.
- An item says "Waits for the item above", and the item above closes in this run: the
  waiting item goes on unless a build blocked it. At worst it starts in the next run.
- Two entries are waited for: the earlier phase goes first.
- An entry's first 4 words match an item by accident: it is only designed earlier.
- Only `[draft]` entries and held `[draft]` entries are left: line 5.
- The session cap stops a run: the `next:` line names the step, as before.

## Testing

Unit tests only, with a stand-in for `claude`. No headless test.

For D140:

1. The step choice never gives `phase`. With nothing left it ends the run.
2. A draft entry alone ends the run with line 5, and no session.
3. Each of lines 5–7 prints the line about `/brainstorming`.
4. `judge.py` refuses a design object with `phase`.

For D141–D143:

1. A build that waits and changed one item blocks only that item; the next step is a
   build.
2. A build that waits and changed nothing blocks every open item.
3. A new item does not clear the set: the blocked items stay blocked.
4. A changed text frees that item alone. Replaced by D180: a changed text with the same
   title keeps the item blocked ("Testing" of D180 above).
5. A decided hand-over entry empties the set.
6. `[phase 999]` items start no build, with and without `**`, and line 6 counts them.
7. An entry that an open item quotes goes ahead of an earlier phase.
8. An entry that a design adds gets no triage and no design while an open item or
   another entry can run.
9. When nothing else can run, a held entry gets its triage or design, and the run goes
   on.
10. An entry that a build adds is not held.

Two cases hold real text, read-only replays of 2026-11-01:

- circle-draw: two `[phase 999]` items, an empty queue: the run ends with line 6 and no
  session. Today it runs an idle build first.
- nono-grid: 22 open items, one `[owner]` entry: a build.

## Measured 2026-11-01

From the session logs, with the weights of [cheaper-sessions](cheaper-sessions.md) and
with helpers counted. The sorting is the model's own: core is a line of `PLAN.md`,
blocker a design or triage that a core item waits for, side work born from a finding,
idle a build that found only waiting items. circle-draw's first report holds no session
ids, so its 5 sessions are not counted; nono-grid's sessions are matched to their logs
by time, from 2026-10-26 on.

| Project | Units | Core | Blocker | Side | Idle |
|---|---|---|---|---|---|
| circle-draw, 55 sessions | 22.1 million | 51% | 4% | 42% | 4% |
| circle-draw, run of 2026-11-01 | 5.0 million | 0% | 0% | 90% | 10% |
| nono-grid, 78 sessions | 35.8 million | 49% | 9% | 40% | 2% |
| nono-grid, run of 2026-10-26 | 17.5 million | 32% | 12% | 53% | 3% |

- Side work splits into design, build and triage: 27%, 10% and 5% in circle-draw; 12%,
  22% and 6% in nono-grid.
- 23% of all tokens were side work ahead of a later core session of the same run (15%
  and 28%). 20% came after the run's last core session (31% and 14%). A new order could
  move only the first part, and only to later.
- The last 17 real runs ended by a failure (7), by Ctrl+C (5) or with only waiting work
  left (5). No plan limit stopped a run. The weekly use reached 83% about 5 days after
  its reset.
- One chain each: nono-grid's test that failed at random took 8 sessions and 4.0 million
  units, the Klein grid pilot's build 2.4 million; circle-draw's chain from D42 to the
  draft took 6 sessions and 2.7 million.
- Idle builds: 15 sessions, 1.4 million units, 2.4%.

## Not built: core first (D139)

The design the owner did not choose, kept for the day a plan limit starts to stop runs.
Three levels: `blocker`, `core` from a line of `PLAN.md`, and `side` for every other
finding. A script sorts the marks, so only their writers judge. Side work runs in one
pass at the end of each phase.

A Jev alarm would raise a serious finding. One call per finding, about $0.00005, no
Claude tokens; 209 calls cost about one cent. The right answers were fixed before any
score was seen. The findings came from circle-draw, nono-grid and MeshBowl, 61 real and
17 made up. AntiKremlin's findings were left out, so none of its text was sent.

| Question | Result at a line of 0.5 |
|---|---|
| `harm`: if `entry` stays, real users or the owner are harmed once the product ships: a crash, lost data, lost money, or a breach of a law, a licence or store rules | 4 of 6 made-up serious bugs, all at 0.71 or more; missed a 20-second freeze (0.27) and a result screen that never shows (0.34); 1 false alarm in 43 side findings; licence findings 0.54–0.55, consent findings 0.66–0.89 |
| `redo`: if `entry` is settled only after the next steps of `plan_now` are built, some of them must be built again | 6 of 12 cases, 0 false alarms in 39; none of the 8 real cases passes `harm` |
| `grows`: each step built makes `entry` more work to settle | 3 of 12 cases |
| `stops`: `plan_now` cannot be finished until `entry` is settled | 4 of the 5 stuck cases, but 4 false alarms in MeshBowl's 21 findings |
| `first`: a sensible owner wants `entry` settled before the next step | useless: 33 of 40 at 0.5 or more |

None of the 61 real findings was a crash or lost data. In the first 40 findings the
`harm` question named players and saves; from then on users and data. The lines came
from these small sets and would need more cases.
