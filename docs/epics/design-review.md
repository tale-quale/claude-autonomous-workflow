# Design review on request

Step 1 of the review changed with D165: it reads `review-roles.md`, see
[workflow-audit](workflow-audit.md), Part 5.

Status: confirmed by the owner 2026-10-03. Decisions:
[decision-log.md](decision-log.md), D26, D61, which keeps the review as it is, and D64,
which lets an auto design session start the review; see the last part.
Steps: `TODO.md ## Now`.

## Problem

`skills/brainstorming/SKILL.md` ends its generic text with a rule: a high-impact or
high-risk design MUST go to the `multi-agent-brainstorming` skill. The last line of
the file switches that rule off, because the skill sits in the archive (D10).

The owner wants the review back. As written, the rule lets the agent start a review
alone, and the skill's text ("agents are invoked") can lead it to start four helpers.

## What changes

- A review runs only when the owner asks for it inside a `/brainstorming` session,
  e.g. "review it". The agent never starts one alone.
- The design must already be in its epic file. The review reads that file.
- One real helper plays the Skeptic. It is a read-only helper (`Plan` type), so it
  cannot change files. It gets the Skeptic role, the path of the epic file and the
  constraints the owner confirmed. It reads only that file and returns objections.
- The main agent plays the Constraint Guardian and the User Advocate itself. As
  Arbiter it proposes a verdict for each objection, and an overall `APPROVED`,
  `REVISE` or `REJECT`.
- The owner decides. The agent then updates the epic file and records the objections
  and their outcome in the decision log.
- One helper call per request. A second review needs a second request.
- `multi-agent-brainstorming` stays in `~/.claude/skills-archive/` and is not edited.
  The agent reads it for the roles when a review runs, and skips its Phase 1.

## The text

The last line of `skills/brainstorming/SKILL.md` ("`multi-agent-brainstorming` is not
installed here…") is deleted. This subsection takes its place, at the end of
`## Project Integration`, word for word:

```markdown
### Design review — replaces the multi-agent handoff above

Never start a review yourself. Run one only when I ask for it in this session, e.g. "review it", and only after the design is in its epic file.

1. Read `~/.claude/skills-archive/multi-agent-brainstorming/SKILL.md` for the roles. Do not run its Phase 1.
2. Start one read-only helper (`Plan` type) as the Skeptic. Its prompt holds the Skeptic role, the epic file's path and the constraints I confirmed. It reads only that file and returns objections. One helper call per request, no other helpers.
3. Play the Constraint Guardian and the User Advocate yourself. As Arbiter, propose a verdict for each objection — accept or reject, with a reason — and an overall APPROVED, REVISE or REJECT.
4. I decide. Then update the epic file and record the objections and their outcome in the decision log.
```

The generic line 228 ("you MUST hand off…") stays. The new heading overrides it, as
the other headings of `## Project Integration` do. The `## Discovered` entry about the
size of the file covers the generic text.

## Cost (estimates, and four measured reviews)

- Per session: 0 tokens. The skill is not in the skill list.
- Per `/brainstorming` load: about 170 tokens for the new subsection, minus about 25
  for the deleted line.
- Per review: about 1,450 tokens to read the archive skill (5,782 bytes), plus one
  helper at 15,000–30,000 tokens of start-up text, plus the epic file and the reply.
  Measured so far: 30,961, 105,775, 73,389 and 88,720 tokens; see "Risks".

## Ruled out

- The skill in the global skill folder, started by the agent alone.
- Four real helpers: 60,000–120,000 tokens per review.
- A review outside a brainstorming session, as its own command.
- Changes to the archive skill.

## Risks

- The helper knows only the epic file and the prompt. It can object to something the
  owner already decided. The Arbiter step and the owner's decision catch that.
- The trigger is read by meaning, not by exact words. "Run the review" starts it too.
- The helper cost was an estimate. First real review, 2026-10-03: 30,961 tokens for the
  helper (measured), just above the estimated 15,000–30,000. Second real review,
  2026-10-05: 105,775 tokens by the harness's count, in 2 tool uses and 764 seconds,
  for an epic file of about 28,000 bytes. A third measured review, 2026-10-05: 73,389
  tokens by the harness's count, in 2 tool uses and 604 seconds, for this file at
  8,227 bytes. A fourth, 2026-10-07: 88,720 tokens, in 2 tool uses and 563 seconds, for
  `auto-loop.md` at about 38,000 bytes.

## Considered and dropped: more helpers on request

2026-10-05, D61. The owner asked for a number after "review it": `review it 2` would
add a real helper as the Constraint Guardian, and `review it 3` a third one as the
User Advocate. The owner dropped the idea after its review. The review stays as this
file describes it.

- Estimated cost, from the measured Skeptic helpers: `review it 2` about
  62,000–212,000 tokens per review, `review it 3` about 93,000–318,000.
- A cheaper form was offered and not taken either: one helper that plays several
  roles, at an estimated 3,000–10,000 tokens per added role.
- The review of the proposal: one Skeptic helper, 8 objections, proposed verdict
  REVISE. The objections are in the decision log, under D61.

## Changed 2026-10-07: an auto design session starts the review itself

D64. In a design session of the auto loop no owner is there. Jev's score, a changed
decision or a phase starts the same review, and the session's verdict is final. The
rules are in [auto-loop](auto-loop.md), "The review in a design session". Everywhere
else this file holds: a review runs only when the owner asks.
