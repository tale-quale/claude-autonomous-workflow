# TODO.md / TODO_DONE.md split

Status: confirmed by the owner 2026-09-29; built and rolled out the same day, see
`CHANGELOG.md`. Decisions: [decision-log.md](decision-log.md), D1–D4. Steps:
`TODO_DONE.md`.

## Problem

Closed items stay in `TODO.md` forever. No rule says what happens to an item once
it is done: agents tick it, sometimes add a long report, and leave it in place.

Measured on 2026-09-29:

| Project   | `TODO.md` | closed items | share of the file | tokens per full read |
|-----------|-----------|--------------|-------------------|----------------------|
| MeshBowl  | 40.6 KB   | 13           | 65%               | ~10,000              |
| craftland | 46.1 KB   | 24           | 74%               | ~11,500              |

- Agents read the whole file in 14 of 16 MeshBowl sessions and 6 of 12 craftland
  sessions. Above ~30 KB a full `cat` is cut off, and the agent reads the file
  again in slices.
- The file grows fast: MeshBowl went from 6 KB to 40 KB in two days, craftland
  from 14 KB to 46 KB in one day. A one-time cleanup does not hold without a
  standing rule.
- Precedent: the 150-line cap on `PLAN.md` cut craftland's per-session `PLAN.md`
  cost from 20–50K tokens to about 1–2K.

## Two files

- `TODO.md` holds open work only: `## Now` and `## Discovered`.
- `TODO_DONE.md` holds closed items, moved from `TODO.md` word for word, newest
  last.

## When an item is closed

An item is closed when its acceptance criteria pass and nothing is owed on it:
no owner review, no commit the owner still has to make, no pending decision. An
item that waits on the owner stays unticked and says in one line what it waits
for.

A tick (`- [x]`) means closed, and nothing else. It is the only signal the move
script reads.

Why the tick must mean closed: three craftland items still read "awaiting owner
review; nothing is committed", yet all three were committed on 2026-09-06
(`8917109`, `10dbe09`, `b28af23`). Status text inside an item goes stale. Moving
the item at the moment it closes leaves no time for that.

## How `TODO_DONE.md` is used

- It is history, not the current truth. When it disagrees with the code,
  `docs/epics/` or the decision log, those win.
- Nobody reads it at session start, and nobody reads it whole.
- An agent searches it by keyword — a decision number (`ADR-062`, `D59`), a file
  name, a phase tag — and reads only the matching item.
- `brainstorming` searches it before it writes a new `## Now` item, and keeps the
  new item consistent with related past ones: the same checks, the same limits,
  the same style of acceptance criteria.
- `autonomous-development` searches it only when it needs to know how past work
  was done.
- No hook blocks a full read; the rule alone is expected to hold. Agents already
  treat the decision log this way: it is 80–116 KB, yet an average read of it
  costs a few hundred tokens. If a full read of `TODO_DONE.md` ever shows up in a
  transcript, a guard can be added then.

## The move script

`~/.claude/skills/autonomous-development/move_done.py`, standard-library Python.
The skill calls it as `python "${CLAUDE_SKILL_DIR}/move_done.py"` from the
project root. `--dir <project>` points it at another folder; `--dry-run` prints
what would move and writes nothing.

### Item model

- An item is a line that starts at column 0 with `- `, plus every following line
  that is indented or blank. It ends at the next non-blank column-0 line.
- Blank lines after an item belong to it, so spacing survives the move.
- An item is ticked when its first line starts with `- [x]` or `- [X]`. Only
  top-level items move. `## Discovered` entries have no checkbox and never move.
- A section is the text under a `## ` heading, up to the next `## ` heading.

On 2026-09-29 neither project has a ticked sub-item, a column-0 bullet inside a
code fence, or loose column-0 text right after a ticked item, so this model
reads both files correctly.

### Moving

1. Collect every ticked item in file order. If there is none, print
   `nothing to move`, exit 0 and write no file.
2. Remove the ticked items from `TODO.md`. A section other than `## Now` and
   `## Discovered` that had items before the run and has none after it leaves
   `TODO.md` too, heading and prose, and goes to `TODO_DONE.md` with its items.
   `## Now` and `## Discovered` always stay, even when empty.
3. Append the items to the end of `TODO_DONE.md`. Before each group, write the
   source section's `## ` heading if it differs from the last `## ` heading
   already in `TODO_DONE.md`. In normal use every item comes from `## Now`, so
   that heading is written once.
4. If `TODO_DONE.md` does not exist, create it with the header below.
5. Keep bytes as they are. Each line keeps its own line ending: MeshBowl's
   `TODO.md` is CRLF, craftland's is LF. Lines the script adds (header, copied
   headings) take the line ending of `TODO.md`. If a moved item lacks a final
   line break, one is added.

### Safety check, before anything is written

- Every byte removed from `TODO.md` appears in the text appended to
  `TODO_DONE.md`. The only extra bytes there are copied headings, the header of
  a new file, and a line break added as in step 5.
- Parsing the new `TODO.md` again finds no ticked item, and every open item is
  byte-identical and in the same order as before.
- On any failure: print what failed, exit 1, write nothing.

### Writing and output

- Write `TODO_DONE.md` first, then `TODO.md`, each through a temporary file and
  `os.replace`. If the run dies between the two, an item exists in both files: a
  duplicate, never a loss.
- Print one line per moved item (its first line, cut to 80 characters), then a
  total: items moved, bytes moved, new size of `TODO.md`. Short on purpose,
  because the agent reads it.
- Exit codes: 0 moved or nothing to move; 1 safety check failed; 2 no `TODO.md`.

### Header of a new `TODO_DONE.md`

```markdown
# TODO_DONE

Closed items, moved here from TODO.md word for word, newest last. Headings name
the TODO.md section an item came from. This is history, not the current truth:
when it disagrees with the code, docs/epics/ or the decision log, those win.
Search it by keyword and read only the matching item. Never read it whole.
```

An agent that looks at the top of the file sees the rule.

## Rule text

Global `CLAUDE.md`, `## Files`: the `TODO.md` bullet is replaced, and a
`TODO_DONE.md` bullet follows it.

> - `TODO.md` — open work only. `## Now`: specified, ready-to-execute work. `## Discovered`: transient raw findings awaiting brainstorming; normally empty. Create either section if it isn't there yet. An item is closed when its criteria pass and nothing is owed on it; one that waits on me stays unticked and says what it waits for. A ticked item moves to `TODO_DONE.md` at once.
> - `TODO_DONE.md` — closed items moved from `TODO.md`, word for word, newest last. History, not truth: the code, `docs/epics/` and the decision log win when they disagree. Search it by keyword and read only the matching item — never whole, never at session start.

Global `CLAUDE.md`, `## Two modes`: the status sentence names the move.

> Recording status — an outcome finished, a step done, a closed item moved to `TODO_DONE.md` — is not a write in that sense and is always fine.

`skills/autonomous-development/SKILL.md`:

- `## Start`, after the reading list: "Search `TODO_DONE.md` only when you need to
  know how past work was done (global `CLAUDE.md`, Files)."
- `## Iteration`, step 8 gains: "When a `## Now` item is closed (global
  `CLAUDE.md`, Files), tick it and run `python "${CLAUDE_SKILL_DIR}/move_done.py"`
  from the project root. Never move items by hand."

`skills/brainstorming/SKILL.md`, `### Persistence`: the `TODO.md ## Now` bullet
gains: "Before writing it, search `TODO_DONE.md` for related past items — the same
files, the same decision numbers — and keep the new item consistent with them."

## Rollout

Done once by `/goal`, run from `~/.claude`.

1. Back up the global `CLAUDE.md`, `skills/brainstorming/SKILL.md` and
   `skills/autonomous-development/SKILL.md` into
   `~/.claude/workflow-backups/2026-09-29/`. `~/.claude` is not in git.
   `~/.claude/backups/` belongs to Claude Code itself, so it is not used.
2. Build `move_done.py` and its test.
3. Apply the rule text above.
4. Run the script on MeshBowl and craftland.
5. Delete `.claude/skills/autonomous-development/` in both projects, and
   `.claude/skills/` if it is then empty. Both copies are tracked in git, so the
   deletion can be undone. On this computer the global skill already wins over
   them: the Claude Code skills docs rank personal skills over project skills.
6. Commit nothing in either project. The owner reviews and commits.

Precondition for step 4: no other session is working in either project.
MeshBowl has uncommitted `TODO.md` and `decision-log.md` changes from 2026-09-29;
the move must keep them.

## Testing

`test_move_done.py` beside the script: standard-library `unittest`, run with
`python test_move_done.py`. Small synthetic fixtures, one case each:

1. Every ticked item moves; open items stay byte-identical and in order.
2. Nothing ticked: no file is written, exit 0.
3. A second run is a no-op.
4. CRLF stays CRLF and LF stays LF; a new `TODO_DONE.md` takes the line ending
   of `TODO.md`.
5. `## Now` and `## Discovered` survive when empty.
6. An extra section emptied by the run leaves `TODO.md`; its heading and prose
   land in `TODO_DONE.md`.
7. A heading is written to `TODO_DONE.md` only when the source section changes.
8. `[X]` counts as ticked; `[ ]` items and plain `## Discovered` bullets never
   move.
9. A forced safety-check failure exits 1 and writes nothing.
10. A ticked item on the last line of the file, with no final line break, moves
    intact.

Rollout acceptance, on the real files:

- MeshBowl: 13 items move; `TODO.md` drops from 40.6 KB to about 14 KB and stays
  CRLF.
- craftland: 24 items move; `TODO.md` drops from 46.1 KB to about 12 KB.
  `## Owed before moving on` and `## Phase 4.5 build order (steps 3–9)` leave
  `TODO.md`. `## Now` stays, holding only its intro text.
- In both: no ticked item remains; every open item and every `## Discovered`
  entry is byte-identical; a second run prints `nothing to move`.
- `git status` in each project shows only `TODO.md`, the new `TODO_DONE.md`, the
  deleted skill copy, and what was uncommitted before the run.

Counts and sizes are as of 2026-09-29. If the files change before the run, the
ticked items present at run time decide the counts.

## Ruled out

- Deleting closed items and relying on `CHANGELOG.md` and git history: loses the
  searchable archive the owner wants for consistency (D1).
- Moving items by hand or by line-number shell commands (D3).
- A hook that blocks full reads of `TODO_DONE.md`: not needed yet (D4).
- Rewriting items on the way out: no summaries, no date lines, no trimming of
  long reports.
- Changes to `CHANGELOG.md`, the decision log, `PLAN.md`, or craftland's extra
  `TODO.md` sections, beyond removing the ones the move empties.

## Risks

- An agent reads `TODO_DONE.md` whole. The rule and the file header say not to.
  If it happens, add a guard.
- Old status text in an archived item looks current. `TODO_DONE.md` is history by
  rule, and its header says so.
- An item continued at column 0 by mistake would be split: its first part moves,
  the rest stays in `TODO.md` as loose text. Neither file has one today;
  `--dry-run` shows what would move.
- The script needs Python. This computer has 3.13.
- Cloud sessions and routines don't load `~/.claude/skills/`. With the project
  copies gone (D2), `autonomous-development` exists only in local sessions.
