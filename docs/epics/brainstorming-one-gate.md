# Brainstorming stops the owner once

Change to `skills/brainstorming/SKILL.md`. Decision:
[decision-log.md](decision-log.md), D36. Steps: `TODO.md ## Now`. The text this
changes was designed in [brainstorming-skill-merge](brainstorming-skill-merge.md)
(D27).

## Why

The skill stops the owner three times per topic before anything is final: the
Understanding Lock (step 3), the choice between 2–3 approaches (step 4), the
confirmation of the written design (step 5). Step 4 demands approaches every time,
so the model invents some when no real choice exists. On 2026-10-03, on craftland's
`TODO.md` sections, it offered "do the edit in this session", "a `## Now` item for
`/goal`" and "the owner by hand". Owner: "It shouldn't be like that. After a first
design confirmation it should be written to the design files and commit (unless I
wanna review it)."

Each stop is also a turn, and each turn sends the whole session again.

## The new process

Five steps, one confirmation.

1. Read the context — unchanged.
2. Ask what only I can answer — unchanged, plus one paragraph (below). Real design
   and architecture choices are asked here, as questions.
3. Understanding and design — the one gate. One message, one confirmation.
4. Persist — the old step 6. The epic file is written here, not before.
5. Stop — the old step 7.

The old step 4, "Explore approaches", and the old step 5, "Present the design", no
longer exist. What stays the owner's decision does not change: the global
`CLAUDE.md`, "Decisions", is untouched.

## The text

`/goal` copies these blocks word for word. Everything in the skill that is not
named here stays as it is.

### Step 2 — one paragraph added at its end

```markdown
A real design or architecture choice is one of these questions: give the options, what each gives and costs, and your pick. Where it is measurable, measure it and present the data alongside the options — then wait. The data produces the options; I make the decision. Never select an option yourself, however strong the evidence. Never offer options about who carries the work out or how: `/goal` always does.
```

### Steps 3–5 of the old text are replaced by this step 3

```markdown
### 3. Understanding and design (hard gate)

When the questions are answered, give in one message:

- **Understanding summary**, 5–7 bullets: what is being built, why it exists, who it is for, key constraints, success criteria, explicit non-goals.
- **The design**, in plain language: what it will do, what changes for the player, what it deliberately rules out, and anything I should look at. Prefer clarity over cleverness. YAGNI ruthlessly: no speculative features, no premature optimization.
- **Assumptions**, every one of them. This block is where I fix your defaults cheaply, in one pass.
- **Open questions**, if any.

Then ask: "Does this accurately reflect your intent? Please confirm or correct anything before I write it down." Do not proceed until I confirm explicitly.

This is the only confirmation. Never propose alternative approaches after it, and never ask for a second one. Split the message only when the design is genuinely large, and then into two or three.
```

### The old step 6 becomes step 4

Its heading becomes `### 4. Persist`. Its second paragraph,

> The epic file exists since step 5. Once I confirm the design, bring it in line
> with my corrections and write the rest:

becomes

```markdown
Once I confirm, write:
```

and its bullet for the epic file moves to the top of the list and becomes

```markdown
- `docs/epics/<topic>.md` — the final design. Cover, as relevant: architecture, components, data flow, error handling, edge cases, testing strategy.
```

The other bullets keep their words and their order.

### The old step 7 becomes step 5

Its heading becomes `### 5. Stop`. Its first paragraph becomes

```markdown
Exit only when all of these hold: I confirmed step 3; the major assumptions are documented; the key risks are acknowledged; the decision log is complete; everything under step 4 is written; "Choosing project skills" is done where it applies. If one is unmet, continue refining.
```

### Design review — one sentence added to its first paragraph

```markdown
If I ask at the step 3 confirmation, write the epic file first, run the review, and do the rest of step 4 after my verdict.
```

### The older epic

`docs/epics/brainstorming-skill-merge.md` keeps its copy of the old text as history.
One line goes under its title: `Steps 3–5 of this text were replaced on 2026-10-03:
[brainstorming-one-gate](brainstorming-one-gate.md), D36.`

## Edge cases

- The owner corrects something at the gate: fix it and ask again. That is the same
  gate, not a second one.
- A new real choice shows up while the design is written down: stop and ask it, as
  the global `CLAUDE.md` demands. Step 2 says to go back whenever an answer changes
  the picture.
- A handover from `autonomous-development`: the blocking decision is the step 2
  question; the rest runs the same.
- The other open finding, about what a measurement settles (D27, objection 7), is
  not solved here. The moved sentence keeps its words. Solved later: see "What a
  measurement settles (D37)" below.

## Cost

Estimates. The skill text gets about 100 tokens shorter per use. Each topic saves
two turns; a turn sends the whole session again, tens of thousands of tokens in a
session of normal size.

## Checks

1. `grep -c "^### [0-9]\. " skills/brainstorming/SKILL.md` prints 5.
2. `grep -c "Explore approaches\|Present the design\|2–3 viable\|Understanding Lock\|accepted an approach" skills/brainstorming/SKILL.md`
   prints 0.
3. The file keeps LF line endings (`git ls-files --eol`).
4. One test session, headless, in a new git folder in the scratch directory. The
   folder holds a `TODO.md` with one `## Discovered` entry: `- [phase 1] README.md
   names the script run.py; the file is main.py.`, plus those two files. First
   call: `claude -p "/brainstorming ## Discovered"`. Then `claude -p --continue`
   with the answer: the model's own pick for a step 2 question, "yes" for the gate.
   At most 4 calls. It passes when all of these hold:
   - the session asks for confirmation of understanding and design exactly once;
   - no message offers options about who does the work or how;
   - after "yes" the epic file, the decision log and the `## Now` item exist, the
     `## Discovered` entry is gone, and `git log` shows the commit;
   - nothing in `README.md` or `main.py` changed.
   A call that reports the session limit ends the test as failed, not as a result.

   Run 2026-10-03, 3 calls: every condition held except that no epic file was
   written. At the gate the session listed as an assumption that the one-line fix
   "gets no line in `PLAN.md` and no epic file of its own", and the answer was
   "yes". Owner, 2026-10-03: accepted. A small fix may skip the epic file when the
   gate message says so; the decision log and the `## Now` item carry it.

## What a measurement settles (D37)

Added 2026-10-03. Decision: [decision-log.md](decision-log.md), D37.

Step 2 said two things about measured choices. Its "decide the rest yourself"
paragraph let the agent decide anything "a measurement already settle[s]". Its last
paragraph says "Never select an option yourself, however strong the evidence." An
agent with clear numbers could follow the first line and decide a design choice
alone.

The rule now: a measurement settles a fact, and a build detail that is cheap to
undo. It never settles a design or architecture choice. This matches the global
`CLAUDE.md`: "Measurement produces the options, never the decision."

In `skills/brainstorming/SKILL.md`, step 2, one paragraph changes. `/goal` copies
the new paragraph word for word. Old:

```markdown
Decide the rest yourself and list it as an assumption instead of a question — naming, structure, algorithms, data shapes, error handling, test layout, library choice, and anything the code, the conventions, `docs/epics/` or a measurement already settle. A question about how something is built is not for me unless getting it wrong is costly to reverse.
```

New:

```markdown
Decide the rest yourself and list it as an assumption instead of a question — naming, structure, algorithms, data shapes, error handling, test layout, library choice, and anything the code, the conventions or `docs/epics/` already settle. A measurement settles a fact, and a build detail that is cheap to undo. It never settles a design or architecture choice. A question about how something is built is not for me unless getting it wrong is costly to reverse.
```

The last paragraph of step 2 keeps its words. Nothing else in the file changes.
`docs/epics/brainstorming-skill-merge.md` keeps its old copy as history.

Cost, an estimate: about 20 more tokens per brainstorming run. No other session
loads this text.

Checks:

1. `grep -c "or a measurement already settle" skills/brainstorming/SKILL.md` prints 0.
2. `grep -c "It never settles a design or architecture choice." skills/brainstorming/SKILL.md`
   prints 1.
3. `grep -c "however strong the evidence" skills/brainstorming/SKILL.md` prints 1.
4. The file keeps LF line endings (`git ls-files --eol`).

No headless test run.

## Not in scope

- The global `CLAUDE.md` and the `autonomous-development` skill.
- "Choosing project skills" and the rest of "Design review".
- What counts as the owner's decision.
