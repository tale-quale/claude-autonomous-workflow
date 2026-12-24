# Role proposal in a brainstorming session

Designed with the owner, 2026-12-23. Revised the same day after the design review.
Decisions: D184, D185, D186.

## Goal

A project can have role skills: slash-only skills that look at a design from one
business view, like a lawyer or a marketer. The first project is `checkup`
(`outer_audit_tool`, its D177 to D188, `docs/epics/business-roles.md`). Before a design
is written down, the agent tells the owner which roles are worth a look.

## The rule

1. Only in a session with the owner. A triage never does it: it replaces steps 1 to 3,
   which hold the read and the proposal. A session that follows `auto-design.md` names no
   role either. Since D194 it runs the fitting roles itself: `roles-in-loop.md`.
2. Step 1: the roles list `docs/business/roles.md` is read together with the other
   context reads. It holds one line per role: the command, and when a look by this
   role helps. About 200 tokens. In a project without the file the read fails inside
   the same batch, so it costs no model step.
3. Step 3: the summary message names at most three roles whose line fits the design,
   each with its reason in a few words. Its place is after the open questions and
   before the confirmation question. When no line fits, the message holds no line
   about roles. This is a normal result.
4. The owner may run a role before he confirms. The role reads the design from the
   session and reads no file for it. After the role's answer the agent asks the
   confirmation question again. The owner corrects the design in the same pass, and it
   is written once.
5. The agent never runs a role itself. Nothing happens at step 5.

Why before the write (D186): after the commit, the build items already stand in
`## Now`, a role's finding needs a new design session, and the auto loop can build the
design before a role has looked.

## The exact words

The build copies these texts word for word. Together they have 76 words; the limit
is 80.

In `skills/brainstorming/SKILL.md`, step 1, as a new last sentence of the first
paragraph:

> In a session with me, read `docs/business/roles.md` with them when the project has it: one line per role skill.

In step 3, as a new bullet after the bullet "Open questions":

> - **Roles**, only when the project has `docs/business/roles.md`: at most three role commands whose line fits this design, each with its reason in a few words; no line when none fits. Never run a role yourself. When I run one before I confirm, it reads the design from this session; after its answer, ask the confirmation question again.

In `skills/brainstorming/auto-design.md`, as a new last sentence of the first
paragraph:

> Read no roles list and name no role skill.

D194 replaces this sentence: `roles-in-loop.md`, "The exact words".

## The design review stays as it is

The owner asked whether the design review can come as early. It already can: when he
asks for it at step 3, the epic file is written first, the review runs, and the rest of
step 4 follows his verdict. The Skeptic needs the file, because it is a separate helper
with nothing of the session in it. A role needs no file, because it runs in the session.

## Cost

Estimates.

- The skill text grows by 76 words, about 100 tokens, read once per brainstorming
  session in every project.
- A project without a roles list: one failed read inside the step 1 batch, about 60
  tokens, and no model step.
- A project with the list: about 200 tokens for the file and up to three lines of
  output. About 300 tokens in all.
- No helper agent and no extra turn.

## Edge cases

- The owner runs no role and confirms: nothing more happens.
- The owner runs a role and then asks for the design review: the epic file is written
  with his corrections, then the review runs.
- The roles list names a command whose skill folder is missing: the agent names it
  anyway. The list is the project's own truth, and the owner sees the error when he
  types the command.

## Testing

Text checks only; the skill has no code here.

- `skills/brainstorming/SKILL.md` holds both texts of "The exact words", word for word,
  at the places named.
- `skills/brainstorming/auto-design.md` holds its sentence.
- `git diff` shows no other change in the two files.
- The full test suites pass.

The text checks do not prove the agent's behavior. A headless session cannot reach
step 3 with no owner in it. The owner's first real brainstorming session in a project
with a roles list is the check. A proposal that does not come, or that comes in a
triage, is a finding for `## Discovered`.

## Not included

Running a role without the owner; for the loop see `roles-in-loop.md` (D194). A
proposal in a triage or in the auto loop. A roles
list for a project that has none. A line about the design review in the summary
message.
