# Workflow audit

An audit of the whole workflow on real session logs, 2026-12-20, the changes the owner
chose from it, and their review. Decisions: D161–D168 in [decision-log](decision-log.md).
Phase 11.

Three parts get built: the live check with the cache switch (Part 3), nine skills
(Part 4) and the review's roles file (Part 5). The review dropped Parts 1 and 6. Part 2
waits for the live check.

## Why

The owner asked for a full audit: faster development, fewer tokens with no loss of
quality, and the most exact designs. The audit measured before it proposed. A unit is the
loop's weighted token count (`WEIGHTS` in `auto_loop.py`: input 1, cache read 0.1, cache
write 2, output 5). "Without reads" is the same count with cache reads at 0.

## What was measured

Throwaway scripts read the session logs in `~/.claude/projects/` and the loop reports in
`~/.claude/auto-loop-reports/`. They are not kept. 306 sessions since 2026-10-26, 127.7
million units with helpers.

| Session | Count | Calls | Start-up text | Largest context | Units | All units |
|---|---|---|---|---|---|---|
| Headless build, Opus | 142 | 24 | 23,400 | 75,900 | 319,000 | 60.8 M |
| Auto design, Opus | 48 | 22 | 29,700 | 94,400 | 435,000 | 21.9 M |
| Auto design, Fable | 25 | 13 | 31,100 | 78,300 | 292,000 | 7.3 M |
| Auto triage, Opus | 45 | 7 | 29,600 | 45,700 | 110,000 | 5.3 M |

Calls, start-up text, largest context and units are medians. Review helpers add 23% to
the auto designs.

The shares below come from a recount for the review: 146 headless builds, 59.5 million
units, 31.5 million without reads.

**Long builds.** 36 builds grew past 100,000 tokens of context. They used 56% of all
build units, and 51% without reads. In a second count, long builds closed an item as
often as normal ones: 23 of 34 (68%) against 69 of 104 (66%). 17 of the 34 changed more
than 4 code files. 26 of the 34 ran live tools (docker, nuclei, ZAP, godot and others)
5 times or more.

**Builds that close nothing.** 44 builds ended with `AWAITING USER DECISION` and no
`Done:` line: 25% of all build units, 24% without reads.

- 27 of them had 12 calls or fewer and found nothing to build: 3% of build units, 4%
  without reads, about 55,000 units each. The reports since November hold 37 sessions
  that ended waiting in under a minute: 7 as the first session of a run, 30 later. Why
  each one started was not counted.
- 17 worked longer: 22% of build units, 20% without reads. Their `Asks:` lines:
  - 8 stopped on how an outside tool behaves: a test site that drops TLS handshakes
    (2 builds), nuclei's exclude list, nuclei's automatic scan, ZAP's packets, ZAP on
    names (2 builds), the `-R` flag of testssl.sh.
  - 5 needed the owner or his machines: a verdict on picture sheets, the scan VPS (2), a
    terms page the session could not open (2).
  - 3 met a gap in the project's own design or plan, and 1 held no real question.

  A check at design time could have caught 2 or 3 of the 8: the `-R` flag, the automatic
  scan, perhaps the exclude list. For the exclude list the project's design had already
  planned a check (outer_audit_tool, D35 and D36).

**Start-up text.** A headless build started with 22,300 tokens in November and 26,300 in
December. The projects differ, so part of the growth is their own files. Ten skills
joined the skill list after the cleanup of D38; their descriptions hold about 1,500
tokens (an estimate from one session's list).

**The review's reading.** The 73 auto designs read
`~/.claude/skills-archive/multi-agent-brainstorming/SKILL.md` 56 times, 1,729 tokens
each, only for the four roles: at most 0.4 million units, 0.3% of all.

**What the plan limit counts.** 210 loop sessions have a `Plan used` number before and
after them in a report. A fit of the 5-hour points against the tokens of each session, in
three groups (Opus in November, Opus in December, Fable in December):

- The best weight of a cache read is 0 in all three groups, and the error grows with each
  higher weight (Opus, December: 2.7 points at 0, 3.5 at 0.1). So cache reads seem to
  count almost nothing toward the limit. The loop counts them at 0.1.
- The weight of a cache write cannot be told: 1, 2 and 3 fit almost equally well.

**A 5-minute cache, replayed.** A session writes to the 1-hour cache; its helpers already
write to the 5-minute cache. A gap of more than 5 minutes between two calls would lose
the context that the next call reads. Counted without reads, by session type:

| Type | Sessions | Written, 1-hour | Gaps | Lost | Break-even | Price list holds | Both count the same |
|---|---|---|---|---|---|---|---|
| Build | 146 | 9.43 M | 22 | 2.05 M | 1.22 | 14% less | 13% more |
| Design | 76 | 5.66 M | 11 | 0.48 M | 1.09 | 17% less | 5% more |
| Triage | 48 | 1.50 M | 2 | 0.03 M | 1.02 | 27% less | 1.5% more |

"Break-even" is how many times more a 1-hour write must count than a 5-minute write for
the two caches to cost the same. The price list gives 1.6 (2 against 1.25). The installed
Claude Code (2.1.353) holds the name `FORCE_PROMPT_CACHING_5M`.

**What works well.** Triage is cheap. The decision log is read in parts, about 1,500
tokens a read. Re-writes after an idle hour are 1–4% of headless units.

## Part 1 — No rule for outside tools (D161)

Not built. The first design gave brainstorming a rule: check how an outside tool behaves
before the design is written. The review dropped it:

- The numbers above: a check could have caught 2 or 3 of the 17 builds.
- The rule saves about as many tokens as it costs, about 1 million units each way in two
  months (an estimate).
- An unattended design session would judge by itself which targets it may run a tool
  against. A project's tests can name a public site.

## Part 2 — The split of long builds waits (D167)

Nothing is built. The `[phase 8]` entry in `## Discovered` holds the numbers above. If
cache reads count nothing, a long build costs by its new text and output, like any other
work, and a split adds a session start of about 100,000 units (an estimate). The live
check of Part 3 adds its result on reads to that entry.

## Part 3 — The live check and the cache switch (D162, D163)

### The check

It runs once and cannot be repeated cheaply, so every step is fixed.

**Setup.** An empty temporary folder outside the repo, PowerShell, nothing else running
on the plan. All runs stay inside one 5-hour window: if the window resets in less than 40
minutes, wait for the reset first.

- One word list: the words of this repo's `docs/epics/*.md`, repeated until the text has
  530,000 characters. That is about 120,000 tokens. Each prompt is a new random order of
  the same list, so the prompts are equal in size and no run reads another run's prompt
  from the cache.
- An Opus run: `claude -p --model opus --effort low --output-format stream-json
  --verbose`, the prompt on standard input.
- A probe: `claude -p "Reply with the word ok." --model haiku --output-format stream-json
  --verbose`. It brings the 5-hour number: `utilization` of the five-hour window in its
  `rate_limit_event` lines, as `auto_loop.py` reads it. Wait 60 seconds before each probe.

**Order.** Probe, A1, probe, A2, probe, B1, probe, B2, probe, C, probe: five Opus runs and
six probes. The points of a run are the number of the probe after it, less the number of
the probe before it.

| Run | Cache | Prompt | Then |
|---|---|---|---|
| A1, A2 | the default (1 hour) | the whole list, then "Reply with the word ok." | nothing |
| B1, B2 | `FORCE_PROMPT_CACHING_5M=1` | the same | nothing |
| C | the default | half of the list, then the step rule below | 40 steps |

Run C's step rule: "Run `python step.py start`. Each run prints the next command. Run it,
one command per turn, until one prints DONE. Then reply with the word ok." `step.py` is a
throwaway script in the temporary folder. It holds 40 random words; given the right word
it prints the command with the next word, and after the last one `DONE`. So the model
cannot pack the steps into one call. The run may use only that command.

**From each run:** its points; the tokens written to the 1-hour cache and to the 5-minute
cache, the tokens read and the output, all from its `result` event; and the tokens read
and written by its first call.

**Writes.** p(A) = the points of A1 and A2 ÷ the tokens they wrote. p(B) the same for B1
and B2. ratio = p(A) ÷ p(B). `Writes: yes` when all of these hold:

1. The ratio is 1.3 or more.
2. A1 and A2 differ by at most 2 points, and B1 and B2 too.
3. At most 10% of the tokens that B1 and B2 wrote went to the 1-hour cache.
4. The first call of B2 read at least as many tokens as the first call of A2, less 3,000.
   Otherwise the switch would write the start-up text again in every session.
5. All five runs ended normally, none met the session limit, and the window did not
   reset.

In every other case `Writes: no`, with the rule that failed. Stop the check at the first
run that reports the session limit.

Why 1.3: the two likely results are 1.6 (the price list) and 1.0 (both count the same),
and 1.3 lies between them and above every break-even of the table. With whole percents
and this order, rounding alone gives a wrong `no` in about 2 of 100 checks and a wrong
`yes` in fewer than 1 (worked out, not measured).

**Reads.** E0 = (the tokens run C wrote + 2.5 × its output tokens) × p(A): what the run
costs if reads count nothing. E1 = the tokens run C read × 0.05 × p(A): what its reads
cost at the loop's weight of 0.1.

- `Reads: count` when the points of C, less E0, are E1 ÷ 2 or more.
- `Reads: do not count` when they are less.
- `Reads: unclear` when run C failed, read fewer than 3,000,000 tokens, E1 is under 4
  points, or rule 2 or 5 failed for the A runs.

**Cost.** About 25–35% of one 5-hour window, once (an estimate). The owner agreed to the
five Opus runs and the six probes.

**The result** goes into this file, under "The check's result": every number, the ratio,
the line `Writes: yes` or `Writes: no`, and the `Reads:` line. The `Reads:` line also
joins the `[phase 8]` entry. No script and no file of the check stays in the repo.

### The switch

Built only after `Writes: yes`. `auto_loop.py` sets `FORCE_PROMPT_CACHING_5M=1` in the
environment of every session it starts and resumes. A run with `--ask` keeps the 1-hour
cache: an answer may come after up to 50 minutes (`ASK_MINUTES`), and the session must
find its cache then (D145). The manual gets one line.

After `Writes: no` the item closes with no change, and the note "not built: the rule of
D163 did not hold".

The check runs on Opus. The switch also covers Fable sessions: the design assumes that
the plan counts the two caches alike for every model.

Edge cases: a session that the 5-hour limit cuts loses its cache with either setting. The
review of a design resumes at once, inside 5 minutes; while its helper works, the main
session may lose its cache, and the replay counts those gaps.

## Part 4 — Nine skills become slash-only (D164)

In `~/.claude/settings.json`, `skillOverrides` gets nine keys with the value
`"user-invocable-only"`, written as the session's skill list prints them:

`anthropic-skills:android-widget-builder`, `anthropic-skills:built-in-browser`,
`anthropic-skills:chrome-browser`, `anthropic-skills:computer-use`,
`anthropic-skills:deep-research`, `anthropic-skills:iphone-widget-builder`, `ship-local`,
`steward`, `eval-builder`.

The owner can still type each one. `claude-approvals` stays listed: its description tells
a session to load it before an edit to a Claude Approvals policy file, and such an edit
can let changes merge unreviewed.

The check: two headless Haiku runs in one empty temporary folder, one before the change
and one after, with the prompt "Without using any tools, list the exact names of every
skill you can start, one per line." Each run gives the list and, from its first call, the
start-up tokens. The rules of D38 hold: a name that the second list still shows stays,
is reported, and gets no second try. Both start-up numbers go under "The skills' result"
below. The list of names in [cheaper-sessions](cheaper-sessions.md), Part 1, gets these
nine, since the README sends a new PC there.

## Part 5 — The review reads a small roles file (D165)

A new file `skills/brainstorming/review-roles.md` holds the four roles. The library skill
is no longer read, and the loop no longer adds its folder. The gain is small, about 0.3%
of all units, so the change is small too: `auto-design.md` is not touched.

`review-roles.md`:

```
# The roles of a design review

- **Skeptic** — assumes the design will fail, and identifies weaknesses and risks. May question assumptions, identify edge cases, highlight ambiguity or overconfidence, and flag YAGNI violations. May not propose new features, redesign the system or offer alternative architectures. Its question: "Assume this design fails in production. Why?"
- **Constraint Guardian** — enforces non-functional and real-world constraints: performance, scalability, reliability, security and privacy, maintainability, operational cost. May reject a design that violates a constraint and ask for a limit to be made clear. May not debate product goals, suggest feature changes or optimize beyond the stated requirements.
- **User Advocate** — represents the end user: cognitive load, usability, clarity of flows, error handling as the user sees it, mismatch between intent and experience. May name confusing or misleading aspects, poor defaults and unclear behavior. May not redesign architecture, add features or override stated user goals.
- **Arbiter** — resolves conflicts and finalizes decisions. May accept or reject objections, require design revisions and declare the design complete. May not invent new ideas, add requirements or reopen locked decisions without cause.
```

`SKILL.md`, "Design review", step 1 becomes:

```
1. Read `C:/Users/taleq/.claude/skills/brainstorming/review-roles.md` for the roles.
```

Other edits:

- `auto_loop.py`: `REVIEW_SKILL` and its `--add-dir` pair leave `session_command`; the
  test that names them follows. A headless session reads the roles file as it reads
  `auto-design.md`: the loop adds the brainstorming folder.
- [design-review](design-review.md) gets one line under its title: step 1 of the review
  changed with D165, see this file.

"Queue triage", "Choosing project skills" and "Goal condition" stay where they are. The
first two would save under 1% and need edits in four files. The loop reads the `/goal`
line from "Goal condition".

## Part 6 — The blocked set stays as it is (D166)

Not built. The first design let a decided hand-over unblock only the items that waited for
it, to save the empty build that follows today: about 55,000 units. The review dropped
it. The gain is 1–2% at most, and its cause was not counted. And the new rule can keep a
buildable item blocked: two items wait for one entry, and only one of them names the
entry in the entry's own words. The other stays blocked, and an unattended run ends
early. A lost night costs more than an empty build.

## Testing

- Part 3: the check is its own test. The switch gets unit tests: the environment holds the
  variable without `--ask`, and not with it.
- Part 4: the two Haiku runs.
- Part 5: text checks only. `review-roles.md` holds the four role names; no tracked file
  under `skills/` holds the library skill's name. No headless test run: the next real
  loop run shows a review at work.
- Every item ends with the full test suites passing.

## Risks

1. The check may be unclear, because the plan number comes in whole percents and other
   use moves it. It runs when nothing else runs, and every unclear case is `no` or
   `unclear` by a fixed rule.
2. The switch rests on one check on Opus. If the plan counts the caches in another way
   for Fable, design sessions may cost up to 5% more.
3. Shorter role texts may weaken the review. The roles keep the library's own words.

## Not in scope

Effort levels and models; the size guide (D119); whether by-hand builds need `/goal`; the
loop's unit weights (a `## Discovered` entry holds the fact); removing unused tools from
loop sessions (under 1%, and a changed tool list loses the shared cache, see
[cheaper-sessions](cheaper-sessions.md)).

## The review of this design

The owner asked for it on 2026-12-20, before the commit. One Skeptic helper read this
file (58,941 tokens) and brought 12 objections. The designer added three corrections of
his own numbers (13–15). Verdict: REVISE. The owner agreed with every proposed verdict.

| # | Objection | Outcome |
|---|---|---|
| 1 | Two runs per type and whole percents can give a wrong `yes` | Accepted: block order, the 2-point rule, the worked-out odds |
| 2 | 1.3 sits near the break-even of 1.22; the check runs on Opus only | In part: break-even by type is in the table, Fable is a named risk; the line stays |
| 3 | Run C can pack its steps or stop early, and one fixed line decides | Accepted: chained steps, a line that scales, `Reads: unclear` |
| 4 | The check's rules leave questions open | Accepted: the 10% rule, no smaller prompts, output in E0, a line for a failed run |
| 5 | Part 1's item step names no expected result | In part; Part 1 is dropped |
| 6 | Part 1 can run a tool against a host the owner does not own | Accepted; Part 1 is dropped |
| 7 | Part 6 can keep a buildable item blocked | Accepted; Part 6 is dropped |
| 8 | The shares count reads at 0.1, which the audit doubts | Accepted: every share is given without reads too |
| 9 | Part 1's cost and gain are unproven | Accepted; Part 1 is dropped |
| 10 | Part 6's counts disagree and its need is unproven | Accepted; Part 6 is dropped |
| 11 | Part 5 gains 0.3% for six files; a headless session may not find the file | In part: the smaller Part 5. Rejected: the loop adds that folder already |
| 12 | Most of the start-up growth is unexplained; `claude-approvals` loses its guard | Accepted: nine skills, two measuring runs. Rejected "the setting is unverified": 27 such keys work today |
| 13 | "Nearly all" of the 17 builds asked about an outside tool | Corrected: 8 of 17, and 2 or 3 a check could catch |
| 14 | "38 empty builds later in a run" mixed two sources and two months | Corrected: 30 since November, cause not counted |
| 15 | The start-up growth read as if the ten skills explained it | Corrected: the projects differ |

## The check's result

Run 2026-12-20 on Opus 5.5 (`claude-opus-5-5`), in the fixed order, inside one 5-hour
window (the reset time stayed the same in all six probes). The word list held 92,175 words
and 530,003 characters. The probes give the 5-hour use in whole percents.

| Probe | P0 | P1 | P2 | P3 | P4 | P5 |
|---|---|---|---|---|---|---|
| 5-hour use | 36% | 37% | 39% | 40% | 42% | 43% |

| Run | Points | Written, 1-hour | Written, 5-minute | Read | Output | Calls | First call read / wrote |
|---|---|---|---|---|---|---|---|
| A1 | 1 | 198,676 | 0 | 15,351 | 4 | 1 | 15,351 / 198,676 |
| A2 | 2 | 196,507 | 0 | 17,492 | 4 | 1 | 17,492 / 196,507 |
| B1 | 1 | 0 | 214,139 | 0 | 4 | 1 | 0 / 214,139 |
| B2 | 2 | 0 | 196,489 | 17,617 | 4 | 1 | 17,617 / 196,489 |
| C | 1 | 106,258 | 0 | 5,121,091 | 3,529 | 43 | 17,492 / 101,797 |

All runs ended normally and replied "ok". Run C took all 40 steps in 43 calls.

**Writes.** p(A) = 3 points ÷ 395,183 tokens = 0.76 points per 100,000 written tokens.
p(B) = 3 ÷ 410,628 = 0.73 points per 100,000. The ratio is 1.04.

- Rule 1 failed: the ratio is 1.04, not 1.3 or more.
- Rules 2 to 5 held: A1 and A2 differ by 1 point, B1 and B2 too; B wrote nothing to the
  1-hour cache; B2's first call read 17,617 against A2's 17,492; no run met the limit.

Writes: no — rule 1 failed (ratio 1.04). The plan counts a 5-minute write about the same
as a 1-hour write.

**Reads.** E0 = (106,258 + 2.5 × 3,529) × p(A) = 0.87 points. E1 = 5,121,091 × 0.05 ×
p(A) = 1.94 points. The points of C less E0 are 0.13, below E1 ÷ 2 = 0.97, which would
point to "do not count". But E1 is under 4 points, so whole-percent probes cannot tell.

Reads: unclear — E1 is 1.94 points, under 4.

## The skills' result

First run, 2026-12-20, before the change, on Haiku 5.5 in an empty temporary folder. The
first call read 15,351 tokens from the cache and wrote 9,448: start-up 24,801 tokens.

It listed 11 names: `autonomous-development`, `brainstorming`, `find-skill`,
`claude-approvals`, `eval-builder` and the six `anthropic-skills:` names of Part 4.
`ship-local` and `steward` did not show in the empty folder.

Second run, 2026-12-22, after the owner added the nine keys himself. The first call read
15,416 tokens from the cache and wrote 7,738: start-up 23,156 tokens, 1,645 fewer.

It listed 4 names: `autonomous-development`, `brainstorming`, `find-skill` and
`claude-approvals`. None of the nine is left.

One run before it does not count: a comma was missing in `settings.json`. The file was not
valid JSON, and the skills hidden since D38 were listed again.
