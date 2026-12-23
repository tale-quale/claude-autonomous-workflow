# What waits for the owner: a short list, and answers during the run

Decisions: D144 (the list), D145 (`--ask`), D148 (an answer to a hand-over), D149 (its
review), D178 (a build that the run answered leaves the list), D179 (its review), D181
(only the latest build that found nothing to do is listed), D182 (its review).
Phase 7.
Confirmed by the owner, 2026-11-01; D148 on 2026-11-06; D178, D179, D181 and D182 on
2026-12-22.

## Why

The owner wants every session that waits for an answer, with its ID, without scrolling
up. Each waiting build prints its whole reply at the end of the run, above "What the run
did". In the reports these replies take about 110 of 299 lines
(`nono-grid-20261030-2133.txt`) and about 95 of 336 lines
(`circle-draw-20261101-0325.txt`).

The same question asked by several builds came from the old order. Those reports are
older than D141, which stops the idle builds in a run. An item that waits and is not
`[phase 999]` is still asked once per run; this design does not change that (D114, D141).

## What the owner sees

The last lines of every run, below the line that says where the report is saved:

```
Waits for you:
- Session 4: Do you approve the crosses, ticks and glow?
  claude --resume d4d450a7-0655-4cf8-b8f7-0097315bfe16
- Session 8: Please answer the four questions on the look study sheet.
  claude --resume e9a1f773-62b8-40db-9f44-fe960398c866
- Draft: The licence does not say that a model may do the review of §2(e)(i)(B).
  /brainstorming
2 items wait until you say so. No session asks about them.
```

With nothing to list, the last line is `Nothing waits for you.`

## Rules of the list (D144)

1. **Place.** "Waits for you:" moves from above "What the run did" to the very end of
   the run, after the line with the report's place.
2. **A waiting build** gives two lines: `- Session N: <question>`, then
   `claude --resume <id>`. The ID is the session's latest one: `session_id` of its last
   result, else the `init` id. With no ID the second line says `its session id is
   unknown`. Every waiting build of the run is listed, also when questions overlap.
3. **The question.** From the final reply the script takes the first line that, after a
   leading `- ` or `* ` and the `*` and `_` marks around the word and its colon, starts
   with `Asks:`, read as `Done:` is read (`short-report.md`, rule 3). With no such line,
   or none with text, it takes the reply's last line above `AWAITING USER DECISION`, cut
   to 200 characters with `...`. No script can find the question alone: in the logs the
   last paragraph was sometimes "Which do you want?" or "I'd pick option 1 first".
4. **Full replies, in the file only.** Each waiting build's reply stands in the report
   file, in a part `Full replies:` above "What the run did", with its old head line
   `Build in session N waits for you. Its reply:`. The console does not show this part.
5. **A draft** gives `- Draft: <first sentence of the entry, without marks>`, cut as an
   item key is cut (at 120 characters, `short-report.md`, rule 1), then `/brainstorming`.
   The full entry stays in `TODO.md`. This replaces D112's full print for this one line.
6. **`[phase 999]` items** give one line when there are any: `N items wait until you say
   so. No session asks about them.`, with `1 item waits` for one. Nothing else in the
   list says so, and today the run can say "only work that waits for you is left" and
   then "Nothing waits for you."
7. A failed or cut session is not listed. It keeps its "To go on by hand" line.
8. The list holds only this run. "What the run did" stays as it is, D135 included.
9. A waiting build that the run answered is not listed: see the next part (D178). It
   narrows "every waiting build" of rule 2.
10. Of the waiting builds that found nothing to do, only the latest is listed: see "Only
    the latest build that found nothing to do is listed (D181)". It narrows rule 2 too.

## A build that the run answered leaves the list (D178)

Seen in the run `outer_audit_tool-20261222-1728`: session 8 handed over the `[design]`
entry "When does the CISA lookup stop after repeated errors?". Session 31, a design
session of the same run, decided it (D161 of that project). The end list still showed
session 8 with its old question. Of the 14 waiting builds of that run, only session 8
had handed over an entry.

The rules below hold the changes of the review (D179).

1. **What the loop keeps.** For each waiting build: the entries that this build added to
   `## Discovered` with the `[design]` mark (D103), without their marks. The marks are
   `[phase …]`, `[design]`, `[owner]` and `[draft]`. An entry it added with no `[design]`
   mark is a plain finding and does not count here. An entry with no text after its
   marks is not kept: an empty text would match every entry.
2. **When it checks.** A design session of the run ends as `decided` on its entry. This
   is the word the loop reports today: the entry is gone from the queue, and the
   session's last `AUTO DESIGN` line does not say `parked` (`auto-loop.md`, where it
   gives a design session's outcome). The loop takes that entry off every waiting build
   that keeps it. Texts are compared as the hand-over is compared today: one text starts
   with the other. So a text that got more words at its end still matches.
3. **`parked` and a draft are no answer.** `parked` means that the design session
   decided "nothing changes": the entry leaves the queue, and the log gets a decision
   (`auto-design.md`, step 7). The build stays listed. The loop keeps its item blocked
   then too (D141), and the report says `parked` so that the owner looks at it. So the
   list and the blocked set follow one rule.
4. **When a build is answered.** A build that kept at least one entry and now keeps none
   is answered. It is not in "Waits for you:". Only the end list and `Full replies:`
   read the run's waits. The step choice, the stop reasons and the blocked set do not,
   so nothing else changes.
5. **Its reply stays in the file.** `Full replies:` keeps an answered build in its
   place, in the file only, under another head line:
   `Build in session 8 no longer waits: session 31 decided what it handed over. Its reply:`
   So the rest of a question with two parts can still be read; D144 rejected a file
   without the replies. Its session ID stands in its live line `Session 8 id: …`.
6. **The line.** `Session 8 no longer waits: session 31 decided what it handed over.`
   It is the last change line of the deciding session. So it prints live under that
   session's end line, as a bullet like the other change lines, and again under it in
   "What the run did". A build whose entries were decided by two sessions gets the line
   once, with the session that decided the last one. One line for each answered build.
7. **What stays.** A build that added no `[design]` entry stays listed whatever the run
   decides; D181 can still hide it behind a later build that found nothing to do. A
   build with two such entries stays until both are decided. The blocked set and the
   hand-over list work as before (D141, D166). The old line of the build in
   "What the run did" stays, "it waits for you" included; the line of rule 6 stands
   further down in the same part.
8. With no build to list, no draft and no `[phase 999]` item, the run ends with `Nothing
   waits for you.`

### Edge cases (D178)

The script cannot know a build's whole question (rule 3 of the list). It knows only the
entries that the build handed over. Every case below but the first fails on the safe
side: a dead line stays on the list, and no question is lost. One report was checked.

- **A question with two parts.** Session 8 also asked for web access. Only the design
  part was decided, and the build left the list. A decided hand-over empties the blocked
  set (D141), so a later build takes the item again and asks for what is still missing:
  in that run 12 later builds asked for web access. If the run ends right after the
  decision, the rest of the question is not on the list. It is still in the build's
  reply in the file (rule 5), and in the item: the build skill tells a build to write in
  its item what it waits for (`loop-order.md`, "Blocked items"). The next run asks again.
- **A hand-over with no `[design]` mark:** the build stays listed, as before D178.
- **An auto triage decides the entry.** A `[design]` entry with a light decision can get
  a proposal, and a proposal that passes the check is persisted and its entry deleted
  (`auto-triage.md`, steps 3–5). The build stays listed with a question that the run
  answered. The blocked set does not empty then either. The owner chose this (D179),
  and D183 keeps it: no such case was seen in 82 runs.
- **A design session fails or is cut** after it deleted the entry: it did not end as
  `decided`, so the build stays listed.
- **A design session on another entry** also deletes this one as answered: the build
  stays listed.
- **Two builds and one entry.** A second build waits for the same entry and wrote none
  itself: it stays listed after the decision. Or a later build gets an `--ask` answer,
  writes the decision and deletes the entry (D148, rule 5): the build that wrote the
  entry stays listed.
- **The entry's text was rewritten at its start:** no text matches, and the build stays
  listed. The loop prints no warning: the dead line is the sign.
- **`--ask`:** an answered build is already off the waits (D145, rule 6). A build that
  got Enter or the time limit keeps its entries and is answered by rule 4 like any
  other.

### Testing (D178)

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in for `claude`:

1. A build waits and adds a `[design]` entry; a design session decides the entry. The
   line of rule 6 is said live, as the last change line of the design session, and it
   stands again under that session in "What the run did". The run ends with `Nothing
   waits for you.` The report file holds the build's reply under the head line of rule
   5; the console holds no reply. The build's old line, "it waits for you" included,
   stays in "What the run did".
2. Two builds wait; a design decides the entry of the first: the list holds only the
   second; `Full replies:` holds both, the first under the head line of rule 5, the
   second under its old head line.
3. The design parks the entry, or leaves a draft: the build stays listed, and its reply
   keeps the old head line.
4. A build waits and adds no entry; a design decides another entry: the build stays
   listed.
5. A build adds two `[design]` entries: after the first decision it stays listed; after
   the second it is answered, and the line names the second design session.
6. A build waits and adds an entry with no `[design]` mark; a design decides it: the
   build stays listed. The same for an added entry with no text after its marks, when a
   design decides another entry.
7. The decided entry is the kept text with more words at its end, and with `[owner]` in
   place of `[design]`: the build is answered. A decided entry whose text starts with
   other words: the build stays listed.
8. `--ask`, Enter, then a design decides the build's entry: the build is answered.

The tests of D141 guard the blocked set and the hand-over list; they must still pass.

No live check: the change reads nothing new from a reply of `claude`. `decided` and
`parked` are read as today.

### Cost (D178)

- The script's work costs no tokens. No session gets new text, and no session starts.
- The report file gets one more line for each answered build.
- A cost that can follow: a question with two parts, a run that ends right after the
  decision, and an owner who does not read the reply in the file. Then the next run's
  build asks for the rest again: an estimated 55,000–68,000 units (D166; "The cache,
  measured"). Before D178 the line on the list could have saved that build.

## Only the latest build that found nothing to do is listed (D181)

Seen in the run `outer_audit_tool-20261222-1728`: 10 of the 14 lines of the list asked
the same thing, "allow web access, or OK the server script". D180 (`loop-order.md`)
removes the cause of 5 of them (sessions 20, 26, 39, 45, 61) and of session 23, which
asked for web access alone. With D178 and D180 the list would hold 7 lines (sessions
12, 13, 28, 32, 47, 49, 53), and 5 would ask that one thing (28, 32, 47, 49, 53). These
counts read what happened in that run: under the new rules its later sessions would
differ.

The script cannot compare questions by their meaning: the builds word one question in
many ways. It does know which builds found nothing to do. The rules below hold the
changes of the review (D182).

1. **Found nothing to do.** A waiting build that made no commit: the commit after the
   session is the commit before it, and the loop reads both today. Such a build changed
   no item, added no entry, closed no item and wrote no code: it found no item that it
   could work on. A build that did any work and then asks is not one of these, also
   when it wrote no note in its item. Nothing checks that the question of such a build
   names everything that waits: see the edge cases.
2. **The list.** Of these builds, only the one with the highest session number gives its
   two lines, in its place among the session lines. A waiting build that made a commit
   is listed as before.
3. **The line that names the others.** With at least one hidden build, a third line
   stands under the `claude --resume` line of the listed build, with the same indent:
   `Sessions 13, 28, 32 and 49 also found nothing to do. Their replies are in the report.`
   For one build: `Session 13 also found nothing to do. Its reply is in the report.`
   The numbers rise. They are the words to search for in the file: the head lines of
   `Full replies:` and the live lines `Session N id: …` hold them.
4. **The file does not change.** `Full replies:` keeps every hidden build in its place,
   under the old head line `Build in session N waits for you. Its reply:`. Its session
   ID stands in its live line `Session N id: …`.
5. **What stays.** "What the run did", the live lines, the blocked set and the stop
   reasons. A build that the run answered (D178) added a `[design]` entry, so it made
   a commit and is never one of these builds.

### Edge cases (D181)

- **An older build asked something that the latest does not ask.** The question is only
  in the file. The owner accepted this. Checked on that run by its 14 `Asks:` lines:
  session 53 asks for web access or the OK of the script; session 13 asked for web
  access, and sessions 28, 32 and 49 for the same two things as session 53.
- **The listed build has no `Asks:` line.** The list shows the last line of its reply
  (rule 3 of the list), also when a hidden build had a clear `Asks:` line. Measured
  2026-12-22: 88 of 100 waiting builds in the reports since 2026-11-02 have the line.
  The review kept the rule simple: the latest build is listed (D182).
- **`--ask`.** An answered build is already off the waits (D145, rule 6). A build that
  got Enter or the time limit follows rules 1–3 like any other.
- **The latest such build is not the last waiting build of the run.** It is still the
  one listed, with its third line under it; a later build that made a commit has its
  own lines below.
- **A build with no session ID** that found nothing to do: when it is the latest, it is
  listed with `its session id is unknown`, as in rule 2 of the list.

### Testing (D181)

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in for `claude`:

1. Three builds wait with no commit: the list holds only the third, and under its
   `claude --resume` line the line `Sessions N and M also found nothing to do. Their
   replies are in the report.`, with the numbers of the first two. `Full replies:` in
   the file holds all three under the old head line.
2. Two builds wait with no commit: the line is the one for one session.
3. A build waits and changes an item, then two builds wait with no commit: the list
   holds the first and the third, and the line names the second.
4. Two builds wait with no commit, then a build waits and changes an item: the line
   stands under the second build's `claude --resume` line, above the third build.
5. A build closes an item and waits, then a build waits with no commit: both are
   listed, and no such line follows.
6. A build waits and adds an entry with no marks, and changes no item: it is listed,
   and no such line follows.
7. One build waits with no commit: it is listed, and no such line follows.

### Cost (D181)

No tokens: only the script changes. In that run, with D178 and D180, the list would end
with 3 listed sessions (12, 47, 53), the last with the line that names sessions 13, 28,
32 and 49, not with 7.

## The build skill

`skills/autonomous-development/SKILL.md`, section "Stop", the paragraph that starts
"Report in plain language": after the sentence about `Done:`, add word for word:

> When you stop to wait, start the report with one plain line, not a bullet: `Asks: <what you need from the owner, in plain words>`, at most 25 words.

The file has CRLF line endings; they stay. By-hand `/goal` sessions get the line too.
The question stays last, above `AWAITING USER DECISION`, as the skill already says.

## The cache, measured

The cost of an answer comes from the cache, which keeps a session's context for about an
hour. First calls after a stop, from the logs of the loop sessions, 2026-11-01:

| Gap | Cache read | Cache write | Units |
|---|---|---|---|
| 2.7 minutes, to by hand | 34,716 | 5,254 | about 14,000 |
| 11 minutes, to by hand | 77,311 | 5,590 | about 19,000 |
| 17 minutes, to by hand | 85,664 | 4,639 | about 18,000 |
| 117 minutes, to by hand | 16,506 | 22,315 | about 46,000 |
| 2,308 minutes, to by hand (e9a1f773) | 16,508 | 121,108 | about 244,000 |
| 2,540 minutes, to by hand (d4d450a7) | 0 | 165,125 | about 330,000 |

Units: a cache read ×0.1, a cache write ×2. So the cache holds across a change from
headless to by hand, and it is gone after an hour or two. 3 of the 7 by-hand resumes
measured came within the hour. 330,000 units is about 5% of a 5-hour window (the Klein
pilot: 2.37 million units, 39%). A new session that only starts and asks costs about
68,000 units.

## `--ask` (D145)

`auto_loop.py --ask` means the owner stays near the run. Without the option nothing
changes.

1. A build ends with `AWAITING USER DECISION`. After its end line and item lines the loop
   prints `Session N asks: <question>` and `Answer, or Enter to go on (50 minutes):`. The
   loop pauses.
2. **An answer** (one line of text): the report gets `You answered: <text>`, and the loop
   resumes the same session with the text as its prompt, at the same effort and through
   the same part loop as a limit cut, so a cut goes as any other cut. It prints `Session N
   goes on with your answer.` The prompt holds no `/goal` line: a `/goal` line would make
   the answer part of the goal.
3. **The end of that part** gets the same checks as any build, against the state before
   the session: clean tree, items closed, or it waits again. If it waits again, the loop
   asks again. Each answered part counts its units and time in that session.
4. **Enter, or 50 minutes:** the run goes on. The session goes to the list and to the
   blocked set as today. 50 minutes keeps the answer inside the cache's hour.
5. **Ctrl+C in the pause** stops the run as in any wait; the session stays on the list.
6. The list and "Full replies" show only sessions still waiting at the run's end. An
   answered session that waits again shows its latest question and reply.
7. **A start check:** `--ask` with no console (stdin is not a terminal) stops the run
   before the first session, with a line that says why. The loop's `claude` calls keep
   `stdin=DEVNULL`.

Only one-line answers: a long discussion still needs `claude --resume`.

The pause does not count in any session's time. The run stands still during it.

## An answer to a hand-over (D148)

Most builds that wait are hand-overs (D103). The build adds a `[design]` entry, notes in
its item that it waits for that entry, commits `TODO.md`, and asks for `/brainstorming`.
Before D148 the loop sent an `--ask` answer bare. Nothing told the build what to do with
it. So it could keep a stale `[design]` entry, write the decision nowhere, or refuse the
answer. The live check of 2026-11-01 did not show this: its toy item said "make no
`[design]` entry".

Now the answer is the decision. The loop sends the answer inside a fixed text:

```text
The owner answers your question: <answer>
If you wait for a `[design]` entry and this answer settles it: find the last ID in
`docs/epics/decision-log.md` with a search; do not read the whole log. Append the next
ID in the same style as a heading (`D1` in a new log), and under it one paragraph:
`**Short:** <the decision>. The owner chose it through --ask: "<the answer, word for
word>".` Delete the entry. In `## Now`, replace each note that waits for it with the new
ID. Commit, then go on with the item. If the answer does not settle it: add the answer
word for word to the entry, commit, and ask again.
```

The line breaks are for reading. The loop sends the text as one argument.

1. The text lives in `auto_loop.py`, not in the build skill. A build that gets no answer
   pays nothing.
2. Everything after the answer stays as in `--ask`, rules 3–6: the same checks, a second
   question if it waits again, the list after Enter or the time limit.
3. A wait with no `[design]` entry, for example "look at my sheet", gets the same text.
   Its `[design]` part does not apply.
4. The text starts with fixed words. So an answer that starts with `-` can no longer look
   like an option of `claude`, and the guard for it goes.
5. "The entry you wait for" also covers a build in a later run. That build waits for an
   entry an earlier session wrote. "Each note" covers two items that wait for one entry.
6. The decision is short from the start: a heading and its `**Short:**` paragraph, with
   no summary and no assumptions. `cut_log.py` reads that shape and leaves it as it is
   (D84). The paragraph quotes the answer. So a reader sees the owner's words next to the
   build's reading of them.
7. The build finds the last ID with a search, because a log can be large. This repo's
   log is about 98 KB, about 24,000 tokens. A new log starts at `D1`.
8. The item keeps its text and gains the decision's ID. Only brainstorming or the owner
   writes `## Now`. Where the item and the decision disagree, the build follows the
   decision.
9. An answer that does not settle the question goes into the entry. So a later design
   session sees the owner's words, not only the report.

What the loop already does, read from `settle` on 2026-11-06:

- An answered wait returns before the blocked set and the hand-over list change.
- The end of the answered part is checked against the state before the session. So an
  entry the build added and then deleted is not a new entry.
- The loop reads `TODO.md` again before each step. So a deleted entry gets no design
  session.

Test 51 checks these points (D149).

### Edge cases (D148)

- The build closes the item but keeps its `[design]` entry: the entry stays, and a
  design session takes it later in the run. The loop does not check for this: that would
  be code for a failure not yet seen (D149). If a real run shows it, it goes to
  `## Discovered`.
- The answer is a question back: the build replies and waits again, and the loop asks
  again.
- The answer settles only part of the question: the build adds the answer to the entry
  and asks again. After Enter the session goes on the list. The entry, with the owner's
  words, goes to a design session as before.
- The answer changes what the item asks for: the item keeps its text and gains the
  decision's ID. The build follows the decision.
- The question on the console says only "run `/brainstorming`": the owner has nothing
  to answer. The live check shows whether a real hand-over states its question there.

### Testing (D148)

Unit tests in `skills/brainstorming/test_auto_loop.py`:

1. Test 51 covers the whole path. The stand-in build adds a `[design]` entry and a note
   in its item, commits, and waits. After the answer it deletes the entry, closes the
   item and commits. The test checks: the resume prompt is the fixed text with the
   answer in it; 1 item closed; "Nothing waits for you."; no design session on that
   entry.
2. Test 58 stays: an answer that starts with `-` is no option of `claude`.

One live check: a headless run on a toy project with `--ask`. Its item has a real design
gap that its files do not settle, and it says nothing about how to ask. The build hands
it over as the skill says. A stand-in for the console answers within minutes. It passes
when:

- the build handed over first: a commit with the `[design]` entry, before the question;
- the question on the console states the design question, not only "run `/brainstorming`";
- the report holds `You answered:`;
- the item is closed, and the tree is clean;
- the decision log has the new decision, and its `**Short:**` paragraph quotes the answer;
- the `[design]` entry is gone, and the closed item names the decision instead of its
  waiting note;
- the report ends with "Nothing waits for you."

Estimated cost of the check: 60,000–100,000 units. The D145 check cost 60,135.

### Cost (D148)

- The fixed text: about 130 tokens, only in a session that gets an answer. An estimated
  400 units per answer (written to the cache once, then read on about 10 calls).
- The work it asks for: about 3 more calls (a search, the log, `TODO.md`). Each call
  reads the whole context again, at ×0.1 (D149, objection 8). With a context of
  26,000–100,000 tokens: an estimated 8,000–32,000 units per answered hand-over.
- Reading this repo's whole log instead of a search would add about 24,000 tokens to
  the context: an estimated 50,000 units or more. The text forbids it.
- An answer inside the hour saves 220,000–310,000 units (D145). So the rule keeps most
  of that saving.
- No new helper, and no text in sessions that get no answer.

### Measured 2026-11-06 (D148)

Live check, toy project, effort medium, session 93a038b1. The real loop and `claude`; a
stand-in for the console gave the answer 60 seconds after the question. The toy's epic
left one question open: what `hello.py` does with no name. Its item said nothing about
how to ask. Every point of the list passed:

- The build handed over first: commit 70eb789 holds the `[design]` entry and a note in
  the item that it waits for that entry.
- The console showed "Session 1 asks: decide what `hello.py` should do when you give no
  name." So the question stood there, not only `/brainstorming`.
- The report holds `You answered:`, and its last line is "Nothing waits for you."
- After the answer the build found the last ID with one search, not by reading the log.
  It wrote D2, whose `**Short:**` paragraph quotes the answer word for word. It deleted
  the entry, put `D2` in place of the waiting note, built the case and closed the item.
  The tree was clean.

Cost: 93,403 units for the run, with the probe; the estimate was 60,000–100,000. The part
after the answer cost 25,254 units, the build of the case included. Its first call read
27,777 tokens from the cache and wrote 619, so the cache held.

## Edge cases

- `--ask` and a build that closed an item and waits: it asks; the closed item counts.
- `--ask` when the plan limit is reached at the pause: the answer resumes, the limit
  cuts the part, and the cut rules hold. With no `--until week` the session fails as
  today and says how to go on by hand.
- A reply with two `Asks:` lines: the first one. An empty `Asks:` line is skipped.
- A wait with no reply lines: the question is `no question found`.
- The word `Asks:` in a design or triage reply: the script reads it only in a build.

## Testing

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in for `claude`:

1. Two waiting builds: the console ends with the list, after the report line; each has
   its question and `claude --resume <id>`.
2. The forms `Asks: X`, `**Asks:** X`, `**Asks**: X`, `- **Asks:** X` give the same line;
   a bare `**Asks:**` is skipped.
3. No `Asks:` line: the last line above `AWAITING USER DECISION`; a long line is cut at
   200 characters.
4. The console holds no full reply; the report file holds `Full replies:` with it, above
   "What the run did".
5. A session that was cut and resumed shows its latest ID; no ID: `its session id is
   unknown`.
6. A `[draft]` entry prints its short line and `/brainstorming`.
7. `[phase 999]` items only: `2 items wait until you say so...`, and no `Nothing waits
   for you.`
8. Nothing waits: the last line is `Nothing waits for you.`
9. `--ask`, an answer, the session closes the item: the command has `--resume <id>` and
   the answer as its prompt; `You answered:` in the report; `1 item closed`; no list entry.
10. `--ask`, an answer, it waits again: a second question; a second answer goes on.
11. `--ask`, Enter: the run goes on, and the session is on the list and blocked.
12. `--ask`, the time limit with a stand-in clock: as Enter.
13. `--ask`, Ctrl+C in the pause: the run stops, and the session is on the list.
14. `--ask` with no console: it stops before the first session.
15. No `--ask`: no pause and no prompt.

One live check, one headless run on a toy project with `--ask`: a build waits, the owner
answers within minutes, and the session's log shows a cache read near the context size,
a small cache write, and whether a plain answer brought the item to its close without
the `/goal` line.

### Measured 2026-11-01

Live check, toy project, effort low, session 6eb9532b. The real loop and `claude`; a
stand-in for the console gave the answer 90 seconds after the question.

- First call after the answer: cache read 26,159, cache write 169, with a context of
  about 26,200. So the cache held: about 2,960 units for that call. Whole run: 60,135
  units, with the probe.
- The plain answer brought the item to its close without the `/goal` line: the session
  wrote `hello.py`, committed it and closed the item in 2 more calls. The toy's item told
  the build to ask with no `[design]` entry, so this does not show the path of a real
  hand-over.
- The report showed the session once, with "1 item closed", and "Nothing waits for you."

The real console, checked apart in a hidden Windows console with keys written to it, 5
cases: an answer in Cyrillic came through; a line typed before the question was dropped;
Enter and the time limit gave no answer; Ctrl+C reached the script.

## Cost

- The skill line: about 35 tokens in every build's start-up text, an estimated 175 units
  per build (×2 once, ×0.1 on about 30 calls). The `Asks:` line itself, only in a build
  that waits: about 30 output tokens, 150 units. For a run of 28 builds about 5,000–6,000
  units: 0.03% of a run like the one of 2026-10-26.
- The script's work costs no tokens. No new helper, and no text in other sessions.
- `--ask` costs no tokens unless used. An answer inside the hour costs about 20,000 units
  against 240,000–330,000 for an answer a day later: an estimated saving of
  220,000–310,000 units per answered session of that size.

## Rejected

- Removing full replies from the file too (to read one, the owner must open the session).
- Keeping them on the console, with the list at the end (the noise stays above the list).
- A question taken by the script alone (see rule 3).
- Questions at the end of the run only (most sessions are over an hour old by then, so
  it saves only typing).
- Always pausing, 10 minutes (a run with 11 waits stands still about 2 hours).
- The list alone (each late answer costs the full cache write).
- An answer to a hand-over only as input to its `[design]` entry, for a design session
  to decide (D148: `--ask` would then save almost nothing on a hand-over, and the build
  would not go on).
- The rule in the build skill (D148: every build would pay for it, also with no answer).
- A loop check for a build that keeps its entry after an answer (D149: code for a
  failure not yet seen).
