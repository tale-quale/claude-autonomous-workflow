# craftland's `TODO.md` gets the two standard sections

One-time reshape of `C:/Users/taleq/Documents/craftland/TODO.md`. Decisions:
[decision-log.md](decision-log.md), D33–D34. Steps: `TODO.md ## Now`.

## Why

The global `CLAUDE.md` defines two sections, `## Now` and `## Discovered`. `/goal`
executes only what `## Now` specifies. Measured 2026-10-03, craftland's `TODO.md`
(12.0 KB) has an empty `## Now` and 16 open items in 5 other sections:

| Section                          | Open items |
|----------------------------------|-----------:|
| The Gear Store — build order     | 6          |
| Decisions needed                 | 1          |
| Small, unblocked                 | 3          |
| Networking — DEFERRED            | 2          |
| Tests to keep green              | 4          |

So `/goal` in craftland either finds nothing to do, or takes items nobody checked
as ready. MeshBowl and this repo use the two standard sections only.

## Result

craftland's `TODO.md` has exactly two `## ` headings: `## Now`, then
`## Discovered`. The file header (the lines above `## Now`) stays as it is.

### `## Now`

All prose sits in the intro, above the first item. The move script
([todo-done-split](todo-done-split.md), "Item model") reads loose column-0 text
between items as not part of any item, so none may stay there.

The intro, word for word:

```markdown
## Now

Specified and ready to execute. Order: the Gear Store stages 1–6, then networking.
**Networking is deliberately last** (owner, 2026-09-06 — solo gameplay comes
first); this overrides "earliest phase first" for its phase-2 items.

**The Gear Store** is the next major feature
([D64](docs/epics/decision-log.md#d64)). Design, and what is not in this build:
[gear-store-and-inventory](docs/epics/gear-store-and-inventory.md),
[D65](docs/epics/decision-log.md#d65)–[D67](docs/epics/decision-log.md#d67). Six
stages, in order. If a stage needs a decision, that is a `/brainstorming`
handover, not a judgement call.
```

The items, in this order, each word for word as it is today:

1. Stage 1 — the spine
2. Stage 2 — earning
3. Stage 3 — paperdoll and inventory
4. Stage 4 — the store
5. Stage 5 — co-op
6. Stage 6 — content and tuning
7. [phase 2] Give `net_loopback` a rig-health gate
8. [phase 2] Run the prediction-visibility playtest — it already says it is
   owner-only, so it stays unticked and waits for the owner.

### `## Discovered`

Its intro line, the `### Earlier findings` heading and the two entries under it
stay. These six entries are added at the end, word for word:

```markdown
- [phase 4] `power_to_pace` on `GameMasterDef`: the spec says it holds it and it
  does not exist. Was an open item under "Small, unblocked" until 2026-10-03.
- [phase 4.5] The `gnoll_t2` / `gnoll_t3` display names are deliberate
  placeholders. The mob tiers have no fantasy names yet. Was an open item under
  "Small, unblocked" until 2026-10-03.
- [phase 3] The 20-minute desync soak never ran. The loopback harness runs 12 s
  per pass; Phase 3's criterion said 20 minutes. Was an open item under "Small,
  unblocked" until 2026-10-03.
- [phase 4.5] Amplifier pickup shape: decided (owner, 2026-09-04) that loot gains
  a kind byte, so a client can draw an amplifier differently from gear; about
  20 B on a 1164 B snapshot. Not built. No Gear Store stage touches the loot
  path. It changes the snapshot, so it is netcode work.
- [phase 2] `bash tools/net_loopback.sh 4` is red at 4 clients on the `worst < 40`
  bound, green at 1 and 2 clients. Noted under "Tests to keep green" until
  2026-10-03.
- [phase 4.5] The old networking intro named a netcode/sim review under "Owed
  before moving on" that gates committing Phase 4.5. `TODO.md` no longer has
  that section; its items are in `TODO_DONE.md`.
```

### What leaves the file

- The headings `## The Gear Store — build order`, `## Decisions needed (blocking
  the steps above)`, `## Small, unblocked`, `## Networking — DEFERRED, do these
  last`, `## Tests to keep green`.
- The Gear Store intro and its "Not in this build, deliberately" paragraph.
  `docs/epics/gear-store-and-inventory.md:183-186` already holds that list
  (checked 2026-10-03).
- The networking intro. Its ordering rule is in the new `## Now` intro; its last
  sentence is the sixth new `## Discovered` entry.
- The four items of "Decisions needed" and "Small, unblocked". They become
  `## Discovered` entries: each lacks build steps or pass criteria, and
  `power_to_pace` holds an open choice.
- "Tests to keep green", all four lines. craftland's `CLAUDE.md:97-102` already
  lists the three commands and the "add a check" rule. The one fact found only
  here is the fifth new `## Discovered` entry.

## How `/goal` does it

- One read of craftland's `TODO.md`. Then targeted `Edit` calls, all sent in one
  turn. Never one `Write` of the whole file: the eight items stay in place, and
  a whole-file write would send about 3,000 output tokens for text that does not
  change.
- The file has LF line endings; the edits keep them.
- Nothing else in craftland changes: not `PLAN.md`, not the epics, not `CLAUDE.md`.
- Commit in craftland: `TODO.md` only, no push.

## Checks

1. `grep -c "^## " TODO.md` in craftland prints 2.
2. `grep -c "^- \[ \]" TODO.md` prints 8.
3. No non-blank column-0 line sits between the first `- [ ]` item and
   `## Discovered`, other than the eight item lines.
4. `python <workflow repo>/skills/autonomous-development/move_done.py` from
   craftland's root reports nothing to move and no error, and leaves `TODO.md`
   byte-identical.
5. `## Discovered` holds 8 entries: the 2 old ones and the 6 new ones.

## Cost

The owner chose a `/goal` run over an edit in the brainstorming session that
already held the file. Estimate: 10,000–15,000 extra tokens for the new session's
start-up text, this design and one more read of the file, against about 1,000
output tokens. Once.

## Not in scope

- Rewording, splitting or re-specifying any item.
- Deciding the six `## Discovered` entries. Each needs its own brainstorming in
  craftland.
- Any change to the global rules, the skills or the move script.
