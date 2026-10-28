# The report names items by their title

Decisions: D133 (it replaces D112 for item lines), D134 (the review), D135 (live item
lines). Phase 7.
Confirmed by the owner, 2026-10-27.

## Why

The report of the nono-grid run of 2026-10-26 (`nono-grid-20261026-2149.txt`) had
2,464 lines. Each `## Now` item printed in full, often 10–30 lines. The owner could not
see at a glance what a session did. The same lines had three faults:

- "First in line" was wrong. From session 20 on, 15 builds showed the Klein pilot, an
  item that waits for the owner. The builds worked on other items. The script cannot
  know which item a build takes: the build skips an item that waits.
- An edited item showed as closed. A session that changed an item's first line (a new
  decision number, a "waits for" note) gave "Closed item" plus "New item". 6 false
  closes in that run.
- No decision showed. nono-grid writes decision headings with `####`; the script reads
  only `### ` lines.

## What the owner sees

At the run end, under each session's end sentence:

```
Session 44 finished after 9 minutes: 1 item closed. Plan used: 5-hour 71%, week 13%.
- Closed item: [phase 5] Privacy options in the ad and statistics services. (D140, D137, D138)
  Done: the game can open Google's privacy form again; statistics stop while it is open.
Session 42 finished after 5 minutes: decided D140: a "Privacy choices" button at the end of ...
- New item: [phase 5] Privacy options in the ad and statistics services. (D140, D137, D138)
- New item: [phase 5] "Privacy choices" button on the start screen. (D140)
- New decision: D140 - "Privacy choices" reopens Google's form, and the answer counts at once
Session 35 finished after 15 minutes: it waits for you. Plan used: 5-hour 30%, week 10%.
- Changed item: [phase 5] Statistics events. (D14, D137)
```

A session start of a build is one line: `Session N started: build of M open items. Effort
X, no time limit.` The next-step line after a cap is `The next step would be a build of
M open items.` M counts every open item, as today.

## Rules

An **open item** is an unticked item (`- [ ]`) under `## Now`.

1. **The key and the title.**
   - When an item's first line starts, right after its box, with a pair of `**`, the
     text between them is the item's key. Bold that holds only marks, such as
     `**[phase 1]**`, does not count; bold later in the line does not count either.
   - Otherwise the key is the item's first sentence, without `**` marks. A sentence
     ends at a `.` followed by a space and a capital letter, or at the end of the text;
     `v2.1` and `e.g.` do not end it. A key over 120 characters is cut there, with
     `...`.
   - The printed title is the key. A group in parentheses right after a bold key, e.g.
     `(D140, D137, D138)`, follows it in print; it is not part of the key, so a new
     decision number does not change the item.
2. **Matching.** Items are matched by key, and the script counts each key: two open
   items with the same key count as two.
   - **Closed item:** a key that the session added to `TODO_DONE.md` (its count there
     rose), or a key that was open before the session and stands ticked under `## Now`
     after it. An item ticked before the session never counts again.
   - **New item:** a key whose open count rose.
   - **Removed item:** a key whose open count fell, and that was not closed.
   - **Changed item:** a key open before and after, whose text changed. One line per
     key.
   - Order: closed, new, changed, removed items; then new decisions and new entries.
     Closed items in their order in `TODO_DONE.md`.
3. **The `Done:` line.** The build skill asks for it (below). From the session's final
   reply the script takes each line that, after a leading `- ` or `* ` and the `*` and
   `_` marks around the word and its colon, starts with `Done:` (so `**Done:** X`,
   `**Done**: X` and `- **Done:** X` all count). A line with no text after `Done:` is
   skipped. It prints `Done: <text>`, indented, without marks.
   - A session that closed one item: its `Done:` lines go under that item.
   - A session that closed several: its `Done:` lines print as one group after the
     closed items, not paired with them.
   - A session that closed none: no `Done:` line.
   - No `Done:` line, or no final reply (Ctrl+C): the title only.
4. **Decisions.** A decision heading is a heading line of any level (`#` to `######`)
   whose text starts with `D` and a number, or `ADR-` and a number, as `cut_log.py`
   reads it. Decisions are matched by that ID, not by the heading text: a changed
   heading gives no line. A new ID gives `New decision: <the heading text>`.
5. **No "First in line".** It goes from the session start of a build and from the
   next-step line. The session's end shows what it closed or changed.

## The build skill

`skills/autonomous-development/SKILL.md`, section "Stop", the paragraph that starts
"Report in plain language": after its first sentence, add word for word:

> When you closed an item, start the report with one plain line per closed item, not a bullet: `Done: <what now works differently, in plain words>`, at most 25 words.

The file has CRLF line endings; they stay. By-hand `/goal` sessions get the line too.

## The manual

`docs/auto-loop-manual.md`: the example loses its `First in line` line; "Session
start" no longer names a build's first item; "Run end" lists closed, new, changed and
removed items by title, a closed item's `Done:` line, new decisions and new entries in
full. One sentence: "Removed item: the item left `## Now` without being closed; a
renamed item shows as removed and new."

## Unchanged

- Queue entries print in full: the `Entry N:` lines of a triage start and the `New
  entry:` lines (D112).
- `Waits for you:` keeps each waiting build's full reply.
- The live session end line keeps its outcome (`1 item closed`). The item lines show
  only in the run-end summary, as before. Superseded by D135: they also print live,
  under each session's end line ("Live item lines" below).
- The count of closed items in the end line, the verdicts that use it, and the step
  choice with its blocked items.

## Edge cases

- No `TODO_DONE.md` before or after: closed items come from the ticked rule alone.
- A build that closes one item and removes another: the end line says `2 items closed`
  (the open count fell by 2), and the lines below show one closed and one removed item.
  Rare: one item per session is the rule.
- A design session that splits an item: `Removed item` plus two `New item` lines.
- A renamed item (the Klein pilot after D130): `Removed item` plus `New item`.
- Two open items with the same key, one of them edited: `Changed item` once.
- A `Done:` line inside a code block or quote is still taken; models rarely write one.

## Testing

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in for `claude`:

1. One item moved to `TODO_DONE.md`, a reply with `Done: X`: `- Closed item: <title>`
   and `  Done: X` in the summary.
2. The forms `**Done:** X`, `**Done**: X` and `- **Done:** X` give the same line; a
   bare `**Done:**` line gives none.
3. No `Done:` line: the title only.
4. Two closed items and two `Done:` lines: both items, then both lines as one group.
5. The same key with a changed first line (a new decision number in the parentheses):
   `Changed item`, no closed or new line.
6. A changed key: `Removed item` and `New item`.
7. An older item in `TODO_DONE.md` with the same key as the new close: still `Closed
   item`.
8. An item ticked but not moved during the session: `Closed item`. An item ticked
   before the session: no line.
9. A `####` decision heading: `New decision`. A changed heading with the same ID: no
   line.
10. Keys: `**[phase 1]** Old items move. More.` gives `[phase 1] Old items move.`;
    `Fix the v2.1 layout, e.g. the grid. Then more.` gives `Fix the v2.1 layout, e.g.
    the grid.`; a key over 120 characters is cut.
11. Two open items with the same key, one closed: one `Closed item`, no removed line.
12. A build's session start has no `First in line`; the next-step line after a cap
    has none.

The old tests that print `First in line` or full item texts change to the new lines.
No headless run.

Built 2026-10-27: the twelve tests are `test_22` of `test_auto_loop.py`, and all 25
tests pass. Details of the code: a heading line ends an item, so the `## Now` headings
of `TODO_DONE.md` never join an item's text; each closed, new or removed item of a key
prints its own line; a key open before and after is changed when it has more new texts
than new items.

## Cost

- The skill line: about 35 tokens in every build's start-up text. Written once to the
  cache (×2) and read again on each call (×0.1, about 30 calls): about 175 units. The
  line itself: about 30 output tokens (×5), 150 units. In all an estimated 300–350
  units per build; about 9,000 units for a run like the one of 2026-10-26 (28 builds,
  16.9 million units): 0.05%.
- The script's work costs no tokens.
- Rejected: the title only (no cost, but vague titles such as "New sizes."; the owner
  called cut texts "not informative at all" in D112); a purpose line in each item,
  written by brainstorming (an estimated 2,500 units per build, because every build
  reads all open items; three skill files change; old items have none).

## Review

A Skeptic review, 2026-10-27: REVISE, ten objections; see D134. It made the key
exact (rule 1), added counts, the ticked rule and `Changed item` (rule 2), the `Done:`
forms and the group of several closes (rule 3), matching decisions by ID (rule 4), and
tests 2, 4, 5, 8–11.

## Live item lines (D135)

Confirmed by the owner, 2026-10-28.

**Why.** Since D133 a build's start names no item, and the item lines show only at the
run end. The owner watching a run saw no task info at all, e.g. `Session 2 finished
after 1 minute: 1 item closed.` with no title.

**What changes.** Right after a session's end line, the loop prints that session's
item lines: the same lines, in the same order and look, as under that session in "What
the run did". So: `- Closed item: <title>`, its `Done:` line indented, `- New item`,
`- Changed item`, `- Removed item`, `- New decision`, `- New entry`. This holds for
every session end, Ctrl+C included. A session that changed nothing prints no extra
line. The run-end list "What the run did" stays as it is, so the report holds these
lines twice (owner's choice, option A).

**Order.** Every session end goes through `Run.finish` or `Run.interrupted`, so the
item lines come right after the end line and before any later line, such as the wait
for a 5-hour reset.

**Cost.** No model tokens: the script already computes the lines at the session end.
The report grows by the repeated lines, an estimated 100–150 lines for a run of 50
sessions.

**Rejected.** Live lines only, without the run-end list (a shorter report, but after a
run nobody watched, the owner would scroll the whole log to see what each session did).
Item info at a session's start (the script cannot know which item a build takes; D133).

**Testing.** Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in
for `claude`:

1. A build that closes one item with a `Done:` line: the console shows the end line,
   then `- Closed item: <title>` and the indented `Done:` line, before the next
   session's start line; the run-end list still shows them.
2. A session that changed nothing: no line between its end line and the next line.
3. A session stopped by Ctrl+C that closed an item: its item line follows the
   `stopped by Ctrl+C` line.
