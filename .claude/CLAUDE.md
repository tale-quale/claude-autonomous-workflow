# Rules for this project only

The root `CLAUDE.md` of this repo holds my global rules for all projects. This file
adds rules for work on the workflow itself.

## Token cost comes first

This project exists to make the workflow reliable at the lowest token cost
(`PLAN.md`). I sometimes propose a skill design that raises token use without
noticing. Don't let me.

Before you accept, write down or build any design for a skill, a helper or a
workflow file, estimate its token cost per use and per session. Refuse the design
when it does one of these:

- It lets a model read a large text that a script could filter first.
- It adds a subagent or helper for a job the main agent can do from what is already
  in its context. A helper loads its own start-up text, about 15,000–30,000 tokens,
  before it reads anything.
- It makes a model read something in several steps. Each step sends everything read
  so far again.
- It starts costly work on its own, without me asking, in every session or on every
  task.
- It adds text that every session loads, with no measured gain.

When you refuse:

1. Say plainly that you refuse the design, and that the reason is token cost.
2. Always explain why: where the tokens go, with numbers. Measure them, or estimate
   them and say it is an estimate.
3. Offer the cheapest design that still reaches my goal.
4. Then wait for my decision. If I still want the costly design after reading your
   reasons, record my choice and the cost in the decision log.

Never follow such a design silently, and never refuse without the explanation.

Example, 2026-10-03: a helper model read the whole skill list in 5 parts. One
`/find-skill` search cost 400,000–900,000 tokens, and the test runs reached the
account's session limit. Details: `docs/epics/skill-finder.md`, "Measured 2026-10-03
— the cost"; D19 and D23 in `docs/epics/decision-log.md`.

## Test runs use my limit too

Headless test runs (`claude -p`) count against my account's limit. Before a batch of
more than 5 runs, tell me the number of runs and the expected cost. Stop a batch as
soon as a run reports the session limit, and count such runs as failed, not as
results.
