# Fable for design sessions on a Max plan

Designed, built and checked live 2026-12-19. Decisions D152–D157 in [decision-log.md](decision-log.md).

This file changes the effort options of [auto-loop-unattended](auto-loop-unattended.md)
and the review effort of [review-effort](review-effort.md). Where they differ, this file
wins.

## Why

- The owner now has a Max plan, and Fable is open to the owner's login.
- Fable is the strongest model. Designs are where quality matters most and the work is
  smallest: about a third of a loop run's plan use.
- On Pro the plan is small, so the loop keeps Opus there.
- Today every loop session runs on the owner's default model. `/model` saves its choice
  as that default, so one `/model fable` by hand would quietly move all loop builds to
  Fable.

## What the owner chose

| Step | Pro, or plan unknown | Max |
|---|---|---|
| Build (`/goal`) | Opus, `medium` | Opus, `medium` |
| Triage | Opus, `medium` | Opus, `medium` |
| Design | Opus, `high` | Fable, `medium` |
| Review of a design | Opus, `xhigh` | Fable, `high` |

- Triage moves from `high` to `medium` on every plan (D153).
- On Pro everything else stays as before.
- Every session names its model, whatever the owner's default is (D154).
- Sessions the owner starts by hand do not change. The owner picks their model (D154).

## The plan

At its start, before the probe, the script reads the plan tier from Claude Code's own
config file: `~/.claude.json`, key `oauthAccount` → `organizationRateLimitTier`. No model
call, no tokens. On the owner's login on 2026-12-19 it reads `default_claude_max_5x`.

- A tier whose text holds `max`, in any case, is a Max plan.
- Any other text is not.
- A missing file, broken JSON, a missing key, or a value that is not text: the plan is
  unknown. The run goes on as on Pro.
- When the start probe finds no plan numbers, the plan is unknown too, whatever the
  file says. A login with an API key has no plan numbers and bills real dollars, and
  the file can still hold the tier of an earlier login (D156).
- The run reads the tier once, at its start, and keeps it to its end. Sessions resume
  only inside one run, so no session can change its model.

Not usable: `claude auth status`. On the same login, the same day, it reported
`subscriptionType: pro` and `planTier: pro`, while the plan was Max 5x and Fable answered.

## Models and efforts

- The script passes `--model opus` or `--model fable` to every part of every session:
  the start, the review part after the pause, a part resumed after a cut of the 5-hour
  limit, and a part resumed with an `--ask` answer. A part never changes the model of its
  session: a switch writes the whole context into the cache of the new model again, and
  Fable's reasoning is lost to another model.
- The start probe stays on `haiku`.
- `--b-effort LEVEL`, when given, sets triage and designs, as before. When not given,
  each takes its default from the table.
- `--r-effort LEVEL`, when given, sets the review, as before. Default from the table.
- `--b-effort high` on a Max plan has two more effects, both by the rules above: triage
  runs at `high` too, and the design effort equals the review effort, so the review
  starts at once, with no pause.
- `--g-effort` is unchanged.
- The pause before a review works as before: it happens when the review effort differs
  from the design effort. With the Max defaults, `medium` and `high`, it does.
- No new option. No fallback model: when Fable is busy, the session fails, as an Opus
  session does today.

Help texts:

- `--b-effort`: `the effort of triage and design sessions: <levels> (default: triage
  medium; designs high, on a Max plan medium)`
- `--r-effort`: `the effort of the review in design sessions: <levels> (default: xhigh,
  on a Max plan high)`

## Lines

The run-start lines, Max plan:

```
Run started in MeshBowl. ...
Plan tier: default_claude_max_5x, so designs use Fable.
Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Fable at effort medium. Reviews use Fable at effort high.
Plan used now: 5-hour 12%, week 31%.
```

On Pro the second line is `Plan tier: default_claude_pro, so all sessions use Opus.`,
and with no tier `Plan tier: unknown, so all sessions use Opus.`

A session's start line names its model before its effort:
`Session 1 started: triage of 2 new queue entries. Opus, effort medium, up to 30 minutes.`

The review line names it too: `Session 2 starts its review on Fable at effort high.`
The warning of a review without the pause stays as it is.

The report's token units stay a count of tokens. They do not weigh the model: a Fable
token costs the plan about twice an Opus token. The plan use in percent shows the real
cost.

## Sessions by hand

No change in the workflow. Tested 2026-12-18 with a throwaway skill that named `haiku`
and `low` in its front matter, run on Sonnet at `high`: its own turn ran on Haiku at
`low`, and the next prompt in the same session ran on Sonnet at `high` again. A skill's
model lasts one turn. A brainstorming session has many turns, and its real design work
is in the later ones.

The owner picks the model. `claude --model fable --effort medium` sets it for one
session only; `/model` and `/effort` also save it as the default for new sessions. The
loop no longer reads that default.

## Effort levels

Not measured here: almost every past session ran at `high` (designs, triage) or `medium`
(builds). Anthropic's docs, read 2026-12-18:

- `medium`: less thinking. On long multistep tasks Fable sometimes ends a turn before
  the work is done, more often at `low` and `medium`.
- `high`: Fable's default. Most of the gain in quality is already present there.
- `xhigh`: for the hardest long-running work, with meaningfully more tokens than `high`.
- `max`: slower and costlier than `xhigh`, often for only a small gain. Not used.

## Cost

Measured 2026-12-18 from the session logs of the loop on this machine, Opus 5.5, in
dollars at API prices as a stand-in for plan use:

| Session | Count | Median | Cache writes | Cache reads | Output |
|---|---|---|---|---|---|
| Design, `high` | 48 | $1.50 | 43% | 19% | 38% |
| Triage, `high` | 28 | $0.40 | 61% | 15% | 24% |
| Build, `medium` | 99 | $1.17 | 44% | 29% | 27% |

- By share of a run: builds about 60%, designs about 34%, triage about 6%.
- Prices per million tokens: Fable 5.2 input $8, 1-hour cache write $16, cache read
  $0.20, output $40. Opus 5.5 is half of that, with the same cache read price. Sonnet 5.5
  is half of Opus.
- The same design work on Fable: about 1.8× Opus, because cache reads are a small share.
- Estimate, not measured: at `medium` a Fable design uses 1.4–1.8× an Opus design at
  `high`, and a whole run 15–25% more plan. From the shares above: cache writes double
  (0.86), cache reads stay (0.19), and output doubles times r (0.76 × r), where r is
  Fable's output at `medium` over Opus's at `high`. With r from 0.5 to 1.0 that is 1.4
  to 1.8. Nothing here measures r. Triage at `medium` saves a little of it back.

## Ruled out

- Fable in the skill's front matter (D154): it lasts one turn, the turn that only reads
  files and asks the first question. Each switch writes the context into another
  model's cache: about 50,000–100,000 tokens per session, an estimate. It also cannot
  tell Pro from Max.
- A launcher command for sessions by hand (D154): the owner keeps choosing by hand.
- Sonnet for builds: the largest saving, about half of 60% of a run, but no measured
  quality. The owner keeps Opus.
- A Fable probe to test access (D155): it costs plan use on every run and does not tell
  the plan size.

## Risks

1. Fable at `medium` can end a long turn early. A loop design session is one long turn;
   ended without its `AUTO DESIGN` line, it fails, and one failed session stops the
   whole run. The live check cannot rule this out: its design is short, and early ends
   come on long tasks. Only real runs show it. The owner's lever is `--b-effort high`.
2. The tier is an undocumented field. A new Claude Code version may rename it; then the
   run says `Plan tier: unknown` and uses Opus, as on Pro.
3. The tier in the file can be old. After a downgrade from Max it may still hold `max`;
   the first design then fails on Fable, and the run stops. No check without a model
   call.
4. The cost numbers above for Fable are estimates. The live check measures one small
   design, not a real one.
5. The first Fable design of a run can pass the week line by a little: the loop takes a
   session's likely plan use from earlier sessions of the run, and no Fable design has
   run yet.
6. Triage at `medium` is not measured: all 28 measured triage sessions ran at `high`.
   Jev still checks each light decision, and `--b-effort high` brings the old level
   back.

## Testing

Unit tests in `skills/brainstorming/test_auto_loop.py`, with the stand-in for `claude`
and a config file in a scratch folder:

- The tier: Max 5x and Max 20x texts are Max; `default_claude_pro` is not; a missing
  file, broken JSON, a missing key and a number are unknown.
- A Max tier in the file and a probe with no plan numbers: the plan is unknown, and
  every session uses Opus.
- The defaults of all four steps on Max and on Pro; `--b-effort` and `--r-effort` win
  over them on both.
- Every command has `--model`: a build, a triage, both parts of a design, a part
  resumed after a cut, a part resumed with an `--ask` answer; all parts of one session
  have the same model.
- The pause: on with the Max defaults; off with `--b-effort high` on Max.
- The lines of "Lines", word for word.

## The live check

One run on the toy project below, on the Max plan: `auto_loop.py 1 --review 0.01`. It
passes when:

1. The run-start lines name the tier and the four models and efforts of "Lines".
2. The design session's log names a Fable model, an id that starts with `claude-fable-`,
   in every reply. Its first part runs at `medium` and its review part at `high`: the
   `effort` of `output_config` in the log.
3. The session ends with its normal `AUTO DESIGN` line.
4. The Skeptic helper's own log names a Fable model in every reply.
5. The epic gets the session's tokens by type, its units, its plan use and the time of
   each part, and the helper's tokens from its own log.

The check proves the mechanics: the tier, the models, the efforts and the pause. It does
not prove that Fable at `medium` finishes a long design ("Risks", 1).

If the session ends without its end line, or the helper runs on another model, change
no code: stop and report it to the owner with the numbers.

**The toy (D157).** A new git folder in the scratch directory, from the first commit of
run 1's toy (`%TEMP%\fable-live\toy`, commit `c831d0f`), with two lines changed:

- `README.md`: ``Run `python main.py`. It prints `Hello, world`.``
- the one `## Discovered` entry of `TODO.md`: ``- [phase 1] [owner] The README promises
  the output `Hello, world`, and `main.py` prints `Hello`. Nothing says which text is
  right.``

`## Now` stays empty, so the one session is the design. This is the toy of the
review-effort check ([review-effort](review-effort.md), "The live check"); its folder
there is no longer a git repo. The entry is a real defect, so its fix changes the README
or `main.py`, and a decision that changes something gets the review. It changed
something in the triage test of 2026-10-05 and in the review-effort check of 2026-10-27,
which reviewed it. If run 2 still parks, or `judge.py` answers `wait`: no third run;
stop and report to the owner.

Run 1 used the toy of auto-loop's Part 5. Its entry describes a function that `main.py`
does not have, so every run parked it: 2026-10-07, 2026-10-26 and run 1.

**Run 1, 2026-12-19: conditions 2 and 4 could not hold.** One run, exit code 0. The toy
of auto-loop's Part 5 had an empty `## Now`, so the one session was the design.

- Condition 1 held: the run-start lines and the session start line match "Lines" word
  for word.
- Condition 3 held: the session ended with `AUTO DESIGN parked D2: ...`.
- All 10 replies name `claude-fable-5-2`, every `effort` in the log is `medium`.
- `judge.py` answered `review 0.09`. The session started no review and no helper: its
  decision changes nothing (`main.py` is one line, so the finding did not match the code),
  and step 4 of `auto-design.md` gives such a decision no review. So there was no review
  part at `high` and no helper log.
- Numbers: 29 seconds (08:51:12 to 08:51:41 UTC), one part. Tokens from the log: input 10,
  cache writes 34,230, cache reads 127,020, output 2,522. The report: 114,495 units, the
  probe included. Plan use: 5-hour 8% to 10%, week 1% to 1%.
- Session log: `~/.claude/projects/C--Users-taleq-AppData-Local-Temp-fable-live-toy/65b643d8-0730-45d3-a307-171a81db1de9.jsonl`.

**Run 2, 2026-12-19: every condition holds.** One run on the toy of D157
(`%TEMP%\fable-live\toy2`, first commit `505214e`), exit code 0.

- Condition 1 held: the run-start lines and the session start line match "Lines" word
  for word, and so does the review line `Session 1 starts its review on Fable at effort
  high.`
- Condition 2 held: all 9 replies of the session name `claude-fable-5-2`. The first part
  sent 6 requests at `medium` and ended with `AUTO DESIGN review docs/epics/greeting-text.md`.
  The run resumed it with `review it`; the second part sent 5 requests at `high`.
- Condition 3 held: the session ended with `AUTO DESIGN decided D2: main.py will print
  exactly Hello, world ...`. It wrote D2 and one `## Now` item (commit `24e4b42`).
- Condition 4 held: the Skeptic helper's 2 replies name `claude-fable-5-2`, at `high`.
- `judge.py` answered `review 0.12`.
- Condition 5, the numbers. Tokens from the logs:

  | Part | Time (UTC) | Replies | Input | Cache writes | Cache reads | Output |
  |---|---|---|---|---|---|---|
  | Design, `medium` | 09:00:36–09:00:58, 22 s | 5 | 10 | 18,352 | 141,800 | 1,988 |
  | Review, `high` | 09:00:59–09:02:18, 79 s | 4 | 10 | 9,424 | 143,146 | 4,706 |
  | Helper, `high` | 09:01:10–09:01:42, 32 s | 2 | 4 | 16,908 | 16,151 | 2,702 |

  The report: 138,168 units for the run, the probe included. The report counts no
  helper calls, so the helper's 35,765 tokens are not in it. Plan use: 5-hour 11% to 14%, week
  1% to 2%. The item expected 150,000–400,000 units; this small design used less.
- Session log: `~/.claude/projects/C--Users-taleq-AppData-Local-Temp-fable-live-toy2/2bb0086e-818a-4482-a682-a9c3d79ac02c.jsonl`,
  helper log in its folder, `subagents/agent-a74c8f37f5dec206b.jsonl`.

## The review of this design

Reviewed 2026-12-19: REVISE (D156). The Skeptic helper used 24,694 tokens and brought 10
objections; the designer added 2. The owner agreed with every proposed verdict. Changed
by the review: the probe rule of "The plan"; the `--b-effort high` note; the cost
estimate; risks 1 and 3–6; conditions 2, 4 and 5 of the live check. The objections and
their outcome are under D156 in the decision log.
