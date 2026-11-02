# What waits for the owner: a short list, and answers during the run

Decisions: D144 (the list), D145 (`--ask`). Phase 7.
Confirmed by the owner, 2026-11-01.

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
