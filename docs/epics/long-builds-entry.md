# Where the long-builds entry waits

Status: draft by the model, not confirmed by the owner.

Why it waits: the design review ended with REJECT, 2026-12-20. The draft changes D167,
which the owner decided the same day. The objections are at the end.

## The fact

The `[phase 8]` entry in `## Discovered` says that long builds grew past the size guide
of D119. D167 says: nothing changes in the size guide now, the entry stays, and the live
check of D162 adds its `Reads:` line. Numbers: [workflow-audit](workflow-audit.md), "Long
builds" and Part 2.

The loop starts an auto design session for every `[owner]` entry without `[draft]`, once
in every run. Until the check runs, such a session can only repeat D167. The audit's
median for one auto design on Fable is 292,000 units.

## The draft

Nothing is built. The size guide of D119 stays, and the split still waits for the check.
Only the place of the fact would change:

1. The entry leaves `## Discovered`. Part 2 of the audit epic gets its numbers of
   2026-10-27.
2. The live check's `## Now` item changes one closing rule. It no longer adds the
   `Reads:` line to the entry. It writes a new `[phase 8] [owner]` entry: "Long builds
   and the size guide of D119: the live check says `Reads: …`. Numbers:
   `docs/epics/workflow-audit.md`, Part 2."
3. The next auto design then has every fact.

## What holds today, without the draft

This session marked the entry `[draft]`. The loop skips it, so no run pays for it again.
The entry stays where D167 put it. The check's item still adds the `Reads:` line to it,
as written.

The owner's choice:

- Keep it so. After the check, delete `[draft]` from the entry, and a run designs the
  split. Delete this file then, or before.
- Or confirm the draft above.

## The review's objections

| # | Objection | Verdict |
|---|---|---|
| 1 | The place of the entry is what D167 decided; D167 also rejected "drop the entry now" | Accepted. The reason for REJECT |
| 2 | The question's return would hang on one item that has not run and can be dropped | Accepted |
| 3 | The audit epic would cite a decision the owner never saw | Accepted: that epic is unchanged |
| 4 | A triage could close a new entry without `[owner]` | Accepted: `[owner]` is in step 2 above |
| 5 | With `Reads: unclear` a design repeats D167 in every run | Rejected: an auto design ends its entry, as decided, parked or draft |
| 6 | The gain was not measured; 140,000 units was wrong | Accepted: the number is now the audit's median. The count of runs before the check is unknown |
| 7 | A `[draft]` mark was refused without a real reason | Accepted: it is what this session did |
| 8 | The October unit numbers may use another count; the entry of a phase 11 item carries `[phase 8]` | Noted, not checked |
