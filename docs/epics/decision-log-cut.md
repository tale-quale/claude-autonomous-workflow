# The decision log shrinks; agents commit

Status: confirmed by the owner 2026-10-03, after a review. Decisions:
[decision-log.md](decision-log.md), D28–D31. Steps: `TODO.md ## Now`.

## Problem

`docs/epics/decision-log.md` only grows. `skills/brainstorming/SKILL.md` step 6 says
"never delete" a decision. No rule says when to read the log, so agents read it whole.

Measured 2026-10-03, bytes / 4 as the token estimate:

| Project | Size | One whole read | Decisions | Layout |
|---|---|---|---|---|
| MeshBowl | 115,111 bytes | ~29,000 tokens | 74 | `### ADR-001 — …` under topic `##` headings |
| craftland | 116,354 bytes | ~29,000 tokens | 57+ | `## D57 — …` with `###` parts inside |
| this repo | 32,748 bytes | ~8,000 tokens | 27 | `### D27 — …` under dated `##` headings |

The weight is the reasoning text, not old decisions: MeshBowl has 6 lines with
"superseded". The epics already hold the final design.

## What changes

1. A decision shrinks to its heading and one `**Short:**` paragraph when its work is
   closed. The paragraph names the decision and the rejected options, so an agent
   does not propose them again.
2. Brainstorming writes the full decision as today, plus the `**Short:**` paragraph.
   A script does the cut later. No model writes anything at cut time.
3. The full text stays in git history. It is for the owner. Agents do not look there.
4. Agents commit by themselves. Brainstorming commits once, at its end. `/goal`
   commits once per closed item, after the cut. Nobody pushes.

No rule about reading the log is added. After the cut it is small enough to read
whole.

## The log format

A decision block is a heading of any level whose text starts with an ID. An ID is
`D<number>` or `ADR-<number>`. Whatever follows the ID — a long dash, a hyphen, a
colon — the heading counts. The block ends at the next heading of the same or a
higher level. All three layouts in the table fit this rule.

Directly under the heading, brainstorming writes one paragraph:

```markdown
### D19 — A script matches skills by keywords; no model reads the list

**Short:** A script matches skills by keywords. Rejected: a model reads the list
(400,000–900,000 tokens per search); a helper picks from the results (start-up cost).

- **Decided …** (the long text, as today)
```

After the cut, the block is the heading, the `**Short:**` paragraph and any line that
starts with `Superseded by`. Nothing else.

To supersede a decision, brainstorming adds `Superseded by D31: <reason>` to its
`**Short:**` paragraph. The decision is never deleted.

## The script: `skills/autonomous-development/cut_log.py`

`move_done.py` calls it after the move, so `/goal` still runs one command. It also
runs alone, from the project root:
`python cut_log.py [--dir PROJECT] [--dry-run] [--add-shorts FILE]`.

It cuts a decision block only when all four hold:

1. The block has a `**Short:**` paragraph. No paragraph, no cut.
2. `TODO.md` does not name the block's ID anywhere. It matches whole IDs, so `D1`
   does not match `D10`. It reads a range as all its numbers: `D28–D31` and
   `D28-D31` name D28, D29, D30 and D31. Closed items have already left `TODO.md`.
3. The block is in the last commit (`git show HEAD:docs/epics/decision-log.md`),
   word for word. The script reads both texts as bytes and compares them without
   line endings, so CRLF against LF is not a difference. An uncommitted block is
   skipped.
4. The block is longer than what the cut would leave. So a second run changes
   nothing.

Session text — the understanding summary and the assumptions between a parent
heading and its first decision — goes when every decision under that heading is
cut, and only if that text is in the last commit too. A decision that `TODO.md`
still names does not count as cut, also when it was written in short form from the
start: the session text stays until the item closes (D84). The parent heading stays, and
a line that starts with `Epic:` stays. Text above the first heading of the file is
never deleted. A heading that is not a decision, and its text, is never deleted.

Other rules:

- No `docs/epics/decision-log.md`, no git repo, or the log is not tracked: it cuts
  nothing and exits 0.
- It keeps the file's own line endings. It writes through a temp file and a rename,
  as `move_done.py` does.
- It prints one line with counts by reason, e.g.
  `decision log: cut 3; kept 2 named in TODO.md, 1 not committed, 4 without Short`.
  When the run removes session text under one or more headings, the line counts
  them too: `decision log: cut 0, 1 session text` (D84). The dry run prints the
  same count. The agent reads only that line.
- Exit codes: 0 cut or nothing to cut; 1 the file could not be written safely,
  nothing written.

`--add-shorts FILE` is for the one-time shrink. The file has one line per decision:
`<ID><tab><the Short text>`. The script puts each line under its heading as a
`**Short:**` paragraph. It cuts nothing in that mode. It writes nothing and exits 1
when a line has no tab or no text, an ID is unknown, or an ID comes twice. It lists
the decisions that got no line.

## The skill texts

`skills/autonomous-development/SKILL.md` has CRLF line endings and `skills/brainstorming/SKILL.md` has LF; keep them.

`skills/brainstorming/SKILL.md`, step 6. The `decision-log.md` bullet becomes:

```markdown
- `docs/epics/decision-log.md` — append the understanding summary, assumptions and decision log. Directly under each decision's heading write one paragraph: `**Short:** <the decision>. Rejected: <option> (<reason>); <option> (<reason>).` A script later cuts a closed decision down to its heading and that paragraph. To supersede a decision, add `Superseded by <ID>: <reason>` to its `**Short:**` paragraph; never delete the decision.
```

The `TODO.md ## Now` bullet gets one more sentence at its end:

```markdown
Name in each item the IDs of the decisions it builds; the log keeps a decision's full text while `TODO.md` names its ID.
```

A new last bullet, after the `## Discovered` one:

```markdown
- Then commit the files you wrote in this step, in one command: `git add -- <files> ; git commit -m "<message>" -- <files> ; git status --short`. Write the message from what you already know; never run `git diff` for it. Never push. If there is no git repo or the commit fails, say so in one line and go on.
```

`skills/autonomous-development/SKILL.md`, iteration step 8. Its last two sentences
become:

```markdown
When a `## Now` item is closed (global `CLAUDE.md`, Files), tick it and run `python "${CLAUDE_SKILL_DIR}/move_done.py"` from the project root; it moves the item and cuts closed decisions in the decision log. Never do either by hand; if the script reports an error, repeat its line to me and continue. Then commit the files this item changed, plus `TODO.md`, `TODO_DONE.md` and `docs/epics/decision-log.md` where they exist, in one command: `git add -- <files> ; git commit -m "<message>" -- <files> ; git status --short`. Write the message from what you already know; never run `git diff` for it. If the status still lists a file of this item, commit it the same way. Never push. If there is no git repo or the commit fails, say so in one line and continue.
```

Naming the files in `git commit` makes it take only those files. Files the owner
staged stay out. `;` works in PowerShell and in bash; `&&` does not work in
PowerShell 5.1.

`skills/find-skill/SKILL.md` keeps its "Don't commit". The global `CLAUDE.md` does
not change.

## The one-time shrink

Old decisions have no `**Short:**` paragraph, so a model must write them once. Per
project, in one session:

1. Read the log whole, once.
2. Write one file with all the lines (`<ID><tab><text>`), in one `Write` call.
3. Stop. The owner reads that file and corrects it.
4. Run `cut_log.py --add-shorts <file>`. Commit.
5. Run `cut_log.py`. Commit again.

The model never edits the log decision by decision. 74 edits would send the session
74 times.

Order: this repo first, then MeshBowl, then craftland. After step 5 in this repo,
measure the log: bytes, and tokens per decision. Write the numbers under a
"Measured" heading here. The other two projects run only after the owner sees them.

Old `TODO.md` items in MeshBowl and craftland may name no IDs. Then step 5 cuts
every decision there, also those with open work. The owner knows this.

## Measured

Bytes are measured; tokens are bytes / 4, an estimate.

This repo, 2026-10-03, 31 decisions:

| State | Size | One whole read |
|---|---|---|
| Before the shrink, full text | 38,629 bytes | ~9,700 tokens |
| With the 26 new `**Short:**` paragraphs, before the cut | 46,003 bytes | ~11,500 tokens |
| After the cut | 19,475 bytes | ~4,900 tokens |

- 29 decisions are cut. They hold 10,584 bytes: 365 bytes each on average, about 91
  tokens. The shortest is 223 bytes, the longest 523. The guess was 60 tokens.
- 2 decisions stay whole, 5,221 bytes: D31 (its item is open) and D27 (a
  `## Discovered` entry names it).
- The other 3,670 bytes are the file's intro, the session headings and the session
  text of the two sessions whose decisions are not all cut.
- With every decision cut, this log would be about 12,000 bytes, ~3,000 tokens.
- At 91 tokens per decision, the MeshBowl log would be about 6,700 tokens for 74
  decisions, not 4,000–5,000. That is still about 77% less than ~29,000.
- The cut removed the `Design: [...]` lines of four sessions. Only a line that starts
  with `Epic:` stays.

The owner saw these numbers on 2026-10-03 and chose shorter paragraphs for MeshBowl
and craftland: the decision in one sentence, each rejected option by name with a
reason of a few words, or no reason. This repo's paragraphs stay as they are.

MeshBowl, 2026-10-03, 75 decisions, shorter paragraphs:

| State | Size | One whole read |
|---|---|---|
| Before the shrink, full text | 117,094 bytes | ~29,000 tokens by bytes / 4 |
| With the 75 new `**Short:**` paragraphs, before the cut | 131,996 bytes | ~33,000 tokens |
| After the cut | 54,264 bytes | ~13,600 tokens |

- 56 decisions are cut. They hold 14,873 bytes: 266 bytes each on average, about 66
  tokens. The shortest is 137 bytes, the longest 449.
- 19 decisions stay whole, 38,932 bytes, because MeshBowl's `TODO.md` names them. That
  is 72% of the log now.
- With every decision cut, the log would be about 20,400 bytes, ~5,100 tokens.
- Bytes / 4 is too low for this log. The read tool counted 42,530 tokens for the full
  text of 116,450 bytes, 2.7 bytes per token: the log quotes Russian text. The
  `**Short:**` paragraphs are English, so bytes / 4 fits the cut decisions better.
- The owner committed the lines file in MeshBowl before the run, so its deletion is a
  third commit there.

craftland, 2026-10-03, 67 decisions and `D24b`, shorter paragraphs:

| State | Size | One whole read |
|---|---|---|
| Before the shrink, full text | 116,354 bytes | ~29,000 tokens |
| With the 67 new `**Short:**` paragraphs, before the cut | 130,012 bytes | ~32,500 tokens |
| After the cut | 47,717 bytes | ~11,900 tokens |

- 57 decisions are cut. They hold 15,025 bytes: 264 bytes each on average, about 66
  tokens. The shortest is 126 bytes, the longest 375.
- 10 decisions stay whole, 30,727 bytes, because craftland's `TODO.md` names them.
- The other 1,965 bytes are the file's intro and `D24b`. The script does not read
  `D24b` as an ID, so it stays whole.
- With every decision cut, the log would be about 19,700 bytes, ~4,900 tokens.
- The cut removed 57 of the 68 `<a id="d…"></a>` lines. The owner chose this on
  2026-10-03 over a script change that keeps them: the logs are not read by hand, so
  anchor links are not used. The other 11 anchor lines were then deleted and 278 links
  in craftland's `docs/epics/` lost their `#d…` part. The log is 47,287 bytes after
  that. `PLAN.md`, `TODO.md` and `CHANGELOG.md` there still hold 73 such links.

## Cost (estimates from bytes, not measured)

- Per session: 0 tokens. Nothing new loads at session start.
- Per `/brainstorming` load: about +170 tokens of skill text. Per `/goal` load:
  about +110.
- Per decision written: about 40–60 output tokens for the `**Short:**` paragraph.
- Per cut: 0 model tokens for the work; one printed line.
- Per commit: 400–600 new tokens with the status lines, plus one more turn read
  from cache. The commits save no tokens; the owner wants them so that he does not
  commit by hand.
- One-time shrink: MeshBowl and craftland about 29,000 tokens read and 4,000 written
  each; this repo about 8,000 read and 1,500 written.
- Gain: a whole read of the MeshBowl log drops from ~29,000 to 4,000–5,000 tokens
  (74 decisions × about 60 tokens). The 60 is a guess until the measurement above.

## Testing

`skills/autonomous-development/test_cut_log.py`, one test per case, in temp git
repos:

- A closed, committed decision with a `**Short:**` paragraph is cut to two parts.
- A decision named in `TODO.md` stays whole. `D1` in `TODO.md` does not protect `D10`.
- A range in `TODO.md`, with a long dash and with a hyphen, protects every number in
  it.
- A decision without `**Short:**` stays whole.
- An uncommitted or changed decision stays whole.
- A CRLF working file against an LF commit is still cut, and stays CRLF.
- A second run changes nothing.
- A `Superseded by` line after a blank line stays.
- The session text goes only when every decision under the heading is cut and the
  text is committed; the `Epic:` line stays.
- Decisions written in short form and named in `TODO.md` keep their session text;
  the same log loses it when `TODO.md` no longer names them, and the line then says
  `cut 0, 1 session text`.
- A heading `### D12 - …` with a hyphen is a decision and is not deleted as session
  text. Text at the top of the file stays.
- All three layouts: `### D27` under `## <date>`, `### ADR-001` under `## <topic>`,
  `## D57` with `###` parts inside.
- No log, no git repo, untracked log: nothing written, exit 0.
- `--add-shorts`: lines land under the right headings; a line without a tab, an
  unknown ID and a double ID each write nothing and exit 1; a decision without a
  line is listed.
- `--dry-run` writes nothing.
- `move_done.py` runs the cut and prints its line.

The skill texts are checked by eye against this file.

## Ruled out

- An archive file for the long text (`decision-log-done.md`): a second file to keep,
  and git already holds the text.
- The log as a search-only archive: agents would lose the rejected options.
- Deleting old decisions whole: an agent may propose a rejected option again.
- Writing only the short form from the start: the full reasoning would never reach
  git.
- A model that writes the short line at cut time: it must read the log to do it.
- A cut on the owner's command only: the log grows until the owner remembers.
- Push by the agent: hard to undo, and the cut needs only a local commit.
- A commit hook: it fires on every stop and cannot write a message with meaning.
- Two commits around the cut in `/goal`: the brainstorming commit already holds the
  full text.

## Risks

- A `## Now` item that does not name its decision IDs, or loses them when it is
  reworded: the full text is cut while the work is open. The epic still holds the
  design.
- A stray ID in `TODO.md` keeps a decision whole. That errs to the safe side.
- Old projects have decisions that are accepted but not built, with no open item.
  The one-time shrink cuts them too.
- A wrong `**Short:**` paragraph hides a rejected option from agents. The full text
  is in git, but only the owner looks there.
- Assumptions of a session go with the cut. A lasting limit belongs in the epic.
- A reopened item finds only the short form. `/goal` never changes a decision; a
  changed one goes through brainstorming, which writes a new paragraph.
- If the brainstorming commit fails, its decisions stay whole until the next `/goal`
  commit, which always names the log.
- `/goal` leaves an unfinished item uncommitted when the session ends. That is meant:
  no half-done commits.
- This replaces D9 ("only the owner commits") in every project that uses the skills.

## Review, 2026-10-03

One Skeptic helper, on the owner's request: 33,489 tokens (measured). Verdict:
REVISE, then accepted by the owner. The objections and their outcome are in the
decision log under D28–D31.
