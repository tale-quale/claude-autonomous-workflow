# Role proposal after brainstorming

Designed with the owner, 2026-12-23. Decision: D184.

## Goal

A project can have role skills: slash-only skills that look at a design from one
business view, like a lawyer or a marketer. The first project is `checkup`
(`outer_audit_tool`, its D177 to D183, `docs/epics/business-roles.md`). After a design
is written down, the agent tells the owner which roles are worth a second look.

## The rule

At step 5 of `brainstorming`, after everything is written and committed:

1. Only in a session with the owner. Never in a triage, and never in a session that
   follows `auto-design.md` or `auto-triage.md`.
2. If the project has `docs/business/roles.md`, read it. It holds one line per role:
   the command, and when a second look by this role helps. About 200 tokens.
3. Compare the lines with the design of this session. Name at most three roles, one
   line each: the command, the epic's path as its argument, and the reason in a few
   words. Example: `/lawyer docs/epics/server-mode.md — the design changes what a
   client signs.`
4. If no line fits, say nothing about roles. This is a normal result.
5. Never run a role. The owner types the command, in this session or a new one.

A project with no `docs/business/roles.md` gets no proposal and no extra reading.

## Cost

- The skill text grows by about 60 words (about 90 tokens), read once per
  brainstorming session in every project.
- In a project with a roles list: one more file read of about 200 tokens, and up to
  three output lines. About 300 tokens in all (estimate).
- No helper agent, no extra turn: the lines are part of the last message.

## Edge cases

- The session wrote no design (the owner stopped early): no proposal.
- A design review ran in the session: the proposal still comes, after it.
- The roles list names a command whose skill folder is missing: name it anyway; the
  list is the project's own truth, and the owner sees the error when he types it.

## Testing

Text checks only; the skill has no code here.

- `skills/brainstorming/SKILL.md`, step 5, holds the rule and names
  `docs/business/roles.md`.
- `auto-design.md` holds one line that forbids the proposal.
- "Queue triage" needs no new text: it replaces steps 1 to 3 and persists by step 4,
  and the rule itself says "never in a triage".
- The whole addition to `SKILL.md` is at most 80 words.

## Not included

Running a role without the owner. A proposal in the auto loop. A roles list for a
project that has none.
